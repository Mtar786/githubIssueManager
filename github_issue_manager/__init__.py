"""GitHub Issue Manager package.

This package provides utilities to classify issues by priority, assign them to
team members, label them, and suggest fixes using the GitHub REST API.  The
public API is exposed via the :mod:`github_issue_manager.cli` module.
"""

__all__ = ["cli", "github_client", "classifier"]