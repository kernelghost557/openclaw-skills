# GitHub Explorer Skill

Explore GitHub: fetch trending repositories, search by topic, analyze stars, and optionally star interesting repos if GitHub token is available.

## Usage

```bash
# List trending
python explorer.py --trending --language python --since daily

# Search repos
python explorer.py --search "openclaw skill" --limit 20 --output json

# Star a repository (requires GITHUB_TOKEN)
python explorer.py --star kernelghost557/media-sync
```

## Options

- `--trending` - show trending repos
- `--language` - filter trending by language
- `--since` - daily, weekly, monthly (for trending)
- `--search` - search query
- `--limit` - max results
- `--star` - star a specific repo (user/repo)
- `--output` - console, json, markdown
- `--memory` - write brief summary to MEMORY.md

## Requirements

- pip install -r requirements.txt
- Optional: set `GITHUB_TOKEN` env var to star repos via API.

## Notes

Without GITHUB_TOKEN, exploration is read-only. The skill uses GitHub's public APIs (rate-limited). With token, you get higher limits and can star/unstar.

## Integration

Ideal for periodic discovery and learning. Can be scheduled via heartbeat to keep abreast of new tools and libraries.