# GitHub Issue Manager


The **GitHub Issue Manager** is a command‑line agent that helps maintainers triage and manage incoming issues.  Given a repository, it fetches open issues, classifies each one by priority, assigns the issue to a designated team member, labels the issue accordingly, and leaves a short comment suggesting next steps.  The agent relies on the GitHub REST API and a simple set of heuristics to determine priority; it can also use an OpenAI model to suggest more personalised fixes if an API key is provided.

## Features

* **Triage open issues automatically.**  The manager queries the GitHub REST API for open issues in a repository.  It then classifies each issue into high, medium, or low priority based on keywords and guidelines derived from open‑source projects【309411962593768†L205-L225】【309411962593768†L226-L237】【309411962593768†L240-L249】.
* **Assign issues to team members.**  After classification, the tool calls the [`POST /repos/{owner}/{repo}/issues/{issue_number}/assignees`](https://docs.github.com/en/rest/issues/assignees) endpoint to assign the issue to one or more users.  This endpoint adds up to 10 assignees and returns a 201 status code on success【62509102776059†L490-L562】.  Only users with push access to the repository may be assigned.
* **Label issues by priority.**  The tool uses the [`POST /repos/{owner}/{repo}/issues/{issue_number}/labels`](https://docs.github.com/en/rest/issues/labels) endpoint to add one or more labels to an issue.  Labels are supplied as an array of strings in the request body; passing an empty array removes all labels【777069191953624†L419-L468】.
* **Suggest next steps.**  For each issue, the manager generates a short comment recommending an approach to investigate or fix the problem.  If an OpenAI API key is configured, it will ask the model for a suggested fix; otherwise, it falls back to a simple template based on the issue’s content.

## Priority classification guidelines

The agent uses heuristics based on the following guidelines when assigning priority labels:

* **High priority** issues should not be delayed for future releases.  They typically affect a large number of users, prevent a feature from working, have no workaround, violate a required standard, expose a security vulnerability, or severely degrade performance【309411962593768†L205-L225】.
* **Medium priority** issues generally do not fit squarely into high or low categories.  They might affect a moderate number of users, represent inconsistent behaviour, or have a workaround that is inconvenient【309411962593768†L226-L237】.
* **Low priority** issues can be deferred to a future release.  They often affect only a small number of users or a specific use case, have an easy workaround, require significant underlying changes, or do not disrupt core functionality【309411962593768†L240-L249】.

These guidelines are intentionally subjective.  You can customise the keywords or logic in `classifier.py` to better suit your project.

## Installation

1. **Clone or download this repository.**
2. **Install dependencies** using pip:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   The primary dependencies are `requests` for HTTP calls.  If you plan to use OpenAI to generate fix suggestions, `openai` is also required.

3. **Configure authentication.**  You need a GitHub personal access token (PAT) with `repo` or `issues` scope.  Export it as `GITHUB_TOKEN` or pass it via the `--token` argument.  You may also set an `OPENAI_API_KEY` for improved fix suggestions.

## Usage

Run the CLI from within the project directory.  The required argument is the repository in the format `owner/repo`.  A list of team members should also be provided; the tool will assign issues round‑robin among them.

```bash
python -m github_issue_manager.cli myorg/myrepo \
    --team alice,bob,carol \
    --high-label priority:high --medium-label priority:medium --low-label priority:low \
    --dry-run
```

### Arguments

| Argument                | Description                                                                               |
|------------------------|-------------------------------------------------------------------------------------------|
| `repo`                 | The GitHub repository in `owner/repo` format.                                             |
| `--team`               | Comma‑separated list of GitHub usernames to assign issues to.                            |
| `--high-label`         | Label to apply for high‑priority issues (default: `priority: high`).                      |
| `--medium-label`       | Label to apply for medium‑priority issues (default: `priority: medium`).                  |
| `--low-label`          | Label to apply for low‑priority issues (default: `priority: low`).                        |
| `--token`              | GitHub personal access token (defaults to `GITHUB_TOKEN` environment variable).           |
| `--openai-api-key`     | OpenAI API key for generating fix suggestions (optional).                                  |
| `--dry-run`            | If provided, do not modify any issues—just print the planned changes.                     |

### Behaviour

1. The tool fetches all open issues from the specified repository using the GitHub API.
2. Each issue’s title and body are analysed and classified into high, medium or low priority using keyword‑based heuristics and the guidelines above.
3. A label corresponding to the priority is added to the issue using the **Add labels to an issue** endpoint【777069191953624†L419-L468】.
4. The issue is assigned to the next team member on the list using the **Add assignees to an issue** endpoint, which takes an array of usernames in the request body【62509102776059†L490-L562】.
5. The manager posts a comment suggesting how to approach the issue.  If an OpenAI API key is supplied, it will ask the model for suggestions; otherwise, it uses a simple template.

## Project structure

```
github_issue_manager/
├── github_issue_manager/
│   ├── __init__.py
│   ├── cli.py         # Command‑line interface
│   ├── github_client.py   # Wrapper around the GitHub REST API
│   ├── classifier.py   # Issue priority classifier and fix suggestion logic
│   └── utils.py        # Helper functions
├── requirements.txt
└── README.md
```

## Extending

* **Improve classification.**  Replace or augment the simple keyword matcher with a machine‑learning model or integrate additional signals (e.g., labels already present, recent activity).
* **Custom suggestions.**  The `classifier.py` module contains a `suggest_fix` function that can be customised or replaced to generate more targeted recommendations.
* **Support other actions.**  You could add functionality to close issues automatically, apply milestones, or integrate with project boards.

## License

This project is provided under the MIT License.
