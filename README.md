# API Pulse 🚀

A production-grade Python SDK for the GitHub API with built-in monitoring, observability, and performance tracking.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Why API Pulse?

Most SDK libraries are "fire and forget" - you make a request and hope for the best. **API Pulse** is different:

- ✅ **Built-in Monitoring**: Track response times, error rates, and rate limit consumption automatically
- ✅ **Production-Ready**: Comprehensive error handling, retry logic with exponential backoff, and rate limiting
- ✅ **Type-Safe**: Full type hints throughout for excellent IDE support
- ✅ **Async Support**: Native async/await support for high-performance applications
- ✅ **Observable**: Real-time dashboard to visualize API health and performance
- ✅ **Developer-Friendly**: Intuitive API design with excellent documentation

## Quick Start

### Installation

```bash
pip install api-pulse
```

### Basic Usage

```python
from api_pulse import GitHubClient

# Initialize the client
client = GitHubClient(token="your_github_token")

# Fetch a repository
repo = client.repositories.get("octocat", "Hello-World")
print(f"Repository: {repo.name}")
print(f"Stars: {repo.stargazers_count}")

# List issues
issues = client.issues.list("octocat", "Hello-World", state="open")
for issue in issues:
    print(f"#{issue.number}: {issue.title}")
```

### With Monitoring

```python
from api_pulse import GitHubClient
from api_pulse.monitoring import MetricsCollector

# Initialize with monitoring
collector = MetricsCollector()
client = GitHubClient(token="your_token", metrics_collector=collector)

# Make some requests
repo = client.repositories.get("octocat", "Hello-World")
issues = client.issues.list("octocat", "Hello-World")

# View metrics
print(f"Total requests: {collector.total_requests}")
print(f"Average response time: {collector.avg_response_time_ms}ms")
print(f"Error rate: {collector.error_rate}%")
print(f"Rate limit remaining: {collector.rate_limit_remaining}")
```

### Async Support

```python
import asyncio
from api_pulse import AsyncGitHubClient

async def main():
    client = AsyncGitHubClient(token="your_token")
    
    # Concurrent requests
    repos = await asyncio.gather(
        client.repositories.get("octocat", "Hello-World"),
        client.repositories.get("torvalds", "linux"),
        client.repositories.get("python", "cpython")
    )
    
    for repo in repos:
        print(f"{repo.full_name}: {repo.stargazers_count} stars")

asyncio.run(main())
```

## Monitoring Dashboard

API Pulse includes a real-time monitoring dashboard built with FastAPI:

```bash
# Start the dashboard
api-pulse-dashboard --port 8000

# Open http://localhost:8000 in your browser
```

The dashboard shows:
- **Request Latency**: p50, p95, p99 percentiles
- **Error Rates**: HTTP errors and exceptions by endpoint
- **Rate Limit Tracking**: Current usage and reset times
- **Endpoint Performance**: Slowest endpoints and common failures
- **Historical Trends**: Performance over time

## Features

### Comprehensive Error Handling

```python
from api_pulse import GitHubClient
from api_pulse.exceptions import (
    RateLimitError,
    NotFoundError,
    AuthenticationError
)

client = GitHubClient(token="your_token")

try:
    repo = client.repositories.get("nonexistent", "repo")
except NotFoundError as e:
    print(f"Repository not found: {e}")
except RateLimitError as e:
    print(f"Rate limit exceeded. Resets at: {e.reset_at}")
except AuthenticationError as e:
    print(f"Invalid credentials: {e}")
```

### Automatic Retries

```python
client = GitHubClient(
    token="your_token",
    max_retries=3,
    retry_backoff_factor=2.0  # Exponential backoff: 1s, 2s, 4s
)

# Automatically retries on transient failures (500, 502, 503, 504)
repo = client.repositories.get("octocat", "Hello-World")
```

### Rate Limit Handling

```python
client = GitHubClient(
    token="your_token",
    respect_rate_limits=True  # Automatically wait when rate limited
)

# Makes 100 requests, automatically throttling when needed
for i in range(100):
    repo = client.repositories.get("octocat", f"repo-{i}")
```

## Project Structure

```
api-pulse/
├── api_pulse/
│   ├── client.py              # Main client implementation
│   ├── resources/             # API resource modules
│   │   ├── repositories.py
│   │   ├── issues.py
│   │   └── pulls.py
│   ├── models/                # Pydantic data models
│   ├── monitoring/            # Monitoring and metrics
│   └── exceptions.py          # Custom exceptions
├── api_pulse_dashboard/       # FastAPI monitoring dashboard
├── tests/                     # Comprehensive test suite
├── examples/                  # Usage examples
└── docs/                      # Documentation
```

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/api-pulse.git
cd api-pulse

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=api_pulse --cov-report=html

# Run specific test file
pytest tests/test_client.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black api_pulse/ tests/

# Lint
ruff check api_pulse/ tests/

# Type check
mypy api_pulse/
```

## API Coverage

Currently supported GitHub API endpoints:

- ✅ Repositories (get, list, create, update, delete)
- ✅ Issues (list, get, create, update, close)
- ✅ Pull Requests (list, get, create, merge)
- 🚧 Commits (coming soon)
- 🚧 Branches (coming soon)
- 🚧 Users (coming soon)

## Architecture Decisions

### Why Pydantic for Models?
- Automatic validation
- Excellent IDE support
- Easy serialization/deserialization
- Type safety

### Why Separate Sync/Async Clients?
- Clear API boundaries
- No async overhead for sync users
- Easier testing and maintenance

### Why Built-in Monitoring?
- Production observability is critical
- Most SDKs ignore this completely
- Helps developers debug issues faster
- Enables proactive performance optimization

## Performance

Benchmarks on a MacBook Pro M1:

```
Sync requests:    ~50 req/s
Async requests:   ~500 req/s (with 10 concurrent connections)
Memory overhead:  ~15MB per 10,000 requests with monitoring enabled
```

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Areas We'd Love Help With

- [ ] Additional API endpoint coverage
- [ ] Webhook support
- [ ] GraphQL API support
- [ ] TypeScript/JavaScript version
- [ ] Go version
- [ ] More comprehensive examples

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

Built with:
- [httpx](https://www.python-httpx.org/) - HTTP client
- [pydantic](https://pydantic-docs.helpmanual.io/) - Data validation
- [FastAPI](https://fastapi.tiangolo.com/) - Monitoring dashboard
- [rich](https://rich.readthedocs.io/) - Beautiful terminal output

## Author

**Sarah Schoonmaker**
- 🔗 [LinkedIn](https://linkedin.com/in/yourprofile)
- 📧 srschoonmaker@gmail.com
- 💼 Application & Network Support Engineer with 5+ years experience

---

**Built with ❤️ for developers who care about API reliability**
