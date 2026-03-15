# Reddit Monitor

[![PyPI - Status](https://img.shields.io/pypi/status/reddit-monitor)](https://pypi.org/project/reddit-monitor/)
[![Python Versions](https://img.shields.io/pypi/pyversions/reddit-monitor)](https://pypi.org/project/reddit-monitor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Python package and command-line tool for monitoring Reddit subreddits. Fetches posts from subreddits with various sorting options and outputs in multiple formats. Can optionally append summaries to daily memory logs.

Part of the [OpenClaw](https://github.com/kernelghost557/openclaw) ecosystem.

## Features

- Fetch posts from any subreddit using Reddit API
- Multiple sorting options: hot, new, top, rising
- Multiple output formats: console table, JSON, markdown
- Optional integration with MEMORY.md system
- Configurable via environment variables
- Tested across Python 3.9-3.12
- Pre-commit hooks for code quality (black, ruff, mypy)
- Type hints and comprehensive test suite

## Installation

### From source (development)

```bash
cd reddit-monitor
pip install -e .
```

### With pip

```bash
pip install git+https://github.com/kernelghost557/openclaw-skills.git#subdirectory=reddit-monitor
```

## Configuration

Set the following environment variables:

- `REDDIT_CLIENT_ID` - Your Reddit app client ID (required)
- `REDDIT_CLIENT_SECRET` - Your Reddit app client secret (required)
- `REDDIT_USER_AGENT` - User agent string (default: `OpenClawSkill/1.0`)

You can create a Reddit app at https://www.reddit.com/prefs/apps. Choose "script" type.

Optionally, copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
# edit .env with your credentials
```

## Usage

### Command-line

```bash
# Fetch hot posts from r/python
openclaw-reddit-monitor --subreddit python --limit 10

# Fetch new posts, output as JSON
openclaw-reddit-monitor --subreddit selfhosted --sort new --output json

# Fetch top posts and append summary to MEMORY.md
openclaw-reddit-monitor --subreddit homelab --sort top --memory

# Markdown output to file
openclaw-reddit-monitor --subreddit opensource --output markdown > news.md
```

### As a Python module

```python
from reddit_monitor.monitor import fetch_posts, output_json
import os

os.environ["REDDIT_CLIENT_ID"] = "your_id"
os.environ["REDDIT_CLIENT_SECRET"] = "your_secret"

posts = fetch_posts("python", limit=10, sort="hot")
output_json(posts)
```

## Development

### Setup development environment

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Install nox for running tests
pip install nox
```

### Run tests

```bash
# Run tests across all Python versions with nox
nox -s tests

# Run tests only on current Python
pytest -v

# Run with coverage report
pytest --cov=reddit_monitor --cov-report=html
```

### Run linting and type checking

```bash
# Run all checks
nox -s lint
nox -s typecheck

# Or use pre-commit on all files
pre-commit run --all-files
```

### Build package

```bash
# Build source and wheel distributions
nox -s build

# Distributions will be in dist/
```

### Publishing to PyPI

```bash
# First, ensure you have twine configured
export TWINE_USERNAME=__token__
export TWINE_PASSWORD=your_pypi_api_token

# Publish
nox -s publish
```

## Project Structure

```
reddit-monitor/
├── pyproject.toml          # Package metadata and build config
├── README.md               # This file
├── requirements-dev.txt    # Development dependencies
├── .pre-commit-config.yaml # Pre-commit hooks
├── .env.example            # Example environment variables
├── noxfile.py              # Automated testing across Python versions
├── reddit_monitor/
│   ├── __init__.py
│   └── monitor.py          # Main module with CLI entry point
└── tests/
    ├── __init__.py
    └── test_reddit_monitor.py  # Unit tests with mocks
```

## License

MIT License. See LICENSE file for details (if added to main repo).

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests and linting pass
5. Submit a pull request

## Issues

Report issues on GitHub: https://github.com/kernelghost557/openclaw-skills/issues
