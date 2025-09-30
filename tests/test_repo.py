import pandas as pd
from datetime import datetime, timedelta
import pytest
from src.repo_miner import fetch_issues

# Dummy classes for testing
class DummyIssue:
    def __init__(self, id, number, title, user, state, created_at, closed_at, comments, pull_request=False):
        self.id = id
        self.number = number
        self.title = title
        self.user = type("User", (), {"login": user})()
        self.state = state
        self.created_at = created_at
        self.closed_at = closed_at
        self.comments = comments
        self.pull_request = {"url": "dummy"} if pull_request else None  # simulate PR

class DummyRepo:
    def __init__(self, issues):
        self.issues = issues

    def get_issues(self, state="all"):
        return self.issues

# Test PRs are excluded
def test_prs_excluded(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "dummy_token")
    issues = [
        DummyIssue(1, 101, "Issue A", "alice", "open", datetime.now(), None, 0),
        DummyIssue(2, 102, "PR B", "bob", "closed", datetime.now(), datetime.now(), 1, pull_request=True)
    ]
    dummy_repo = DummyRepo(issues)
    monkeypatch.setattr("src.repo_miner.Github.get_repo", lambda self, repo_name: dummy_repo)

    df = fetch_issues("any/repo", state="all")
    assert "PR B" not in df["title"].values  # PR should be excluded
    assert len(df) == 1

# Test ISO-8601 date parsing
def test_dates_iso_format(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "dummy_token")
    created = datetime(2025, 9, 25, 10, 35)
    closed = datetime(2025, 9, 27, 12, 0)
    issues = [DummyIssue(1, 101, "Issue", "alice", "closed", created, closed, 0)]
    dummy_repo = DummyRepo(issues)
    monkeypatch.setattr("src.repo_miner.Github.get_repo", lambda self, repo_name: dummy_repo)

    df = fetch_issues("any/repo")
    assert df["created_at"].iloc[0] == created.isoformat()
    assert df["closed_at"].iloc[0] == closed.isoformat()

# Test open_duration_days calculation
def test_open_duration_days(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "dummy_token")
    created = datetime(2025, 9, 25)
    closed = datetime(2025, 9, 27)
    issues = [DummyIssue(1, 101, "Issue", "alice", "closed", created, closed, 0)]
    dummy_repo = DummyRepo(issues)
    monkeypatch.setattr("src.repo_miner.Github.get_repo", lambda self, repo_name: dummy_repo)

    df = fetch_issues("any/repo")
    assert df["open_duration_days"].iloc[0] == 2
