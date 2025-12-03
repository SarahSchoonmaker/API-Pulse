# API Pulse 🚀

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A production-grade multi-API Python SDK with built-in monitoring and observability.

**Supports 4 Different APIs:**

- 🐙 **GitHub** (REST v3 + GraphQL v4) - Repository and development data
- 📈 **Alpha Vantage** (REST) - Stock market and financial data
- 🚀 **SpaceX** (GraphQL) - Launches, rockets, and aerospace data
- 📊 **Unified Monitoring** - Real-time performance tracking across all APIs

## ✨ Why API Pulse?

Most SDK libraries are "fire and forget" - you make a request and hope for the best. **API Pulse** is different:

- ✅ **Multi-API Support** - Work with GitHub, financial, and aerospace data in one SDK
- ✅ **REST + GraphQL** - Support for both API paradigms
- ✅ **Built-in Monitoring** - Track response times, error rates, and rate limits automatically
- ✅ **Production-Ready** - Comprehensive error handling, retries, and timeouts
- ✅ **Type-Safe** - Full type hints throughout for excellent IDE support
- ✅ **Developer-Friendly** - Intuitive API design with beautiful Rich output
- ✅ **No Overhead** - Monitoring adds minimal latency while providing maximum insights

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/api-pulse.git
cd api-pulse

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install with dev dependencies
pip install -e ".[dev]"
```

### Setup Environment Variables

Create a `.env` file in the project root:

```bash
# GitHub API (required for GitHub features)
GITHUB_TOKEN=your_github_token_here

# Alpha Vantage API (required for stock market features)
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here

# SpaceX API requires no authentication!
```

**Get your API keys:**

- GitHub: https://github.com/settings/tokens
- Alpha Vantage: https://www.alphavantage.co/support/#api-key

### 🎬 Run All APIs at Once (DEMO)

The fastest way to see everything in action:

```bash
python examples/complete_demo.py
```

**This single command demonstrates:**

- ✅ GitHub REST API - Popular repositories
- ✅ GitHub GraphQL API - Single query for nested data
- ✅ Alpha Vantage - Real-time stock quotes
- ✅ SpaceX - Rocket fleet and company info
- ✅ Unified monitoring dashboard with performance metrics

Perfect for screenshots and demonstrations!

## 📖 Usage Examples

### GitHub REST API

```python
from api_pulse import GitHubClient

client = GitHubClient(token="your_token")

# Get repository information
repo = client.get("repos/microsoft/vscode")
print(f"{repo['name']}: {repo['stargazers_count']} stars")

# View metrics
print(f"Response time: {client.metrics.avg_response_time_ms:.1f}ms")
```

### GitHub GraphQL API

```python
from api_pulse import GitHubGraphQLClient

client = GitHubGraphQLClient(token="your_token")

# Execute GraphQL query - get repo + issues in ONE request
query = """
query {
  repository(owner: "python", name: "cpython") {
    name
    stargazerCount
    issues(first: 5, states: OPEN) {
      nodes {
        title
        number
      }
    }
  }
}
"""

result = client.execute(query)
repo = result["data"]["repository"]
print(f"{repo['name']}: {repo['stargazerCount']} stars")
```

### Alpha Vantage (Stock Market Data)

```python
from api_pulse import AlphaVantageClient

client = AlphaVantageClient(api_key="your_key")

# Get real-time stock quote
quote = client.get_quote("AAPL")
print(f"AAPL: ${quote['price']:.2f}")
print(f"Change: {quote['change_percent']}%")

# Search for symbols
results = client.search_symbols("Microsoft")
for result in results[:3]:
    print(f"{result['symbol']}: {result['name']}")

# Get forex rates
forex = client.get_forex_rate("USD", "EUR")
print(f"1 USD = {forex['exchange_rate']:.4f} EUR")
```

### SpaceX (Aerospace Data)

```python
from api_pulse import SpaceXClient

client = SpaceXClient()  # No API key needed!

# Get latest launch
launch = client.get_latest_launch()
print(f"Latest: {launch['mission_name']}")
print(f"Rocket: {launch['rocket']['rocket_name']}")

# Get all rockets
rockets = client.get_rockets()
for rocket in rockets:
    print(f"{rocket['name']}: ${rocket['cost_per_launch']:,}/launch")

# Get company info
company = client.get_company_info()
print(f"{company['name']} - Founded {company['founded']}")
print(f"Valuation: ${company['valuation']:,}")
```

### Unified Monitoring Across All APIs

```python
from api_pulse import GitHubClient, AlphaVantageClient, SpaceXClient, MetricsCollector

# Share metrics collector across all APIs
collector = MetricsCollector()

github = GitHubClient(token="token", metrics_collector=collector)
stocks = AlphaVantageClient(api_key="key", metrics_collector=collector)
spacex = SpaceXClient(metrics_collector=collector)

# Make requests across different APIs
github.get("repos/python/cpython")
stocks.get_quote("TSLA")
spacex.get_latest_launch()

# View unified metrics
print(f"Total requests: {collector.total_requests}")
print(f"Average response time: {collector.avg_response_time_ms:.1f}ms")
print(f"Error rate: {collector.error_rate:.2f}%")

# Beautiful output
collector.print_summary()
```

## 🎨 Running Individual Examples

```bash
# GitHub REST API
python examples/basic_usage.py

# GitHub GraphQL API
python examples/graphql_usage.py

# Alpha Vantage (Stocks)
python examples/alphavantage_usage.py

# SpaceX
python examples/spacex_usage.py

# Monitoring Demo
python examples/with_monitoring.py
```

## 📚 API Coverage

### GitHub REST API (v3)

- ✅ Repositories (get, list, create, update)
- ✅ Issues (list, get, create, update, close)
- ✅ Pull Requests (list, get, create, merge)
- ✅ Rate limit tracking
- ✅ Automatic retries

### GitHub GraphQL API (v4)

- ✅ Custom query execution with variables
- ✅ Repository queries (nested data)
- ✅ User repository lists
- ✅ Repository search
- ✅ Issues with labels/comments
- ✅ Pagination support

### Alpha Vantage API

- ✅ Real-time stock quotes
- ✅ Daily historical prices
- ✅ Intraday prices (1min, 5min, 15min, 30min, 60min)
- ✅ Symbol search
- ✅ Forex exchange rates
- ✅ Rate limit handling

### SpaceX GraphQL API

- ✅ Latest/upcoming/past launches
- ✅ Rocket information and specs
- ✅ Company information
- ✅ Launch pad details
- ✅ Mission search
- ✅ No authentication required

## 🔧 Built-in Monitoring

Every API call is automatically tracked:

**Metrics Collected:**

- ⏱️ Response times (average, p50, p95, p99)
- ❌ Error rates by endpoint
- 🔄 Rate limit consumption
- 📊 Per-endpoint statistics
- 📈 Request/error counts

**Access Metrics:**

```python
client.metrics.total_requests          # Total API calls
client.metrics.avg_response_time_ms    # Average latency
client.metrics.error_rate              # Error percentage
client.metrics.rate_limit_remaining    # Rate limit status
```

## 🛠️ Development

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=api_pulse

# Run specific test file
pytest tests/test_client.py -v
```

### Code Quality

```bash
# Format code
black .

# Lint
ruff check .

# Type checking
mypy api_pulse
```

## 📂 Project Structure

```
api-pulse/
├── api_pulse/
│   ├── __init__.py              # Package exports
│   ├── client.py                # GitHub REST client
│   ├── graphql_client.py        # GitHub GraphQL client
│   ├── alphavantage_client.py   # Alpha Vantage client
│   ├── spacex_client.py         # SpaceX GraphQL client
│   ├── exceptions.py            # Custom exceptions
│   └── monitoring/
│       └── metrics.py           # Metrics collection
├── tests/                       # Test suite
├── examples/                    # Usage examples
│   ├── basic_usage.py          # GitHub REST basics
│   ├── with_monitoring.py      # Monitoring demo
│   ├── graphql_usage.py        # GitHub GraphQL
│   ├── alphavantage_usage.py   # Stock market data
│   ├── spacex_usage.py         # SpaceX data
│   └── complete_demo.py        # 🎬 Run all APIs at once!
└── docs/                        # Documentation
```

## 🎯 Use Cases

**For Developers:**

- Track GitHub repository metrics across multiple repos
- Monitor API performance and reliability
- Build dashboards combining dev + financial + aerospace data

**For Traders/Investors:**

- Get real-time stock quotes with performance monitoring
- Track forex rates
- Analyze historical price data

**For Data Scientists:**

- Collect launch data for aerospace analysis
- Combine GitHub stars with stock performance
- Track technology company trends

**For Learning:**

- See how REST vs GraphQL APIs compare
- Learn production-grade error handling
- Understand API monitoring and observability

## 🤝 Contributing

Contributions welcome! Please check out our [Contributing Guide](CONTRIBUTING.md).

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Built with:

- [httpx](https://github.com/encode/httpx) - Modern HTTP client
- [Pydantic](https://github.com/pydantic/pydantic) - Data validation
- [Rich](https://github.com/Textualize/rich) - Beautiful terminal output

APIs:

- [GitHub API](https://docs.github.com/en/rest) - Development platform
- [Alpha Vantage](https://www.alphavantage.co/) - Financial market data
- [SpaceX API](https://github.com/r-spacex/SpaceX-API) - Aerospace data

## 👤 Author

**Sarah Schoonmaker**

- 📧 srschoonmaker@gmail.com
- 💼 Application & Network Support Engineer
- 🔗 [GitHub](https://github.com/YOUR_USERNAME)
- 🔗 [LinkedIn](https://linkedin.com/in/yourprofile)

---

**Built with ❤️ for developers who care about API reliability**

⭐ Star this repo if you find it useful!
