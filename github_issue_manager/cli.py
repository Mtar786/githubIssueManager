"""Command‑line interface for the GitHub Issue Manager.

This script can be executed as ``python -m github_issue_manager.cli``.  It
fetches open issues from a specified repository, classifies them by
priority, labels them accordingly, assigns them to a team member, and
adds a suggestion comment.  Use the ``--dry-run`` flag to preview actions
without modifying any issues.
"""

from __future__ import annotations

import argparse
import os
import sys
from itertools import cycle
from typing import List

from .github_client import GitHubClient
from .classifier import classify_issue, suggest_fix


def parse_args(argv: List[str]) -> argparse.Namespace:
    """Parse command‑line arguments for the issue manager."""
    parser = argparse.ArgumentParser(description="Classify and triage GitHub issues.")
    parser.add_argument(
        "repo",
        type=str,
        help="Repository in the format owner/repo",
    )
    parser.add_argument(
        "--team",
        type=str,
        required=True,
        help="Comma‑separated list of GitHub usernames to assign issues to",
    )
    parser.add_argument(
        "--high-label",
        dest="high_label",
        type=str,
        default="priority: high",
        help="Label to apply to high‑priority issues (default: 'priority: high')",
    )
    parser.add_argument(
        "--medium-label",
        dest="medium_label",
        type=str,
        default="priority: medium",
        help="Label to apply to medium‑priority issues (default: 'priority: medium')",
    )
    parser.add_argument(
        "--low-label",
        dest="low_label",
        type=str,
        default="priority: low",
        help="Label to apply to low‑priority issues (default: 'priority: low')",
    )
    parser.add_argument(
        "--token",
        dest="token",
        type=str,
        default=os.getenv("GITHUB_TOKEN"),
        help="GitHub personal access token. Defaults to GITHUB_TOKEN env var.",
    )
    parser.add_argument(
        "--openai-api-key",
        dest="openai_api_key",
        type=str,
        default=os.getenv("OPENAI_API_KEY"),
        help="OpenAI API key for generating fix suggestions (optional)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without modifying any issues",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    args = parse_args(argv)
    if not args.token:
        print("Error: GitHub token is required via --token or GITHUB_TOKEN", file=sys.stderr)
        return 1
    team_members = [m.strip() for m in args.team.split(",") if m.strip()]
    if not team_members:
        print("Error: At least one team member must be specified via --team", file=sys.stderr)
        return 1
    try:
        client = GitHubClient(args.token)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    try:
        issues = client.get_issues(args.repo)
    except Exception as exc:
        print(f"Failed to fetch issues: {exc}", file=sys.stderr)
        return 1
    # Filter out pull requests (they contain the 'pull_request' key)
    issues = [issue for issue in issues if 'pull_request' not in issue]
    assignee_cycle = cycle(team_members)
    if not issues:
        print("No open issues found.")
        return 0
    for issue in issues:
        number = issue.get('number')
        title = issue.get('title')
        priority = classify_issue(issue)
        if priority == 'high':
            label = args.high_label
        elif priority == 'medium':
            label = args.medium_label
        else:
            label = args.low_label
        assignee = next(assignee_cycle)
        suggestion = suggest_fix(issue, priority, args.openai_api_key)
        print(f"Issue #{number}: '{title}' -> {priority} priority, assign to {assignee}, label '{label}'")
        if args.dry_run:
            continue
        # Perform API calls
        try:
            client.add_labels(args.repo, number, [label])
            client.add_assignees(args.repo, number, [assignee])
            client.comment_issue(args.repo, number, suggestion)
        except Exception as exc:
            print(f"Error updating issue #{number}: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())