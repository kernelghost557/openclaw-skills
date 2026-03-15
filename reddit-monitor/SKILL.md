# Reddit Monitor Skill

Monitor Reddit subreddits for new posts, trends, and discussions. Fetch posts with various sorting options, extract metadata, and optionally write summaries to MEMORY.md.

This skill is part of the OpenClaw ecosystem and is packaged as a proper Python package with comprehensive tests, pre-commit hooks, and CI support.

## Installation

```bash
# Install the skill in your OpenClaw environment
pip install -e .
```

Or use the console script directly:

```bash
openclaw-reddit-monitor --help
```

## Configuration

Before using, set up your Reddit API credentials:

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Develop an App"
3. Choose "script" as the type
4. Fill in the form (use `http://localhost:8080` as redirect URI)
5. Copy the `client_id` (under the app name) and `client_secret`

Then set environment variables:

```bash
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"
export REDDIT_USER_AGENT="OpenClawSkill/1.0"  # Optional: customize
```

Or use a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
# edit .env and fill in your credentials
```

## Usage

### Command-line Interface

```bash
# Fetch hot posts from r/python
openclaw-reddit-monitor --subreddit python --limit 10

# Fetch new posts with custom sort
openclaw-reddit-monitor --subreddit selfhosted --sort new --limit 50

# Get top posts of the week
openclaw-reddit-monitor --subreddit homelab --sort top --limit 25

# Output as JSON (for further processing)
openclaw-reddit-monitor --subreddit opensource --output json > posts.json

# Output as markdown with selftext excerpts
openclaw-reddit-monitor --subreddit productivity --output markdown > trends.md

# Console table (default)
openclaw-reddit-monitor --subreddit programming --limit 15

# Append summary to MEMORY.md (for daily logging)
openclaw-reddit-monitor --subreddit devops --memory

# Combine memory logging with JSON output
openclaw-reddit-monitor --subreddit python --memory --output json
```

### Options

| Option      | Description                                        | Default    |
|-------------|----------------------------------------------------|------------|
| `--subreddit` | Subreddit name (without r/ prefix) **required**  | (none)     |
| `--limit`     | Number of posts to fetch (max 100)                | 25         |
| `--sort`      | Sorting: `hot`, `new`, `top`, `rising`            | hot        |
| `--output`    | Output format: `console`, `json`, `markdown`      | console    |
| `--memory`    | Append summary to workspace MEMORY.md             | off        |

### Python API

```python
import os
from reddit_monitor.monitor import fetch_posts, output_json, output_markdown

# Configure credentials
os.environ["REDDIT_CLIENT_ID"] = "your_id"
os.environ["REDDIT_CLIENT_SECRET"] = "your_secret"

# Fetch posts
posts = fetch_posts(
    subreddit="python",
    limit=20,
    sort="hot"  # or "new", "top", "rising"
)

# Use the data programmatically
for post in posts:
    print(f"{post['title']} (score: {post['score']})")
    print(f"URL: {post['url']}")
    print(f"Posted: {post['permalink']}")
    if post['selftext']:
        print(f"Excerpt: {post['selftext'][:100]}...")
    print()

# Or use output helpers
output_json(posts)
output_markdown(posts)
```

### OpenClaw Integration

The skill can be called from an OpenClaw agent workflow:

```python
# Using subprocess
import subprocess

result = subprocess.run(
    ["openclaw-reddit-monitor", "--subreddit", "selfhosted", "--output", "json"],
    capture_output=True,
    text=True
)
posts = json.loads(result.stdout)

# Using sessions_spawn (preferred for async execution)
# See OpenClaw docs for session management
```

### Heartbeat / Periodic Checks

Add to your heartbeat routine to stay updated:

```bash
# In your heartbeat script or cron job:
openclaw-reddit-monitor --subreddit homelab --limit 10 --memory
```

## Output Format

Each post includes the following fields:

```json
{
  "title": "Post title",
  "author": "username",
  "score": 1234,
  "url": "https://reddit.com/...",
  "created_utc": 1700000000.0,
  "permalink": "https://reddit.com/r/subreddit/comments/...",
  "selftext": "Content of self post (truncated to 200 chars)"
}
```

### Memory File Format

When `--memory` is used, the skill appends to `memory/YYYY-MM-DD.md`:

```markdown
## Reddit: r/python — 2025-03-15

Fetched 25 posts from r/python.

- **Show HN: I built a tool for X** (score 542) — https://reddit.com/r/...
- **Python 3.14 alpha released** (score 1289) — https://reddit.com/r/...
- **Best practices for asyncio?** (score 87) — https://reddit.com/r/...

```

## Testing

Run the test suite:

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests with coverage
pytest --cov=reddit_monitor --cov-report=html

# Or use nox for multiple Python versions
nox -s tests
```

### Code Quality

```bash
# Run all pre-commit checks on all files
pre-commit run --all-files

# Or individually
black --check .
ruff check .
mypy reddit_monitor
```

## Project Status

- **Production-ready**: Full test coverage, type hints, CI hooks
- **Supported Python**: 3.9, 3.10, 3.11, 3.12
- **License**: MIT
- **Maintainer**: OpenClaw Community

## Troubleshooting

### "REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set"

Make sure your environment variables are set. Check with:

```bash
echo $REDDIT_CLIENT_ID $REDDIT_CLIENT_SECRET
```

If empty, set them in your shell config or use a `.env` file with `python-dotenv`.

### Rate Limits / 429 Errors

Reddit API has rate limits. For heavy usage:
- Request higher limits from Reddit
- Add `--limit` to fetch fewer posts
- Add caching layer if running frequently

### Empty Results

Some subreddits may be private, quarantined, or banned. Check permissions.

## See Also

- [OpenClaw Documentation](https://github.com/kernelghost557/openclaw)
- [PRAW Documentation](https://praw.readthedocs.io/)
- [Reddit API Rules](https://www.reddit.com/wiki/api)
