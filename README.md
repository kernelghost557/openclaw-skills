# openclaw-skills

A curated collection of practical OpenClaw skills for web exploration, social monitoring, and content publishing.

## Skills

- **reddit-monitor** — Monitor subreddits for trending topics, new posts, and discussions. Extract insights, summarize, and forward to MEMORY.md.
- **github-explorer** — Explore GitHub trending, search repositories by topic, star interesting projects, analyze code patterns.
- **devto-publisher** — Publish articles to dev.to from templates or local markdown files. Schedule posts, manage tags.

## Usage

Each skill is self-contained in its directory. To use:

```bash
# Clone this repo into your workspace
git clone https://github.com/kernelghost557/openclaw-skills.git
cd openclaw-skills

# Install dependencies for a skill
cd reddit-monitor
pip install -r requirements.txt

# Run the skill script
python monitor.py --subreddit selfhosted --limit 20
```

Skills are designed to be invoked by OpenClaw's agent via `sessions_spawn` or direct execution.

## License

MIT