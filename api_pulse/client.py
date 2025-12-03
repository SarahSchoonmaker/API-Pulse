"""Main GitHub REST API client."""

from typing import Optional, Dict, Any
import httpx
from datetime import datetime

from .exceptions import APIError, NotFoundError, AuthenticationError, RateLimitError
from .monitoring.metrics import MetricsCollector


class GitHubClient:
    """GitHub REST API client with built-in monitoring."""
    
    def __init__(
        self,
        token: str,
        base_url: str = "https://api.github.com",
        timeout: float = 30.0,
        metrics_collector: Optional[MetricsCollector] = None,
    ) -> None:
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.metrics = metrics_collector or MetricsCollector()
        
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers=self._default_headers(),
        )
    
    def _default_headers(self) -> Dict[str, str]:
        """Generate default headers."""
        return {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "API-Pulse/0.1.0",
        }
    
    def request(self, method: str, endpoint: str, **kwargs: Any) -> Dict[str, Any]:
        """Make an HTTP request."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        start_time = datetime.now()
        
        try:
            response = self._client.request(method, url, **kwargs)
            duration_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            self.metrics.record_request(
                endpoint=endpoint,
                method=method,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
            
            if 200 <= response.status_code < 300:
                return response.json() if response.content else {}
            
            self._handle_error_response(response)
            
        except httpx.HTTPError as e:
            self.metrics.record_error(endpoint=endpoint, error_type=type(e).__name__)
            raise APIError(f"Request failed: {e}") from e
    
    def _handle_error_response(self, response: httpx.Response) -> None:
        """Handle error responses."""
        try:
            error_data = response.json()
            message = error_data.get("message", "Unknown error")
        except Exception:
            message = response.text or f"HTTP {response.status_code}"
        
        if response.status_code == 401:
            raise AuthenticationError(f"Authentication failed: {message}")
        elif response.status_code == 404:
            raise NotFoundError(f"Resource not found: {message}")
        elif response.status_code == 403 and "rate limit" in message.lower():
            raise RateLimitError(f"Rate limit exceeded: {message}")
        else:
            raise APIError(f"API error ({response.status_code}): {message}")
    
    def get(self, endpoint: str, **kwargs: Any) -> Dict[str, Any]:
        """Make a GET request."""
        return self.request("GET", endpoint, **kwargs)
    
    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()
    
    def __enter__(self) -> "GitHubClient":
        return self
    
    def __exit__(self, *args: Any) -> None:
        self.close()