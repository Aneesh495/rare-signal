"""API rate limiting, bounded payload checks, and request telemetry aggregation."""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class RouteTelemetrySnapshot:
    """Per-route request count, error count, and bounded latency percentiles."""

    route: str
    requests: int
    errors: int
    mean_ms: float
    p95_ms: float
    max_ms: float


class TokenBucketLimiter:
    """Thread-safe per-client token bucket rate limiter to bound API bursts."""

    def __init__(self, *, capacity: float = 120.0, refill_per_sec: float = 40.0) -> None:
        self.capacity = capacity
        self.refill_per_sec = refill_per_sec
        self._lock = threading.Lock()
        self._buckets: dict[str, tuple[float, float]] = {}

    def allow(self, client_key: str, *, cost: float = 1.0) -> bool:
        now = time.monotonic()
        with self._lock:
            tokens, last_ts = self._buckets.get(client_key, (self.capacity, now))
            elapsed = max(0.0, now - last_ts)
            tokens = min(self.capacity, tokens + elapsed * self.refill_per_sec)
            if tokens < cost:
                self._buckets[client_key] = (tokens, now)
                return False
            self._buckets[client_key] = (tokens - cost, now)
            if len(self._buckets) > 1024:
                # Evict oldest inserted key to keep memory strictly bounded
                oldest = next(iter(self._buckets))
                del self._buckets[oldest]
            return True


class ApiTelemetryCollector:
    """Bounded sliding-window latency and status telemetry per API endpoint."""

    def __init__(self, *, window_per_route: int = 256) -> None:
        self.window_per_route = window_per_route
        self._lock = threading.Lock()
        self._counts: dict[str, int] = {}
        self._errors: dict[str, int] = {}
        self._latencies: dict[str, deque[float]] = {}

    def record(self, route: str, status_code: int, elapsed_ms: float) -> None:
        with self._lock:
            self._counts[route] = self._counts.get(route, 0) + 1
            if status_code >= 400:
                self._errors[route] = self._errors.get(route, 0) + 1
            buf = self._latencies.setdefault(route, deque(maxlen=self.window_per_route))
            buf.append(round(max(0.0, elapsed_ms), 3))

    def snapshot(self) -> list[RouteTelemetrySnapshot]:
        with self._lock:
            out: list[RouteTelemetrySnapshot] = []
            for route in sorted(self._counts):
                vals = sorted(self._latencies.get(route, ()))
                if vals:
                    mean_v = sum(vals) / len(vals)
                    idx95 = min(len(vals) - 1, int(0.95 * (len(vals) - 1)))
                    p95_v = vals[idx95]
                    max_v = vals[-1]
                else:
                    mean_v = p95_v = max_v = 0.0
                out.append(
                    RouteTelemetrySnapshot(
                        route=route,
                        requests=self._counts[route],
                        errors=self._errors.get(route, 0),
                        mean_ms=round(mean_v, 3),
                        p95_ms=round(p95_v, 3),
                        max_ms=round(max_v, 3),
                    )
                )
            return out
