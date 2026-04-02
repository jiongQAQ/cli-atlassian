"""Direct Atlassian CLI built on top of the existing Jira and Confluence clients."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import click

from mcp_atlassian.cli.context import build_confluence_fetcher, build_jira_fetcher
from mcp_atlassian.cli.output import emit_result


def _read_text_input(
    inline_value: str | None, file_path: Path | None, *, field_name: str
) -> str | None:
    if inline_value and file_path:
        message = f"Use either --{field_name} or --{field_name}-file, not both."
        raise click.UsageError(message)
    if file_path:
        return file_path.read_text(encoding="utf-8")
    return inline_value


def _parse_body_format(body_format: str) -> tuple[bool, str | None]:
    if body_format == "markdown":
        return True, None
    return False, body_format


@click.group()
def main() -> None:
    """Direct CLI for Jira and Confluence operations."""


@main.group()
def jira() -> None:
    """Jira commands."""


@main.group()
def confluence() -> None:
    """Confluence commands."""


@jira.group("project")
def jira_project() -> None:
    """Jira project commands."""


@jira_project.command("list")
@click.option("--include-archived", is_flag=True, help="Include archived projects.")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_project_list(include_archived: bool, json_output: bool) -> None:
    """List visible Jira projects."""
    try:
        result = build_jira_fetcher().get_all_projects(
            include_archived=include_archived
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira.group("issue")
def jira_issue() -> None:
    """Jira issue commands."""


@jira_issue.command("get")
@click.argument("issue_key")
@click.option("--expand", help="Extra Jira expand values.")
@click.option("--fields", help="Comma-separated field list or *all.")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_get(
    issue_key: str, expand: str | None, fields: str | None, json_output: bool
) -> None:
    """Get one Jira issue."""
    try:
        result = build_jira_fetcher().get_issue(
            issue_key=issue_key,
            expand=expand,
            fields=fields,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira_issue.command("search")
@click.option("--jql", required=True, help="JQL query.")
@click.option("--limit", default=50, show_default=True, type=int)
@click.option("--start", default=0, show_default=True, type=int)
@click.option("--fields", help="Comma-separated field list or *all.")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_search(
    jql: str,
    limit: int,
    start: int,
    fields: str | None,
    json_output: bool,
) -> None:
    """Search Jira issues by JQL."""
    try:
        result = build_jira_fetcher().search_issues(
            jql=jql,
            fields=fields,
            start=start,
            limit=limit,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira_issue.command("create")
@click.option("--project-key", required=True, help="Project key.")
@click.option("--summary", required=True, help="Issue summary.")
@click.option("--issue-type", required=True, help="Issue type, for example Task.")
@click.option("--description", help="Issue description in Markdown.")
@click.option(
    "--description-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Read issue description from a file.",
)
@click.option("--assignee", help="Assignee identifier.")
@click.option(
    "--component",
    "components",
    multiple=True,
    help="Component name. Repeat the option for multiple values.",
)
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_create(
    project_key: str,
    summary: str,
    issue_type: str,
    description: str | None,
    description_file: Path | None,
    assignee: str | None,
    components: tuple[str, ...],
    json_output: bool,
) -> None:
    """Create a Jira issue."""
    try:
        resolved_description = _read_text_input(
            description, description_file, field_name="description"
        )
        result = build_jira_fetcher().create_issue(
            project_key=project_key,
            summary=summary,
            issue_type=issue_type,
            description=resolved_description or "",
            assignee=assignee,
            components=list(components) or None,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira_issue.command("update")
@click.argument("issue_key")
@click.option("--summary", help="New summary.")
@click.option("--description", help="New issue description in Markdown.")
@click.option(
    "--description-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Read issue description from a file.",
)
@click.option("--assignee", help="New assignee identifier.")
@click.option("--status", help="New status name.")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_update(
    issue_key: str,
    summary: str | None,
    description: str | None,
    description_file: Path | None,
    assignee: str | None,
    status: str | None,
    json_output: bool,
) -> None:
    """Update a Jira issue."""
    try:
        fields: dict[str, Any] = {}
        if summary is not None:
            fields["summary"] = summary
        resolved_description = _read_text_input(
            description, description_file, field_name="description"
        )
        if resolved_description is not None:
            fields["description"] = resolved_description
        if not fields and assignee is None and status is None:
            raise click.UsageError("Provide at least one field to update.")

        kwargs: dict[str, Any] = {}
        if assignee is not None:
            kwargs["assignee"] = assignee
        if status is not None:
            kwargs["status"] = status

        result = build_jira_fetcher().update_issue(
            issue_key=issue_key,
            fields=fields or None,
            **kwargs,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira_issue.command("transition")
@click.argument("issue_key")
@click.argument("transition_id")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_transition(
    issue_key: str, transition_id: str, json_output: bool
) -> None:
    """Transition a Jira issue."""
    try:
        result = build_jira_fetcher().transition_issue(issue_key, transition_id)
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@jira_issue.group("comment")
def jira_issue_comment() -> None:
    """Jira comment commands."""


@jira_issue_comment.command("add")
@click.argument("issue_key")
@click.option("--body", help="Comment body in Markdown.")
@click.option(
    "--body-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Read comment body from a file.",
)
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def jira_issue_comment_add(
    issue_key: str, body: str | None, body_file: Path | None, json_output: bool
) -> None:
    """Add a comment to a Jira issue."""
    try:
        resolved_body = _read_text_input(body, body_file, field_name="body")
        if not resolved_body:
            raise click.UsageError("Provide --body or --body-file.")
        result = build_jira_fetcher().add_comment(issue_key, resolved_body)
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@confluence.group("page")
def confluence_page() -> None:
    """Confluence page commands."""


@confluence_page.command("get")
@click.argument("page_id")
@click.option(
    "--raw-html",
    is_flag=True,
    help="Return raw HTML instead of Markdown-converted content.",
)
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def confluence_page_get(page_id: str, raw_html: bool, json_output: bool) -> None:
    """Get a Confluence page."""
    try:
        result = build_confluence_fetcher().get_page_content(
            page_id, convert_to_markdown=not raw_html
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@confluence_page.command("search")
@click.option("--query", required=True, help="CQL query.")
@click.option("--limit", default=10, show_default=True, type=int)
@click.option("--spaces-filter", help="Comma-separated list of space keys.")
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def confluence_page_search(
    query: str,
    limit: int,
    spaces_filter: str | None,
    json_output: bool,
) -> None:
    """Search Confluence pages with CQL."""
    try:
        result = build_confluence_fetcher().search(
            query,
            limit=limit,
            spaces_filter=spaces_filter,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@confluence_page.command("create")
@click.option("--space-key", required=True, help="Space key.")
@click.option("--title", required=True, help="Page title.")
@click.option("--body", help="Page body.")
@click.option(
    "--body-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Read page body from a file.",
)
@click.option("--parent-id", help="Parent page ID.")
@click.option(
    "--body-format",
    type=click.Choice(["markdown", "wiki", "storage"]),
    default="markdown",
    show_default=True,
    help="Input body format.",
)
@click.option(
    "--enable-heading-anchors",
    is_flag=True,
    help="Enable heading anchors when converting Markdown.",
)
@click.option("--emoji", help="Page title emoji.")
@click.option(
    "--page-width",
    type=click.Choice(["full-width", "max", "default"]),
    help="Page layout width.",
)
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def confluence_page_create(
    space_key: str,
    title: str,
    body: str | None,
    body_file: Path | None,
    parent_id: str | None,
    body_format: str,
    enable_heading_anchors: bool,
    emoji: str | None,
    page_width: str | None,
    json_output: bool,
) -> None:
    """Create a Confluence page."""
    try:
        resolved_body = _read_text_input(body, body_file, field_name="body")
        if resolved_body is None:
            raise click.UsageError("Provide --body or --body-file.")
        is_markdown, content_representation = _parse_body_format(body_format)
        result = build_confluence_fetcher().create_page(
            space_key=space_key,
            title=title,
            body=resolved_body,
            parent_id=parent_id,
            is_markdown=is_markdown,
            enable_heading_anchors=enable_heading_anchors,
            content_representation=content_representation,
            emoji=emoji,
            page_width=page_width,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc


@confluence_page.command("update")
@click.argument("page_id")
@click.option("--title", required=True, help="Page title.")
@click.option("--body", help="Page body.")
@click.option(
    "--body-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Read page body from a file.",
)
@click.option("--parent-id", help="Parent page ID.")
@click.option(
    "--body-format",
    type=click.Choice(["markdown", "wiki", "storage"]),
    default="markdown",
    show_default=True,
    help="Input body format.",
)
@click.option("--minor-edit", is_flag=True, help="Mark the update as a minor edit.")
@click.option("--version-comment", help="Version comment.")
@click.option(
    "--enable-heading-anchors",
    is_flag=True,
    help="Enable heading anchors when converting Markdown.",
)
@click.option("--emoji", help="Page title emoji.")
@click.option(
    "--page-width",
    type=click.Choice(["full-width", "max", "default"]),
    help="Page layout width.",
)
@click.option("--json", "json_output", is_flag=True, help="Emit machine JSON.")
def confluence_page_update(
    page_id: str,
    title: str,
    body: str | None,
    body_file: Path | None,
    parent_id: str | None,
    body_format: str,
    minor_edit: bool,
    version_comment: str | None,
    enable_heading_anchors: bool,
    emoji: str | None,
    page_width: str | None,
    json_output: bool,
) -> None:
    """Update a Confluence page."""
    try:
        resolved_body = _read_text_input(body, body_file, field_name="body")
        if resolved_body is None:
            raise click.UsageError("Provide --body or --body-file.")
        is_markdown, content_representation = _parse_body_format(body_format)
        result = build_confluence_fetcher().update_page(
            page_id=page_id,
            title=title,
            body=resolved_body,
            is_minor_edit=minor_edit,
            version_comment=version_comment or "",
            is_markdown=is_markdown,
            parent_id=parent_id,
            enable_heading_anchors=enable_heading_anchors,
            content_representation=content_representation,
            emoji=emoji,
            page_width=page_width,
        )
        emit_result(result, json_output=json_output)
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc
