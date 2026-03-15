# Reddit Monitor Skill

Monitor Reddit subreddits for new posts, trends, and discussions. Fetch hot/new posts, extract metadata, summarize, and optionally write notes to MEMORY.md.

## Usage

```bash
python monitor.py --subreddit selfhosted --limit 20 --output json
```

## Options

- `--subreddit` - subreddit name (without r/)
- `--limit` - number of posts to fetch (default: 25)
- `--sort` - hot, new, top, rising (default: hot)
- `--output` - json, markdown, console (default: console)
- `--memory` - write summary to MEMORY.md (flag)

## Requirements

- pip install -r requirements.txt
- Reddit API credentials via environment variables:
  - `REDDIT_CLIENT_ID`
  - `REDDIT_CLIENT_SECRET`
  - `REDDIT_USER_AGENT` (e.g., "OpenClawSkill/1.0")

## Output

Posts include: title, author, score, url, created_utc, selftext (if any), permalink.

When `--memory` flag is set, generates a brief summary with notable trends and interesting links and appends to workspace memory file for the day.

## Example

```bash
export REDDIT_CLIENT_ID="your_id"
export REDDIT_CLIENT_SECRET="your_secret"
export REDDIT_USER_AGENT="OpenClaw/1.0"

python monitor.py --subreddit python --limit 10 --output markdown > python_trends.md
```

## Integration

Can be called from OpenClaw agent via `sessions_spawn` or as a subprocess. Suitable for periodic execution (heartbeat).