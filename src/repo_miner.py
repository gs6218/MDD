import os
import pandas as pd
from github import Github
from datetime import datetime
import argparse


def fetch_commits(repo_name: str, max_commits: int = None) -> pd.DataFrame:
    """Fetch commits from the specified GitHub repository."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_TOKEN not set in environment.")

    gh = Github(token)
    repo = gh.get_repo(repo_name)
    commits = repo.get_commits()

    records = []
    for idx, commit in enumerate(commits):
        if max_commits and idx >= max_commits:
            break
        c = commit.commit
        records.append({
            "sha": commit.sha,
            "author": c.author.name,
            "email": c.author.email,
            "date": c.author.date.isoformat(),
            "message": c.message.splitlines()[0]
        })

    df = pd.DataFrame(records)
    return df


def fetch_issues(repo_name: str, state: str = "all", max_issues: int = None) -> pd.DataFrame:
    """
    Fetch issues (skip PRs) from the specified GitHub repository.
    Returns a DataFrame with columns:
    id, number, title, user, state, created_at, closed_at, comments, open_duration_days
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_TOKEN not set in environment.")

    gh = Github(token)
    repo = gh.get_repo(repo_name)

    issues = repo.get_issues(state=state)
    records = []

    for idx, issue in enumerate(issues):
        if max_issues and idx >= max_issues:
            break
        if issue.pull_request:
            continue

        created_at = issue.created_at.isoformat()
        closed_at = issue.closed_at.isoformat() if issue.closed_at else None
        open_duration_days = (issue.closed_at - issue.created_at).days if issue.closed_at else None

        records.append({
            "id": issue.id,
            "number": issue.number,
            "title": issue.title,
            "user": issue.user.login,
            "state": issue.state,
            "created_at": created_at,
            "closed_at": closed_at,
            "comments": issue.comments,
            "open_duration_days": open_duration_days
        })

    df = pd.DataFrame(records)
    return df


def main():
    parser = argparse.ArgumentParser(
        prog="repo_miner",
        description="Fetch GitHub commits/issues and summarize them"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Fetch commits
    c1 = subparsers.add_parser("fetch-commits", help="Fetch commits and save to CSV")
    c1.add_argument("--repo", required=True, help="Repository in owner/repo format")
    c1.add_argument("--max", type=int, dest="max_commits", help="Max number of commits to fetch")
    c1.add_argument("--out", required=True, help="Path to output commits CSV")

    # Fetch issues
    c2 = subparsers.add_parser("fetch-issues", help="Fetch issues and save to CSV")
    c2.add_argument("--repo", required=True, help="Repository in owner/repo format")
    c2.add_argument("--state", choices=["all", "open", "closed"], default="all", help="Filter issues by state")
    c2.add_argument("--max", type=int, dest="max_issues", help="Max number of issues to fetch")
    c2.add_argument("--out", required=True, help="Path to output issues CSV")

    args = parser.parse_args()

    if args.command == "fetch-commits":
        df = fetch_commits(args.repo, args.max_commits)
        df.to_csv(args.out, index=False)
        print(f"Saved {len(df)} commits to {args.out}")

    elif args.command == "fetch-issues":
        df = fetch_issues(args.repo, args.state, args.max_issues)
        df.to_csv(args.out, index=False)
        print(f"Saved {len(df)} issues to {args.out}")


if __name__ == "__main__":
    main()
