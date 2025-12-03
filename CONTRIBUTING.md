# Contributing to API Pulse

Thank you for your interest in contributing to API Pulse! We welcome contributions from the community.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:

- **Description**: Clear description of the problem
- **Steps to Reproduce**: Minimal code example that reproduces the issue
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Environment**: Python version, OS, relevant package versions

### Suggesting Features

We love feature suggestions! Please open an issue with:

- **Use Case**: Why this feature would be useful
- **Proposed Solution**: How you envision it working
- **Alternatives**: Other approaches you've considered

### Submitting Pull Requests

1. **Fork the repository** and create a branch from `main`
2. **Make your changes** following our coding standards
3. **Write tests** for new functionality
4. **Update documentation** if needed
5. **Run the test suite** to ensure everything passes
6. **Submit a pull request** with a clear description

## 🛠️ Development Setup

### Prerequisites

- Python 3.9 or higher
- pip and virtualenv

### Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/api-pulse.git
cd api-pulse

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks (optional but recommended)
pip install pre-commit
pre-commit install
```

### Environment Variables

Create a `.env` file for testing:

```bash
GITHUB_TOKEN=your_test_token
ALPHA_VANTAGE_API_KEY=your_test_key
# SpaceX requires no authentication
```

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=api_pulse --cov-report=html

# Run specific test file
pytest tests/test_client.py -v

# Run with verbose output
pytest -vv
```

## 🎨 Code Style

We use automated tools to maintain code quality:

### Formatting

```bash
# Format code with Black (line length 100)
black api_pulse tests examples

# Check formatting without changes
black --check api_pulse tests examples
```

### Linting

```bash
# Run Ruff linter
ruff check api_pulse tests examples

# Auto-fix issues
ruff check --fix api_pulse tests examples
```

### Type Checking

```bash
# Run mypy type checker
mypy api_pulse
```

### Run All Checks

```bash
# Format, lint, and type check
black api_pulse tests examples
ruff check api_pulse tests examples
mypy api_pulse
pytest
```

## 📋 Coding Standards

### General Guidelines

- **Python Version**: Target Python 3.9+
- **Type Hints**: All functions should have type hints
- **Docstrings**: All public functions/classes need docstrings
- **Line Length**: Maximum 100 characters
- **Imports**: Group and sort imports (standard lib, third-party, local)

### Code Style

```python
# Good: Type hints, docstring, clear variable names
def get_repository(owner: str, name: str) -> Dict[str, Any]:
    """
    Get repository information.

    Args:
        owner: Repository owner username
        name: Repository name

    Returns:
        Dictionary containing repository data

    Raises:
        NotFoundError: If repository doesn't exist
    """
    endpoint = f"repos/{owner}/{name}"
    return self.get(endpoint)

# Bad: No types, no docstring, unclear
def get_repo(o, n):
    return self.get(f"repos/{o}/{n}")
```

### Error Handling

```python
# Good: Specific exceptions with helpful messages
try:
    data = response.json()
except json.JSONDecodeError as e:
    raise APIError(f"Invalid JSON response: {e}") from e

# Bad: Bare except, unclear error
try:
    data = response.json()
except:
    raise Exception("Error")
```

### Testing

```python
# Good: Clear test name, arrange/act/assert pattern
def test_get_repository_returns_correct_data():
    # Arrange
    client = GitHubClient(token="test_token")

    # Act
    repo = client.get("repos/octocat/Hello-World")

    # Assert
    assert repo["name"] == "Hello-World"
    assert "stargazers_count" in repo

# Bad: Unclear name, no structure
def test1():
    c = Client("token")
    r = c.get("repos/octocat/Hello-World")
    assert r
```

## 📝 Documentation

### Docstring Format

We use Google-style docstrings:

```python
def query_repository(self, owner: str, name: str) -> Dict[str, Any]:
    """
    Query a repository using GraphQL.

    This is a convenience method that fetches common repository
    fields in a single request.

    Args:
        owner: Repository owner username
        name: Repository name

    Returns:
        Dictionary containing:
            - name: Repository name
            - stargazerCount: Number of stars
            - forkCount: Number of forks
            - issues: Open issue count

    Raises:
        APIError: If GraphQL query fails
        NotFoundError: If repository doesn't exist

    Example:
        >>> client = GitHubGraphQLClient(token="...")
        >>> repo = client.query_repository("python", "cpython")
        >>> print(f"Stars: {repo['stargazerCount']}")
    """
```

### README Updates

If your change affects usage, update the README:

- Add new examples for new features
- Update API coverage section
- Add new dependencies to installation

## 🏗️ Project Structure

```
api-pulse/
├── api_pulse/              # Main package
│   ├── __init__.py        # Package exports
│   ├── client.py          # GitHub REST client
│   ├── graphql_client.py  # GitHub GraphQL client
│   ├── alphavantage_client.py  # Alpha Vantage client
│   ├── spacex_client.py   # SpaceX GraphQL client
│   ├── exceptions.py      # Custom exceptions
│   └── monitoring/        # Monitoring module
│       ├── __init__.py
│       └── metrics.py     # Metrics collection
├── tests/                 # Test suite
│   ├── test_client.py
│   └── test_*.py
├── examples/              # Usage examples
│   ├── basic_usage.py
│   └── *.py
└── docs/                  # Documentation
```

## 🐛 Adding New Features

### Adding a New API Client

1. Create new client file: `api_pulse/newapi_client.py`
2. Inherit from base patterns (see existing clients)
3. Include metrics collector integration
4. Add comprehensive docstrings
5. Export from `__init__.py`
6. Create tests: `tests/test_newapi_client.py`
7. Create example: `examples/newapi_usage.py`
8. Update README with new API

### Adding New Metrics

1. Update `api_pulse/monitoring/metrics.py`
2. Add new metric properties/methods
3. Update `print_summary()` for display
4. Add tests for new metrics
5. Update examples to show new metrics

## ✅ Pull Request Checklist

Before submitting your PR, ensure:

- [ ] Code follows style guidelines (Black, Ruff, mypy)
- [ ] All tests pass (`pytest`)
- [ ] New code has tests (maintain 80%+ coverage)
- [ ] Docstrings added for new functions/classes
- [ ] README updated if needed
- [ ] CHANGELOG.md updated (if exists)
- [ ] No breaking changes (or clearly documented)
- [ ] Branch is up to date with main

## 🔍 Review Process

1. **Automated Checks**: GitHub Actions runs tests and linting
2. **Code Review**: Maintainer reviews code quality and design
3. **Discussion**: Address any feedback or questions
4. **Approval**: Once approved, PR will be merged

## 💡 Good First Issues

Look for issues labeled `good-first-issue` - these are great starting points for new contributors.

## 📧 Questions?

- Open an issue for bugs or feature requests
- Start a discussion for questions or ideas
- Email: srschoonmaker@gmail.com

## 📜 Code of Conduct

Be respectful and constructive. We're all here to learn and build something useful together.

## 🎉 Recognition

Contributors will be recognized in:

- README.md acknowledgments
- Release notes
- GitHub contributors page

Thank you for contributing to API Pulse! 🚀
