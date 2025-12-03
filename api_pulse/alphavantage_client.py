"""Alpha Vantage API client with built-in monitoring."""

from typing import Optional, Dict, Any, Literal
import httpx
from datetime import datetime

from .exceptions import APIError, NotFoundError, AuthenticationError, RateLimitError
from .monitoring.metrics import MetricsCollector


class AlphaVantageClient:
    """
    Alpha Vantage API client for stock market data with built-in monitoring.
    
    Supports:
    - Stock quotes (real-time and historical)
    - Technical indicators
    - Forex data
    - Cryptocurrency data
    
    Args:
        api_key: Alpha Vantage API key
        base_url: API base URL (default: https://www.alphavantage.co)
        timeout: Request timeout in seconds (default: 30)
        metrics_collector: Optional metrics collector for monitoring
    
    Example:
        >>> client = AlphaVantageClient(api_key="your_key")
        >>> quote = client.get_quote("AAPL")
        >>> print(f"AAPL: ${quote['price']}")
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://www.alphavantage.co",
        timeout: float = 30.0,
        metrics_collector: Optional[MetricsCollector] = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.metrics = metrics_collector or MetricsCollector()
        
        self._client = httpx.Client(
            timeout=timeout,
            headers={"User-Agent": "API-Pulse/0.1.0"},
        )
    
    def _request(self, function: str, **params: Any) -> Dict[str, Any]:
        """Make a request to Alpha Vantage API."""
        endpoint = f"{function}"
        url = f"{self.base_url}/query"
        
        # Add API key and function to parameters
        params["apikey"] = self.api_key
        params["function"] = function
        
        start_time = datetime.now()
        
        try:
            response = self._client.get(url, params=params)
            duration_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            # Record metrics
            self.metrics.record_request(
                endpoint=endpoint,
                method="GET",
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
            
            # Parse response
            data = response.json()
            
            # Check for API errors
            if "Error Message" in data:
                raise APIError(f"Alpha Vantage error: {data['Error Message']}")
            
            if "Note" in data:
                # Rate limit message
                raise RateLimitError(f"Rate limit: {data['Note']}")
            
            if "Information" in data:
                # API key issues
                raise AuthenticationError(f"API key issue: {data['Information']}")
            
            return data
            
        except httpx.HTTPError as e:
            self.metrics.record_error(endpoint=endpoint, error_type=type(e).__name__)
            raise APIError(f"Request failed: {e}") from e
    
    def get_quote(self, symbol: str) -> Dict[str, Any]:
        """
        Get real-time quote for a stock symbol.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL", "MSFT", "GOOGL")
        
        Returns:
            Dict with current price, volume, and other quote data
        
        Example:
            >>> quote = client.get_quote("AAPL")
            >>> print(f"Price: ${quote['price']}")
            >>> print(f"Volume: {quote['volume']:,}")
        """
        data = self._request("GLOBAL_QUOTE", symbol=symbol)
        
        if "Global Quote" not in data:
            raise NotFoundError(f"No quote data found for symbol: {symbol}")
        
        quote = data["Global Quote"]
        
        # Parse and clean the data
        return {
            "symbol": quote.get("01. symbol", symbol),
            "price": float(quote.get("05. price", 0)),
            "volume": int(quote.get("06. volume", 0)),
            "latest_trading_day": quote.get("07. latest trading day", ""),
            "previous_close": float(quote.get("08. previous close", 0)),
            "change": float(quote.get("09. change", 0)),
            "change_percent": quote.get("10. change percent", "0%").rstrip("%"),
            "high": float(quote.get("03. high", 0)),
            "low": float(quote.get("04. low", 0)),
            "open": float(quote.get("02. open", 0)),
        }
    
    def get_daily_prices(
        self,
        symbol: str,
        outputsize: Literal["compact", "full"] = "compact"
    ) -> Dict[str, Any]:
        """
        Get daily historical prices.
        
        Args:
            symbol: Stock symbol
            outputsize: "compact" (100 days) or "full" (20+ years)
        
        Returns:
            Dict with time series data
        
        Example:
            >>> prices = client.get_daily_prices("AAPL", outputsize="compact")
            >>> for date, data in prices['time_series'].items():
            ...     print(f"{date}: ${data['close']}")
        """
        data = self._request("TIME_SERIES_DAILY", symbol=symbol, outputsize=outputsize)
        
        if "Time Series (Daily)" not in data:
            raise NotFoundError(f"No daily data found for symbol: {symbol}")
        
        return {
            "metadata": data.get("Meta Data", {}),
            "time_series": data["Time Series (Daily)"]
        }
    
    def get_intraday_prices(
        self,
        symbol: str,
        interval: Literal["1min", "5min", "15min", "30min", "60min"] = "5min",
        outputsize: Literal["compact", "full"] = "compact"
    ) -> Dict[str, Any]:
        """
        Get intraday (minute-level) prices.
        
        Args:
            symbol: Stock symbol
            interval: Time interval between data points
            outputsize: "compact" (latest 100 points) or "full" (full day)
        
        Returns:
            Dict with intraday time series data
        
        Example:
            >>> prices = client.get_intraday_prices("AAPL", interval="5min")
            >>> print(f"Latest price: ${list(prices['time_series'].values())[0]['close']}")
        """
        data = self._request(
            "TIME_SERIES_INTRADAY",
            symbol=symbol,
            interval=interval,
            outputsize=outputsize
        )
        
        key = f"Time Series ({interval})"
        if key not in data:
            raise NotFoundError(f"No intraday data found for symbol: {symbol}")
        
        return {
            "metadata": data.get("Meta Data", {}),
            "time_series": data[key]
        }
    
    def search_symbols(self, keywords: str) -> list:
        """
        Search for stock symbols by keywords.
        
        Args:
            keywords: Search keywords (company name, symbol, etc.)
        
        Returns:
            List of matching symbols with details
        
        Example:
            >>> results = client.search_symbols("Apple")
            >>> for match in results:
            ...     print(f"{match['symbol']}: {match['name']}")
        """
        data = self._request("SYMBOL_SEARCH", keywords=keywords)
        
        if "bestMatches" not in data:
            return []
        
        return [
            {
                "symbol": match.get("1. symbol", ""),
                "name": match.get("2. name", ""),
                "type": match.get("3. type", ""),
                "region": match.get("4. region", ""),
                "currency": match.get("8. currency", ""),
                "match_score": float(match.get("9. matchScore", 0))
            }
            for match in data["bestMatches"]
        ]
    
    def get_forex_rate(self, from_currency: str, to_currency: str) -> Dict[str, Any]:
        """
        Get forex (currency exchange) rate.
        
        Args:
            from_currency: Source currency code (e.g., "USD")
            to_currency: Target currency code (e.g., "EUR")
        
        Returns:
            Dict with exchange rate data
        
        Example:
            >>> rate = client.get_forex_rate("USD", "EUR")
            >>> print(f"1 USD = {rate['exchange_rate']} EUR")
        """
        data = self._request(
            "CURRENCY_EXCHANGE_RATE",
            from_currency=from_currency,
            to_currency=to_currency
        )
        
        if "Realtime Currency Exchange Rate" not in data:
            raise NotFoundError(f"No forex data found for {from_currency}/{to_currency}")
        
        rate_data = data["Realtime Currency Exchange Rate"]
        
        return {
            "from_currency": rate_data.get("1. From_Currency Code", from_currency),
            "to_currency": rate_data.get("3. To_Currency Code", to_currency),
            "exchange_rate": float(rate_data.get("5. Exchange Rate", 0)),
            "last_refreshed": rate_data.get("6. Last Refreshed", ""),
            "timezone": rate_data.get("7. Time Zone", ""),
        }
    
    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()
    
    def __enter__(self) -> "AlphaVantageClient":
        """Context manager entry."""
        return self
    
    def __exit__(self, *args: Any) -> None:
        """Context manager exit."""
        self.close()