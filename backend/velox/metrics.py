"""Request metrics — per-request timing + running aggregates."""
import time
import psutil


class MetricsTracker:
    def __init__(self, engine):
        self.engine = engine
        self.total_requests = 0
        self.requests_by_feature: dict[str, int] = {}
        self.total_latency_ms = 0.0
        self._start = time.time()

    def record(self, feature: str, latency_ms: float):
        self.total_requests += 1
        self.requests_by_feature[feature] = self.requests_by_feature.get(feature, 0) + 1
        self.total_latency_ms += latency_ms

    def snapshot(self) -> dict:
        m = self.engine.get_metrics()
        avg = self.total_latency_ms / self.total_requests if self.total_requests else 0
        return {
            **m,
            "cpu_percent": psutil.cpu_percent(interval=None),
            "requests": self.total_requests,
            "requests_by_feature": self.requests_by_feature,
            "avg_latency_ms": round(avg, 1),
            "uptime_s": round(time.time() - self._start, 1),
            "backend": "llama.cpp (CPU)",
            "gpu": None,
        }
