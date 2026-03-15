#!/usr/bin/env python3
"""Reddit monitor skill: fetch posts from subreddits and optionally log to MEMORY.md."""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import praw
from tabulate import tabulate


def get_reddit_client() -> praw.Reddit:
    """Create and return a PRAW Reddit client from environment variables."""
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "OpenClawSkill/1.0")
    if not client_id or not client_secret:
        raise RuntimeError("REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set")
    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def fetch_posts(
    subreddit: str,
    limit: int = 25,
    sort: str = "hot",
    reddit_client: Optional[praw.Reddit] = None,
) -> List[Dict]:
    """
    Fetch posts from a subreddit.

    Args:
        subreddit: Subreddit name (without r/ prefix)
        limit: Number of posts to fetch
        sort: Sorting method - hot, new, top, rising
        reddit_client: Optional pre-configured PRAW client

    Returns:
        List of post dictionaries with keys: title, author, score, url, created_utc,
        permalink, selftext

    Raises:
        ValueError: If sort option is invalid
        RuntimeError: If Reddit client cannot be created
    """
    if reddit_client is None:
        reddit = get_reddit_client()
    else:
        reddit = reddit_client

    sub = reddit.subreddit(subreddit)
    if sort == "hot":
        posts = sub.hot(limit=limit)
    elif sort == "new":
        posts = sub.new(limit=limit)
    elif sort == "top":
        posts = sub.top(limit=limit)
    elif sort == "rising":
        posts = sub.rising(limit=limit)
    else:
        raise ValueError(f"Unknown sort: {sort}")

    results = []
    for p in posts:
        results.append({
            "title": p.title,
            "author": str(p.author),
            "score": p.score,
            "url": p.url,
            "created_utc": p.created_utc,
            "permalink": f"https://reddit.com{p.permalink}",
            "selftext": p.selftext[:200] if p.selftext else "",
        })
    return results


def output_console(posts: List[Dict]) -> None:
    """Print posts to stdout in a formatted table."""
    table = []
    for p in posts:
        table.append([
            p["title"][:50] + ("…" if len(p["title"]) > 50 else ""),
            p["author"],
            p["score"],
            p["url"][:30],
        ])
    print(tabulate(table, headers=["Title", "Author", "Score", "URL"]))


def output_json(posts: List[Dict]) -> None:
    """Print posts to stdout as JSON."""
    print(json.dumps(posts, indent=2, ensure_ascii=False))


def output_markdown(posts: List[Dict]) -> None:
    """Print posts to stdout in markdown format."""
    for p in posts:
        print(f"### {p['title']}")
        print(f"- **Author:** {p['author']}")
        print(f"- **Score:** {p['score']}")
        print(f"- **URL:** {p['url']}")
        print(f"- **Posted:** {datetime.utcfromtimestamp(p['created_utc']).isoformat()} UTC")
        if p["selftext"]:
            print(f"> {p['selftext']}…")
        print()


def append_to_memory(
    posts: List[Dict],
    subreddit: str,
    memory_path: Optional[Path] = None,
) -> None:
    """
    Append a summary of posts to the daily memory file.

    Args:
        posts: List of post dictionaries
        subreddit: Subreddit name
        memory_path: Optional custom path to memory file.
            Defaults to workspace/memory/YYYY-MM-DD.md
    """
    if memory_path is None:
        memory_path = Path.cwd() / ".." / "memory" / f"{datetime.now().date()}.md"
        memory_path = memory_path.resolve()
        if not memory_path.parent.exists():
            memory_path.parent.mkdir(parents=True, exist_ok=True)

    with open(memory_path, "a", encoding="utf-8") as f:
        f.write(f"\n## Reddit: r/{subreddit} — {datetime.now().date()}\n\n")
        f.write(f"Fetched {len(posts)} posts from r/{subreddit}.\n\n")
        for p in posts[:5]:
            f.write(f"- **{p['title']}** (score {p['score']}) — {p['url']}\n")
        f.write("\n")
    print(f"Appended summary to {memory_path}", file=sys.stderr)


def main() -> None:
    """CLI entry point for the reddit-monitor skill."""
    parser = argparse.ArgumentParser(description="Reddit Monitor Skill")
    parser.add_argument("--subreddit", required=True, help="Subreddit name")
    parser.add_argument("--limit", type=int, default=25, help="Number of posts")
    parser.add_argument(
        "--sort",
        default="hot",
        choices=["hot", "new", "top", "rising"],
        help="Sorting method"
    )
    parser.add_argument(
        "--output",
        default="console",
        choices=["json", "markdown", "console"],
        help="Output format"
    )
    parser.add_argument(
        "--memory",
        action="store_true",
        help="Append summary to MEMORY.md"
    )
    args = parser.parse_args()

    try:
        posts = fetch_posts(args.subreddit, args.limit, args.sort)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.memory:
        append_to_memory(posts, args.subreddit)

    if args.output == "json":
        output_json(posts)
    elif args.output == "markdown":
        output_markdown(posts)
    else:
        output_console(posts)


if __name__ == "__main__":
    main()
