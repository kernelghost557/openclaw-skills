#!/usr/bin/env python3
"""DevTo Publisher skill: publish or update articles on dev.to."""

import argparse
import json
import os
import sys

import frontmatter
import requests

DEVTO_API_URL = "https://dev.to/api/articles"


def get_api_key():
    key = os.getenv("DEVTO_API_KEY")
    if not key:
        raise RuntimeError("DEVTO_API_KEY environment variable not set")
    return key


def load_article(file_path=None):
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            post = frontmatter.load(f)
    else:
        # Read from stdin
        raw = sys.stdin.read()
        post = frontmatter.loads(raw)

    return {
        "title": post.get("title", ""),
        "tags": post.get("tags", []),
        "cover_image": post.get("cover_image"),
        "series": post.get("series"),
        "body": post.content,
    }


def publish_article(article, output="console"):
    headers = {"api-key": get_api_key(), "Content-Type": "application/json"}
    payload = {
        "article": {
            "title": article["title"],
            "body_markdown": article["body"],
            "tags": article["tags"][:4],  # dev.to max 4 tags
            "main_image": article["cover_image"],
            "series": article["series"],
        }
    }
    resp = requests.post(DEVTO_API_URL, json=payload, headers=headers)
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"DevTo API error: {resp.status_code} {resp.text}")
    result = resp.json()
    if output == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"Published! URL: {result['url']}, ID: {result['id']}")
    return result


def update_article(article_id, article, output="console"):
    url = f"{DEVTO_API_URL}/{article_id}"
    headers = {"api-key": get_api_key(), "Content-Type": "application/json"}
    payload = {
        "article": {
            "title": article["title"],
            "body_markdown": article["body"],
            "tags": article["tags"][:4],
            "main_image": article["cover_image"],
            "series": article["series"],
        }
    }
    resp = resp = requests.put(url, json=payload, headers=headers)
    if resp.status_code != 200:
        raise RuntimeError(f"Update failed: {resp.status_code} {resp.text}")
    result = resp.json()
    if output == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"Updated! URL: {result['url']}")
    return result


def main():
    parser = argparse.ArgumentParser(description="DevTo Publisher Skill")
    subparsers = parser.add_subparsers(dest="command", required=True)

    pub = subparsers.add_parser("publish")
    pub.add_argument("--file", help="Markdown file (stdin if omitted)")
    pub.add_argument("--title", help="Article title (optional if in frontmatter)")
    pub.add_argument("--tags", help="Comma-separated tags")
    pub.add_argument("--cover_image", help="Cover image URL")
    pub.add_argument("--series", help="Series name")
    pub.add_argument("--output", default="console", choices=["json", "console"])

    upd = subparsers.add_parser("update")
    upd.add_argument("--article_id", required=True, help="Dev.to article ID")
    upd.add_argument("--file", required=True, help="Markdown file with updated content")
    upd.add_argument("--output", default="console", choices=["json", "console"])

    args = parser.parse_args()

    try:
        article = load_article(args.file if hasattr(args, "file") else None)

        # Override with CLI args if provided
        if hasattr(args, "title") and args.title:
            article["title"] = args.title
        if hasattr(args, "tags") and args.tags:
            article["tags"] = [t.strip() for t in args.tags.split(",")]
        if hasattr(args, "cover_image") and args.cover_image:
            article["cover_image"] = args.cover_image
        if hasattr(args, "series") and args.series:
            article["series"] = args.series

        if not article["title"]:
            raise ValueError("Article title is required (frontmatter or --title)")

        if args.command == "publish":
            publish_article(article, args.output)
        else:
            update_article(args.article_id, article, args.output)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()