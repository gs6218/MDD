import pandas as pd
from src.repo_miner import fetch_commits
import vcr

# Use cassette to record API responses
@vcr.use_cassette("tests/cassettes/fetch_commits.yaml")
def test_fetch_commits_limit():
    """Test fetching a limited number of commits."""
    df = fetch_commits("octocat/Hello-World", max_commits=5)
    expected = min(5, len(df))  # Use the smaller of 5 or available commits
    assert isinstance(df, pd.DataFrame)
    assert len(df) == expected
    assert set(["sha", "author", "email", "date", "message"]).issubset(df.columns)

@vcr.use_cassette("tests/cassettes/fetch_commits_structure.yaml")
def test_fetch_commits_columns():
    """Test that required columns exist in DataFrame."""
    df = fetch_commits("octocat/Hello-World", max_commits=3)
    assert "sha" in df.columns
    assert "message" in df.columns
    assert all(isinstance(x, str) for x in df["sha"])
