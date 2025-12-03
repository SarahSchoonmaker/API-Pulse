"""Custom exceptions for API Pulse."""

from datetime import datetime
from typing import Optional


class APIError(Exception):
    """Base exception for all API errors."""
    
    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class RateLimitError(APIError):
    """Raised when API rate limit is exceeded."""
    
    def __init__(self, message: str, reset_at: Optional[datetime] = None) -> None:
        super().__init__(message, status_code=429)
        self.reset_at = reset_at


class NotFoundError(APIError):
    """Raised when a resource is not found (404)."""
    
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class AuthenticationError(APIError):
    """Raised when authentication fails (401, 403)."""
    
    def __init__(self, message: str, status_code: int = 401) -> None:
        super().__init__(message, status_code=status_code)


class ValidationError(APIError):
    """Raised when request validation fails (422)."""
    
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=422)


class TimeoutError(APIError):
    """Raised when a request times out."""
    
    def __init__(self, message: str = "Request timed out") -> None:
        super().__init__(message, status_code=408)


class ServerError(APIError):
    """Raised when server returns 5xx error."""
    
    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message, status_code=status_code)