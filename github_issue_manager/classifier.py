"""Issue classification and fix suggestion logic.

This module defines simple heuristics for determining whether an issue is
high, medium or low priority based on its text, following guidelines
summarised from the Micronaut project's wiki【309411962593768†L205-L225】【309411962593768†L226-L237】【309411962593768†L240-L249】.  It also provides a
function to generate a suggested fix comment, optionally using OpenAI.
"""

from __future__ import annotations

import re
from typing import Dict, Optional


def classify_issue(issue: Dict[str, any]) -> str:
    """Classify an issue as 'high', 'medium', or 'low' priority.

    The classification is based on simple keyword matching in the issue
    title and body.  You can customise the lists of keywords below
    according to your project's conventions.

    Parameters
    ----------
    issue : dict
        A GitHub issue record.  Only the ``title`` and ``body`` fields are
        examined.

    Returns
    -------
    str
        One of ``'high'``, ``'medium'`` or ``'low'``.
    """
    text = f"{issue.get('title', '')}\n{issue.get('body', '')}".lower()
    # Keywords indicating high priority, inspired by guidelines:
    high_keywords = [
        "crash",
        "security",
        "vulnerability",
        "urgent",
        "blocker",
        "fatal",
        "data loss",
        "performance",
        "cannot",
        "does not work",
        "prevents",
    ]
    for kw in high_keywords:
        if kw in text:
            return "high"
    # Keywords indicating low priority
    low_keywords = [
        "typo",
        "docs",
        "documentation",
        "enhancement",
        "feature request",
        "question",
        "nit",
        "cosmetic",
    ]
    for kw in low_keywords:
        if kw in text:
            return "low"
    return "medium"


def suggest_fix(issue: Dict[str, any], priority: str, openai_api_key: Optional[str] = None) -> str:
    """Generate a suggested fix comment for the given issue.

    If an OpenAI API key is provided, a call is made to generate a more
    detailed suggestion.  Otherwise, a simple heuristic is used.

    Parameters
    ----------
    issue : dict
        GitHub issue record containing at least ``title`` and ``body``.
    priority : str
        Priority classification ('high', 'medium' or 'low').
    openai_api_key : str, optional
        OpenAI API key for generating suggestions.

    Returns
    -------
    str
        A suggestion message to post as an issue comment.
    """
    title = issue.get("title", "").strip()
    body = issue.get("body", "").strip()
    if openai_api_key:
        try:
            import openai  # type: ignore
            openai.api_key = openai_api_key
            prompt = (
                "You are an experienced software developer helping to triage a GitHub issue. "
                f"The issue has been classified as {priority} priority. "
                "Here is the title and body of the issue:\n"
                f"Title: {title}\n"
                f"Body: {body}\n\n"
                "Provide a concise suggestion to the reporter or assignee on how to begin investigating or solving this problem. "
                "If it's a bug, mention checking logs or reproducing the error. "
                "If it's a feature request or enhancement, mention gathering requirements. "
                "Keep the suggestion to 2–3 sentences."
            )
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.5,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            # Fall through to heuristic suggestion
            pass
    # Heuristic suggestions
    if priority == "high":
        return (
            "This issue appears critical. Please attempt to reproduce the problem "
            "locally, gather any error logs or stack traces, and provide details. "
            "Investigating recent changes that might have introduced this problem may help."
        )
    elif priority == "medium":
        return (
            "Thanks for reporting this issue. It might not be urgent, but it should be addressed. "
            "Please provide any additional context or steps to reproduce. Consider checking whether similar issues already exist."
        )
    else:  # low
        return (
            "This issue appears to be lower priority. You may want to discuss whether it's worth pursuing now or later. "
            "Contributions are welcome if someone has time to investigate."
        )