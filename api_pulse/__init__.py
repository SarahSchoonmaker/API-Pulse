"""
API Pulse - Production-grade Python SDK with built-in monitoring.

Supports both REST API (v3) and GraphQL API (v4).
"""

__version__ = "0.1.0"

from .client import GitHubClient
from .alphavantage_client import AlphaVantageClient
from .spacex_client import SpaceXClient
from .exceptions import (
    APIError,
    RateLimitError,
    NotFoundError,
    AuthenticationError,
    ValidationError,
    TimeoutError,
    ServerError,
)
from .monitoring.metrics import MetricsCollector

__all__ = [
    "GitHubClient",
    "AlphaVantageClient",
    "SpaceXClient",
    "APIError",
    "RateLimitError",
    "NotFoundError",
    "AuthenticationError",
    "ValidationError",
    "TimeoutError",
    "ServerError",
    "MetricsCollector",
]