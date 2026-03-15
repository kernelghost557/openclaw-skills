# DevTo Publisher Skill

Publish articles to dev.to from local markdown files or stdin. Manage tags, cover image, and series.

## Usage

```bash
# Publish a local markdown file
python publisher.py publish --file article.md --title "My Post" --tags python,openclaw

# Publish from stdin
cat article.md | python publisher.py publish --title "Quick Post" --tags ai

# Update an existing article (needs article_id)
python publisher.py update --file edited.md --article_id 12345
```

## Options

- `publish` / `update` - action
- `--file` - markdown file path
- `--title` - article title (required for publish)
- `--tags` - comma-separated tags (max 4)
- `--cover_image` - URL for cover image
- `--series` - series name if part of a series
- `--article_id` - for update
- `--output` - console, json

## Requirements

- pip install -r requirements.txt
- Environment variable: `DEVTO_API_KEY` (get from dev.to settings)

## Notes

Markdown file frontmatter (optional) can override title/tags:

```markdown
---
title: "Real Title Here"
tags: ["python", "openclaw"]
cover_image: "https://example.com/image.png"
series: "My Series"
---
Content starts here...
```

## Integration

Can be invoked by OpenClaw to auto-publish notes, summaries, or project updates. Use after generating content with other skills.