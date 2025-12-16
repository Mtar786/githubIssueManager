"""A thin wrapper around the GitHub REST API for issue management.

This module defines a :class:`GitHubClient` class that authenticates via a
personal access token and provides methods for fetching issues, adding
assignees, adding labels, and creating comments.  The endpoints used here
correspond to the official GitHub REST API:

* To add assignees, it uses ``POST /repos/{owner}/{repo}/issues/{issue_number}/assignees``,
  which adds up to ten assignees to an issue【62509102776059†L490-L562】.
* To add labels, it uses ``POST /repos/{owner}/{repo}/issues/{issue_number}/labels``,
  which accepts an array of label names【777069191953624†L419-L468】.
* To comment on an issue, it uses ``POST /repos/{owner}/{repo}/issues/{issue_number}/comments``.

You can extend this class to expose further API methods as needed.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List

import requests

logger = logging.getLogger(__name__)


class GitHubClient:
    """Client for interacting with GitHub issues via the REST API."""

    def __init__(self, token: str) -> None:
        if not token:
            raise ValueError("GitHub personal access token must be provided")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            # Specify API version to avoid warnings
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def get_issues(self, repo: str, state: str = "open", per_page: int = 100) -> List[Dict[str, Any]]:
        """Return a list of issues for the given repository.

        Pull requests are also returned by this endpoint, but the classifier
        can easily skip them by checking the presence of the ``pull_request`` key.

        Parameters
        ----------
        repo : str
            Repository name in ``owner/repo`` format.
        state : str
            Filter by issue state (``open``, ``closed``, or ``all``).
        per_page : int
            Maximum number of issues to return per page (up to 100).

        Returns
        -------
        list of dict
            JSON objects representing issues as returned by GitHub.
        """
        url = f"{self.base_url}/repos/{repo}/issues"
        params = {"state": state, "per_page": per_page}
        logger.debug("Fetching issues from %s with params %s", url, params)
        resp = requests.get(url, headers=self.headers, params=params, timeout=30)
        resp.raise_for_status()
        issues = resp.json()
        return issues

    def add_assignees(self, repo: str, issue_number: int, assignees: List[str]) -> None:
        """Add assignees to the specified issue.

        This calls the "Add assignees to an issue" endpoint【62509102776059†L490-L562】.

        Parameters
        ----------
        repo : str
            Repository in ``owner/repo`` format.
        issue_number : int
            The number of the issue.
        assignees : list of str
            A list of usernames to assign.
        """
        url = f"{self.base_url}/repos/{repo}/issues/{issue_number}/assignees"
        data = {"assignees": assignees}
        logger.debug("Adding assignees %s to issue %s", assignees, issue_number)
        resp = requests.post(url, headers=self.headers, json=data, timeout=30)
        resp.raise_for_status()

    def add_labels(self, repo: str, issue_number: int, labels: List[str]) -> None:
        """Add labels to the specified issue.

        Uses the "Add labels to an issue" endpoint【777069191953624†L419-L468】.

        Parameters
        ----------
        repo : str
            Repository in ``owner/repo`` format.
        issue_number : int
            The number of the issue.
        labels : list of str
            Labels to add to the issue.
        """
        url = f"{self.base_url}/repos/{repo}/issues/{issue_number}/labels"
        data = {"labels": labels}
        logger.debug("Adding labels %s to issue %s", labels, issue_number)
        resp = requests.post(url, headers=self.headers, json=data, timeout=30)
        resp.raise_for_status()

    def comment_issue(self, repo: str, issue_number: int, body: str) -> None:
        """Create a comment on the specified issue.

        Parameters
        ----------
        repo : str
            Repository in ``owner/repo`` format.
        issue_number : int
            The number of the issue.
        body : str
            The body of the comment.
        """
        url = f"{self.base_url}/repos/{repo}/issues/{issue_number}/comments"
        data = {"body": body}
        logger.debug("Creating comment on issue %s", issue_number)
        resp = requests.post(url, headers=self.headers, json=data, timeout=30)
        resp.raise_for_status()