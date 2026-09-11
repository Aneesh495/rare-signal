"""Bounded anytime LRU cache with byte capacity, TTL, and revision invalidation."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
import sys
import threading
import time
from typing import Any


@dataclass(frozen=True)
class CacheStats:
    """Observable cache hit/miss, byte usage, and eviction telemetry."""

    entries: int
    total_bytes: int
    max_entries: int
    max_bytes: int
    hits: int
    misses: int
    evictions: int
    expirations: int


@dataclass
class _CacheEntry:
    value: Any
    size_bytes: int
    revision_id: str
    expires_at: float


class AnytimeCache:
    """Thread-safe bounded LRU cache keyed by (prompt_key, revision_id)."""

    def __init__(
        self,
        *,
        max_entries: int = 2048,
        max_bytes: int = 32 * 1024 * 1024,
        ttl_seconds: float = 3600.0,
    ) -> None:
        self.max_entries = max(1, max_entries)
        self.max_bytes = max(1024, max_bytes)
        self.ttl_seconds = max(1.0, ttl_seconds)
        self._lock = threading.Lock()
        self._store: OrderedDict[str, _CacheEntry] = OrderedDict()
        self._total_bytes = 0
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

    @staticmethod
    def _estimate_bytes(obj: Any) -> int:
        # Approximate recursive byte footprint safely without heavy serialization overhead
        if isinstance(obj, (bytes, str)):
            return sys.getsizeof(obj)
        if isinstance(obj, (list, tuple)):
            return sys.getsizeof(obj) + sum(sys.getsizeof(x) for x in obj[:50])
        if isinstance(obj, dict):
            return sys.getsizeof(obj) + len(obj) * 128
        return max(256, sys.getsizeof(obj))

    def get(self, key: str, revision_id: str) -> Any | None:
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                self._misses += 1
                return None
            if entry.revision_id != revision_id or now > entry.expires_at:
                self._store.pop(key, None)
                self._total_bytes -= entry.size_bytes
                self._expirations += 1
                self._misses += 1
                return None
            self._store.move_to_end(key)
            self._hits += 1
            return entry.value

    def put(self, key: str, value: Any, revision_id: str) -> None:
        now = time.monotonic()
        size = self._estimate_bytes(value)
        if size > self.max_bytes:
            return
        with self._lock:
            if key in self._store:
                old = self._store.pop(key)
                self._total_bytes -= old.size_bytes
            self._store[key] = _CacheEntry(
                value=value,
                size_bytes=size,
                revision_id=revision_id,
                expires_at=now + self.ttl_seconds,
            )
            self._total_bytes += size
            while (
                len(self._store) > self.max_entries
                or self._total_bytes > self.max_bytes
            ) and self._store:
                _, evicted = self._store.popitem(last=False)
                self._total_bytes -= evicted.size_bytes
                self._evictions += 1

    def invalidate_all(self) -> None:
        with self._lock:
            self._store.clear()
            self._total_bytes = 0

    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(
                entries=len(self._store),
                total_bytes=self._total_bytes,
                max_entries=self.max_entries,
                max_bytes=self.max_bytes,
                hits=self._hits,
                misses=self._misses,
                evictions=self._evictions,
                expirations=self._expirations,
            )
