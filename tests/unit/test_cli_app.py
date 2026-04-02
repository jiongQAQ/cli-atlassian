"""Tests for the direct Atlassian CLI entrypoints."""

import json
import os
from unittest.mock import Mock

from click.testing import CliRunner

from mcp_atlassian.cli.app import main
from mcp_atlassian.cli.context import apply_env_aliases


def test_apply_env_aliases_promotes_legacy_token_names(monkeypatch) -> None:
    monkeypatch.delenv("JIRA_API_TOKEN", raising=False)
    monkeypatch.delenv("CONFLUENCE_API_TOKEN", raising=False)
    monkeypatch.setenv("JIRA_TOKEN", "jira-token")
    monkeypatch.setenv("CONFLUENCE_TOKEN", "confluence-token")

    apply_env_aliases()

    assert os.getenv("JIRA_API_TOKEN") == "jira-token"
    assert os.getenv("CONFLUENCE_API_TOKEN") == "confluence-token"


def test_jira_project_list_json(monkeypatch) -> None:
    runner = CliRunner()
    fetcher = Mock()
    fetcher.get_all_projects.return_value = [
        {"key": "DEMO", "name": "Demo Project"},
        {"key": "OPS", "name": "Operations"},
    ]

    monkeypatch.setattr("mcp_atlassian.cli.app.build_jira_fetcher", lambda: fetcher)

    result = runner.invoke(main, ["jira", "project", "list", "--json"])

    assert result.exit_code == 0
    assert json.loads(result.output) == [
        {"key": "DEMO", "name": "Demo Project"},
        {"key": "OPS", "name": "Operations"},
    ]


def test_jira_issue_create_json(monkeypatch) -> None:
    runner = CliRunner()
    fetcher = Mock()
    fetcher.create_issue.return_value = {
        "key": "DEMO-123",
        "summary": "Ship CLI",
        "status": {"name": "To Do"},
    }

    monkeypatch.setattr("mcp_atlassian.cli.app.build_jira_fetcher", lambda: fetcher)

    result = runner.invoke(
        main,
        [
            "jira",
            "issue",
            "create",
            "--project-key",
            "DEMO",
            "--summary",
            "Ship CLI",
            "--issue-type",
            "Task",
            "--description",
            "Create the first direct CLI workflow.",
            "--json",
        ],
    )

    assert result.exit_code == 0
    assert json.loads(result.output)["key"] == "DEMO-123"
    fetcher.create_issue.assert_called_once_with(
        project_key="DEMO",
        summary="Ship CLI",
        issue_type="Task",
        description="Create the first direct CLI workflow.",
        assignee=None,
        components=None,
    )


def test_confluence_page_create_uses_body_file(monkeypatch, tmp_path) -> None:
    runner = CliRunner()
    fetcher = Mock()
    fetcher.create_page.return_value = {
        "id": "12345",
        "title": "CLI Runbook",
        "space": {"key": "ENG"},
    }
    body_file = tmp_path / "body.md"
    body_file.write_text("# Runbook\n\nUse the new CLI.", encoding="utf-8")

    monkeypatch.setattr(
        "mcp_atlassian.cli.app.build_confluence_fetcher", lambda: fetcher
    )

    result = runner.invoke(
        main,
        [
            "confluence",
            "page",
            "create",
            "--space-key",
            "ENG",
            "--title",
            "CLI Runbook",
            "--body-file",
            str(body_file),
            "--json",
        ],
    )

    assert result.exit_code == 0
    assert json.loads(result.output)["id"] == "12345"
    fetcher.create_page.assert_called_once_with(
        space_key="ENG",
        title="CLI Runbook",
        body="# Runbook\n\nUse the new CLI.",
        parent_id=None,
        is_markdown=True,
        enable_heading_anchors=False,
        content_representation=None,
        emoji=None,
        page_width=None,
    )


def test_confluence_page_get_json(monkeypatch) -> None:
    runner = CliRunner()
    fetcher = Mock()
    fetcher.get_page_content.return_value = {
        "id": "12345",
        "title": "CLI Runbook",
        "content": "# Runbook",
    }

    monkeypatch.setattr(
        "mcp_atlassian.cli.app.build_confluence_fetcher", lambda: fetcher
    )

    result = runner.invoke(main, ["confluence", "page", "get", "12345", "--json"])

    assert result.exit_code == 0
    assert json.loads(result.output)["title"] == "CLI Runbook"
    fetcher.get_page_content.assert_called_once_with(
        "12345", convert_to_markdown=True
    )
