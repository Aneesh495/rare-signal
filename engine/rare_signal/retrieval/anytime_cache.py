"""Bounded anytime LRU cache with byte capacity, TTL, and revision invalidation."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, fields, is_dataclass
from itertools import chain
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
    def _estimate_bytes(obj: Any, limit: int) -> int:
        # Estimate the reachable footprint of ordinary containers and the
        # dataclass records used for retrieval results. Charge shared objects
        # once per entry, stop once the budget is exceeded, and never recurse
        # through Python's call stack. This is an estimate at insertion time,
        # not a guarantee about subsequently mutated or opaque objects.
        total = 0
        seen: set[int] = set()
        stack = [iter((obj,))]
        while stack:
            try:
                item = next(stack[-1])
            except StopIteration:
                stack.pop()
                continue
            identity = id(item)
            if identity in seen:
                continue
            seen.add(identity)
            total += sys.getsizeof(item)
            if total > limit:
                return total
            if isinstance(item, dict):
                stack.append(chain.from_iterable(item.items()))
            elif isinstance(item, (list, tuple, set, frozenset)):
                stack.append(iter(item))
            elif is_dataclass(item) and not isinstance(item, type):
                total += max(0, 256 - sys.getsizeof(item))
                if total > limit:
                    return total
                stack.append(iter(tuple(getattr(item, f.name) for f in fields(item))))
            elif not isinstance(item, (bytes, str)):
                total += max(0, 256 - sys.getsizeof(item))
                if total > limit:
                    return total
        return total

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
        size = self._estimate_bytes((key, revision_id, value), self.max_bytes)
        with self._lock:
            if key in self._store:
                old = self._store.pop(key)
                self._total_bytes -= old.size_bytes
            if size > self.max_bytes:
                return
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
