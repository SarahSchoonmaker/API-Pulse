"""Metrics collection for API Pulse."""

from datetime import datetime
from typing import Dict, List
from collections import defaultdict
from dataclasses import dataclass, field
import statistics


@dataclass
class EndpointStats:
    """Statistics for a specific endpoint."""
    
    total_requests: int = 0
    total_errors: int = 0
    total_duration_ms: float = 0.0
    min_duration_ms: float = float('inf')
    max_duration_ms: float = 0.0
    durations: List[float] = field(default_factory=list)
    
    @property
    def avg_duration_ms(self) -> float:
        return self.total_duration_ms / self.total_requests if self.total_requests > 0 else 0.0
    
    @property
    def error_rate(self) -> float:
        return (self.total_errors / self.total_requests * 100) if self.total_requests > 0 else 0.0


class MetricsCollector:
    """Collects and aggregates metrics for API requests."""
    
    def __init__(self, max_history: int = 10000) -> None:
        self.max_history = max_history
        self._requests: List = []
        self._endpoint_stats: Dict[str, EndpointStats] = defaultdict(EndpointStats)
        self._error_counts: Dict[str, int] = defaultdict(int)
        
        self._rate_limit_remaining: int = 5000
        self._rate_limit_limit: int = 5000
        self._rate_limit_reset_at = None
        self._start_time = datetime.now()
    
    def record_request(self, endpoint: str, method: str, status_code: int, duration_ms: float) -> None:
        """Record a completed request."""
        stats = self._endpoint_stats[endpoint]
        stats.total_requests += 1
        stats.total_duration_ms += duration_ms
        stats.min_duration_ms = min(stats.min_duration_ms, duration_ms)
        stats.max_duration_ms = max(stats.max_duration_ms, duration_ms)
        stats.durations.append(duration_ms)
        
        if status_code >= 400:
            stats.total_errors += 1
    
    def record_error(self, endpoint: str, error_type: str) -> None:
        """Record an error."""
        self._error_counts[error_type] += 1
        stats = self._endpoint_stats[endpoint]
        stats.total_errors += 1
    
    def update_rate_limit(self, remaining: int, limit: int, reset_at: datetime) -> None:
        """Update rate limit information."""
        self._rate_limit_remaining = remaining
        self._rate_limit_limit = limit
        self._rate_limit_reset_at = reset_at
    
    @property
    def total_requests(self) -> int:
        return sum(s.total_requests for s in self._endpoint_stats.values())
    
    @property
    def total_errors(self) -> int:
        return sum(s.total_errors for s in self._endpoint_stats.values())
    
    @property
    def error_rate(self) -> float:
        return (self.total_errors / self.total_requests * 100) if self.total_requests > 0 else 0.0
    
    @property
    def avg_response_time_ms(self) -> float:
        total_duration = sum(s.total_duration_ms for s in self._endpoint_stats.values())
        return total_duration / self.total_requests if self.total_requests > 0 else 0.0
    
    @property
    def rate_limit_remaining(self) -> int:
        return self._rate_limit_remaining
    
    @property
    def rate_limit_percentage(self) -> float:
        return (self._rate_limit_remaining / self._rate_limit_limit * 100) if self._rate_limit_limit > 0 else 0.0
    
    def print_summary(self) -> None:
        """Print metrics summary."""
        print(f"\nTotal Requests: {self.total_requests}")
        print(f"Total Errors: {self.total_errors}")
        print(f"Error Rate: {self.error_rate:.2f}%")
        print(f"Avg Response Time: {self.avg_response_time_ms:.1f}ms")
        print(f"Rate Limit: {self.rate_limit_remaining}/{self._rate_limit_limit}")