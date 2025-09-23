import os
import argparse
import pandas as pd
from github import Github


def fetch_commits(repo_full_name: str, max_commits: int = None) -> pd.DataFrame:
    """
    Fetch commits from a GitHub repo.

    Args:
        repo_full_name (str): Repository in 'owner/repo' format.
        max_commits (int, optional): Limit on number of commits.

    Returns:
        pd.DataFrame: Columns = [sha, author, email, date, message]
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_TOKEN not set in environment.")

    gh = Github(token)
    repo = gh.get_repo(repo_full_name)

    data = []
    count = 0
    for commit in repo.get_commits():
        commit_data = commit.commit
        data.append({
            "sha": commit.sha,
            "author": commit_data.author.name if commit_data.author else None,
            "email": commit_data.author.email if commit_data.author else None,
            "date": commit_data.author.date.isoformat() if commit_data.author else None,
            "message": commit_data.message.split("\n")[0]
        })
        count += 1
        if max_commits and count >= max_commits:
            break

    return pd.DataFrame(data)


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    # CLI: fetch-commits
    fetch_parser = subparsers.add_parser("fetch-commits")
    fetch_parser.add_argument("--repo", required=True, help="Repo in owner/repo format")
    fetch_parser.add_argument("--max", type=int, help="Max commits to fetch")
    fetch_parser.add_argument("--out", required=True, help="Output CSV file")

    args = parser.parse_args()

    if args.command == "fetch-commits":
        df = fetch_commits(args.repo, args.max)
        df.to_csv(args.out, index=False)
        print(f"✅ Saved {len(df)} commits to {args.out}")


if __name__ == "__main__":
    main()
