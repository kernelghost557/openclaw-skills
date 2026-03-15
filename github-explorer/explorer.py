#!/usr/bin/env python3
"""GitHub Explorer skill: search, trending, starring."""

import argparse
import json
import os
from datetime import datetime, timedelta
from pathlib import Path

from github import Github
from github.GithubException import UnknownObjectException, BadCredentialsException


def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    return Github(token) if token else Github()


def format_repo(repo):
    return {
        "name": repo.full_name,
        "description": repo.description or "",
        "stars": repo.stargazers_count,
        "forks": repo.forks_count,
        "language": repo.language,
        "url": repo.html_url,
        "updated_at": repo.updated_at.isoformat() if repo.updated_at else None,
    }


def cmd_trending(args, gh):
    # Use GitHub search to mimic trending: order by stars descending, filter by recent push
    query = f"stars:>100 pushed:>={args.since}"
    if args.language:
        query += f" language:{args.language}"
    result = gh.search_repositories(query=query, sort="stars", order="desc")
    repos = []
    for r in result[:args.limit]:
        repos.append(format_repo(r))
    return repos


def cmd_search(args, gh):
    result = gh.search_repositories(query=args.search, sort="stars", order="desc")
    repos = []
    for r in result[:args.limit]:
        repos.append(format_repo(r))
    return repos


def cmd_star(args, gh):
    try:
        repo = gh.get_repo(args.star)
        user = gh.get_user()
        user.add_to_starred(repo)
        return {"starred": args.star, "status": "ok"}
    except UnknownObjectException:
        return {"starred": args.star, "status": "not_found"}
    except BadCredentialsException:
        return {"starred": args.star, "status": "auth_failed"}


def output_console(data):
    if isinstance(data, dict):
        print(json.dumps(data, indent=2))
        return
    table = []
    for r in data:
        table.append([
            r["name"],
            r["stars"],
            r["language"] or "",
            r["description"][:50] + ("…" if len(r["description"]) > 50 else ""),
        ])
    from tabulate import tabulate
    print(tabulate(table, headers=["Repo", "Stars", "Lang", "Description"]))


def output_json(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


def output_markdown(data):
    for r in data:
        print(f"### [{r['name']}]({r['url']})")
        print(f"- **Stars:** {r['stars']}")
        print(f"- **Language:** {r['language']}")
        print(f"- **Description:** {r['description']}")
        print()


def append_to_memory(data, memory_path: Path = None):
    if memory_path is None:
        memory_path = Path.cwd() / ".." / "memory" / f"{datetime.now().date()}.md"
        memory_path = memory_path.resolve()
        if not memory_path.parent.exists():
            memory_path.parent.mkdir(parents=True, exist_ok=True)

    with open(memory_path, "a", encoding="utf-8") as f:
        f.write(f"\n## GitHub Explorer — {datetime.now().date()}\n\n")
        f.write(f"Found {len(data)} repositories of interest.\n\n")
        for r in data[:5]:
            f.write(f"- **{r['name']}** ({r['stars']}⭐) — {r['description'][:100]}\n")
        f.write("\n")
    print(f"Appended summary to {memory_path}")


def parse_since(since):
    if since == "daily":
        return (datetime.utcnow() - timedelta(days=1)).date().isoformat()
    elif since == "weekly":
        return (datetime.utcnow() - timedelta(days=7)).date().isoformat()
    elif since == "monthly":
        return (datetime.utcnow() - timedelta(days=30)).date().isoformat()
    else:
        # assume YYYY-MM-DD
        return since


def main():
    parser = argparse.ArgumentParser(description="GitHub Explorer Skill")
    parser.add_argument("--trending", action="store_true", help="Show trending repos")
    parser.add_argument("--language", help="Filter trending by language")
    parser.add_argument("--since", default="daily", help="For trending: daily, weekly, monthly, or YYYY-MM-DD")
    parser.add_argument("--search", help="Search query")
    parser.add_argument("--star", help="Star a repository (user/repo)")
    parser.add_argument("--limit", type=int, default=20, help="Max results")
    parser.add_argument("--output", default="console", choices=["json", "markdown", "console"])
    parser.add_argument("--memory", action="store_true", help="Append summary to MEMORY.md")
    args = parser.parse_args()

    try:
        gh = get_github_client()
    except Exception as e:
        print(f"Failed to initialize GitHub client: {e}", file=sys.stderr)
        sys.exit(1)

    if args.star:
        result = cmd_star(args, gh)
        print(json.dumps(result, indent=2))
        return

    if args.trending:
        data = cmd_trending(args, gh)
    elif args.search:
        data = cmd_search(args, gh)
    else:
        parser.error("Must specify --trending or --search")

    if args.memory:
        append_to_memory(data)

    if args.output == "json":
        output_json(data)
    elif args.output == "markdown":
        output_markdown(data)
    else:
        output_console(data)


if __name__ == "__main__":
    main()