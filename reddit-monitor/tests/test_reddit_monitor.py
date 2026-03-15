"""Comprehensive tests for reddit_monitor.monitor module."""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from reddit_monitor.monitor import (
    append_to_memory,
    fetch_posts,
    get_reddit_client,
    main,
    output_console,
    output_json,
    output_markdown,
)


@pytest.fixture
def mock_praw():
    """Create mock PRAW objects."""
    with patch("reddit_monitor.monitor.praw") as mock_praw:
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()

        # Create mock post objects
        mock_post1 = MagicMock()
        mock_post1.title = "Test Post 1"
        mock_post1.author = MagicMock()
        mock_post1.author.__str__ = lambda self: "test_user1"
        mock_post1.score = 100
        mock_post1.url = "https://example.com/post1"
        mock_post1.created_utc = 1700000000.0
        mock_post1.permalink = "/r/test/comments/abc123/test_post_1/"
        mock_post1.selftext = "This is a test selftext"

        mock_post2 = MagicMock()
        mock_post2.title = "Test Post 2"
        mock_post2.author = MagicMock()
        mock_post2.author.__str__ = lambda self: "test_user2"
        mock_post2.score = 50
        mock_post2.url = "https://example.com/post2"
        mock_post2.created_utc = 1700000001.0
        mock_post2.permalink = "/r/test/comments/def456/test_post_2/"
        mock_post2.selftext = None

        mock_subreddit.hot.return_value = [mock_post1, mock_post2]
        mock_subreddit.new.return_value = [mock_post2, mock_post1]
        mock_subreddit.top.return_value = [mock_post1]
        mock_subreddit.rising.return_value = [mock_post2]

        mock_reddit.subreddit.return_value = mock_subreddit
        mock_praw.Reddit.return_value = mock_reddit

        yield mock_praw


class TestGetRedditClient:
    """Tests for get_reddit_client function."""

    def test_success(self, monkeypatch):
        """Test successful client creation."""
        monkeypatch.setenv("REDDIT_CLIENT_ID", "test_id")
        monkeypatch.setenv("REDDIT_CLIENT_SECRET", "test_secret")
        monkeypatch.setenv("REDDIT_USER_AGENT", "TestAgent/1.0")

        with patch("reddit_monitor.monitor.praw") as mock_praw:
            mock_reddit = MagicMock()
            mock_praw.Reddit.return_value = mock_reddit

            client = get_reddit_client()

            assert client is mock_reddit
            mock_praw.Reddit.assert_called_once_with(
                client_id="test_id",
                client_secret="test_secret",
                user_agent="TestAgent/1.0",
            )

    def test_missing_client_id(self, monkeypatch):
        """Test error when CLIENT_ID is missing."""
        monkeypatch.delenv("REDDIT_CLIENT_ID", raising=False)
        monkeypatch.setenv("REDDIT_CLIENT_SECRET", "test_secret")

        with pytest.raises(RuntimeError, match="REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set"):
            get_reddit_client()

    def test_missing_client_secret(self, monkeypatch):
        """Test error when CLIENT_SECRET is missing."""
        monkeypatch.setenv("REDDIT_CLIENT_ID", "test_id")
        monkeypatch.delenv("REDDIT_CLIENT_SECRET", raising=False)

        with pytest.raises(RuntimeError, match="REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set"):
            get_reddit_client()

    def test_default_user_agent(self, monkeypatch):
        """Test default user agent is used when not set."""
        monkeypatch.setenv("REDDIT_CLIENT_ID", "test_id")
        monkeypatch.setenv("REDDIT_CLIENT_SECRET", "test_secret")
        monkeypatch.delenv("REDDIT_USER_AGENT", raising=False)

        with patch("reddit_monitor.monitor.praw") as mock_praw:
            mock_reddit = MagicMock()
            mock_praw.Reddit.return_value = mock_reddit

            get_reddit_client()

            mock_praw.Reddit.assert_called_once_with(
                client_id="test_id",
                client_secret="test_secret",
                user_agent="OpenClawSkill/1.0",
            )


class TestFetchPosts:
    """Tests for fetch_posts function."""

    def test_fetch_hot(self, mock_praw):
        """Test fetching hot posts."""
        with patch.dict(os.environ, {
            "REDDIT_CLIENT_ID": "test_id",
            "REDDIT_CLIENT_SECRET": "test_secret"
        }):
            posts = fetch_posts("test", limit=2, sort="hot")

        assert len(posts) == 2
        assert posts[0]["title"] == "Test Post 1"
        assert posts[0]["author"] == "test_user1"
        assert posts[0]["score"] == 100
        assert posts[0]["selftext"] == "This is a test selftext"
        assert posts[1]["title"] == "Test Post 2"

    def test_fetch_new(self, mock_praw):
        """Test fetching new posts."""
        with patch.dict(os.environ, {
            "REDDIT_CLIENT_ID": "test_id",
            "REDDIT_CLIENT_SECRET": "test_secret"
        }):
            posts = fetch_posts("test", limit=2, sort="new")

        assert len(posts) == 2
        assert posts[0]["title"] == "Test Post 2"

    def test_fetch_top(self, mock_praw):
        """Test fetching top posts."""
        with patch.dict(os.environ, {
            "REDDIT_CLIENT_ID": "test_id",
            "REDDIT_CLIENT_SECRET": "test_secret"
        }):
            posts = fetch_posts("test", limit=1, sort="top")

        assert len(posts) == 1
        assert posts[0]["title"] == "Test Post 1"

    def test_fetch_rising(self, mock_praw):
        """Test fetching rising posts."""
        with patch.dict(os.environ, {
            "REDDIT_CLIENT_ID": "test_id",
            "REDDIT_CLIENT_SECRET": "test_secret"
        }):
            posts = fetch_posts("test", limit=1, sort="rising")

        assert len(posts) == 1
        assert posts[0]["title"] == "Test Post 2"

    def test_invalid_sort(self, mock_praw):
        """Test invalid sort option raises ValueError."""
        with patch.dict(os.environ, {
            "REDDIT_CLIENT_ID": "test_id",
            "REDDIT_CLIENT_SECRET": "test_secret"
        }):
            with pytest.raises(ValueError, match="Unknown sort: invalid"):
                fetch_posts("test", sort="invalid")

    def test_custom_client(self, mock_praw):
        """Test using a pre-configured client."""
        mock_client = MagicMock()
        mock_sub = MagicMock()
        mock_sub.hot.return_value = []
        mock_client.subreddit.return_value = mock_sub

        posts = fetch_posts("test", reddit_client=mock_client)

        mock_client.subreddit.assert_called_once_with("test")
        mock_sub.hot.assert_called_once()


class TestOutputFunctions:
    """Tests for output functions."""

    def test_output_json(self, capsys):
        """Test JSON output format."""
        posts = [{
            "title": "Test",
            "author": "user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": "body"
        }]
        output_json(posts)

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output == posts

    def test_output_markdown(self, capsys):
        """Test markdown output format."""
        posts = [{
            "title": "Test Post",
            "author": "test_user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": "Test selftext"
        }]
        output_markdown(posts)

        captured = capsys.readouterr()
        assert "### Test Post" in captured.out
        assert "**Author:** test_user" in captured.out
        assert "**Score:** 100" in captured.out
        assert "> Test selftext" in captured.out

    def test_output_console(self, capsys):
        """Test console table output."""
        posts = [{
            "title": "Test Post",
            "author": "user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": ""
        }]
        output_console(posts)

        captured = capsys.readouterr()
        assert "Test Post" in captured.out
        assert "user" in captured.out
        assert "100" in captured.out

    def test_console_truncates_title(self, capsys):
        """Test that console output truncates long titles."""
        long_title = "A" * 100
        posts = [{
            "title": long_title,
            "author": "user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": ""
        }]
        output_console(posts)

        captured = capsys.readouterr()
        # Title should be truncated to 50 chars + ellipsis
        assert (long_title[:50] + "…") in captured.out


class TestAppendToMemory:
    """Tests for append_to_memory function."""

    def test_append_default_path(self, tmp_path, monkeypatch):
        """Test appending to default memory file."""
        # Set up a fake workspace structure
        fake_workspace = tmp_path / "workspace"
        fake_memory = fake_workspace / "memory"
        fake_memory.mkdir(parents=True)

        # Mock Path.cwd() to return our fake workspace
        monkeypatch.chdir(fake_workspace)

        posts = [
            {
                "title": f"Post {i}",
                "author": f"user{i}",
                "score": i * 10,
                "url": f"https://example.com/post{i}",
                "created_utc": 1700000000.0 + i,
                "permalink": f"https://reddit.com/r/test/comments/abc{i}/",
                "selftext": ""
            }
            for i in range(1, 4)
        ]

        # Should not raise an error
        append_to_memory(posts, "testsubreddit")

        # Check the file was created
        today = datetime.now().date()
        memory_file = fake_memory / f"{today}.md"
        assert memory_file.exists()

        content = memory_file.read_text()
        assert "## Reddit: r/testsubreddit" in content
        assert "Fetched 3 posts" in content
        # Should include first 5 posts, we have 3 so all
        for i in range(1, 4):
            assert f"**Post {i}**" in content

    def test_append_custom_path(self, tmp_path):
        """Test appending to a custom path."""
        custom_path = tmp_path / "custom_memory.md"
        posts = [{
            "title": "Test Post",
            "author": "user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": ""
        }]

        append_to_memory(posts, "test", memory_path=custom_path)

        assert custom_path.exists()
        content = custom_path.read_text()
        assert "## Reddit: r/test" in content
        assert "**Test Post**" in content

    def test_append_creates_parent_dir(self, tmp_path):
        """Test that parent directory is created if not exists."""
        custom_path = tmp_path / "deeply" / "nested" / "memory.md"
        posts = [{
            "title": "Test",
            "author": "user",
            "score": 100,
            "url": "https://example.com",
            "created_utc": 1700000000.0,
            "permalink": "https://reddit.com/r/test/comments/abc/",
            "selftext": ""
        }]

        assert not custom_path.parent.exists()
        append_to_memory(posts, "test", memory_path=custom_path)
        assert custom_path.parent.exists()
        assert custom_path.exists()


class TestMain:
    """Tests for main CLI function."""

    @patch("reddit_monitor.monitor.sys.argv")
    @patch("reddit_monitor.monitor.fetch_posts")
    @patch("reddit_monitor.monitor.output_console")
    def test_basic_run(self, mock_output, mock_fetch, mock_argv, capsys):
        """Test basic CLI execution."""
        mock_argv.__getitem__.side_effect = lambda i: [
            "monitor.py",
            "--subreddit", "python",
            "--limit", "10",
        ][i]
        mock_argv.__len__.return_value = 3

        mock_fetch.return_value = [
            {
                "title": "Test",
                "author": "user",
                "score": 100,
                "url": "https://example.com",
                "created_utc": 1700000000.0,
                "permalink": "https://reddit.com/r/test/comments/abc/",
                "selftext": ""
            }
        ]

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 0
        mock_fetch.assert_called_once_with("python", 10, "hot")
        mock_output.assert_called_once()

    @patch("reddit_monitor.monitor.sys.argv")
    @patch("reddit_monitor.monitor.fetch_posts")
    @patch("reddit_monitor.monitor.output_json")
    def test_json_output(self, mock_output, mock_fetch, mock_argv):
        """Test JSON output format."""
        mock_argv.__getitem__.side_effect = lambda i: [
            "monitor.py",
            "--subreddit", "python",
            "--output", "json",
        ][i]
        mock_argv.__len__.return_value = 3

        mock_fetch.return_value = [{"title": "Test"}]

        with pytest.raises(SystemExit):
            main()

        mock_output.assert_called_once()

    @patch("reddit_monitor.monitor.sys.argv")
    @patch("reddit_monitor.monitor.fetch_posts")
    @patch("reddit_monitor.monitor.append_to_memory")
    @patch("reddit_monitor.monitor.output_markdown")
    def test_memory_flag(self, mock_output, mock_append, mock_fetch, mock_argv):
        """Test memory flag triggers append_to_memory."""
        mock_argv.__getitem__.side_effect = lambda i: [
            "monitor.py",
            "--subreddit", "python",
            "--memory",
        ][i]
        mock_argv.__len__.return_value = 2

        mock_fetch.return_value = [{"title": "Test"}]

        with pytest.raises(SystemExit):
            main()

        mock_append.assert_called_once()
        mock_output.assert_called_once()

    @patch("reddit_monitor.monitor.sys.argv")
    @patch("reddit_monitor.monitor.fetch_posts", side_effect=Exception("API Error"))
    def test_error_exit(self, mock_fetch, mock_argv):
        """Test that exceptions cause clean exit with code 1."""
        mock_argv.__getitem__.side_effect = lambda i: [
            "monitor.py",
            "--subreddit", "python",
        ][i]
        mock_argv.__len__.return_value = 3

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 1
