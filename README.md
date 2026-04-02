# CLI Atlassian

Direct Jira and Confluence CLI built on top of the upstream `mcp-atlassian` client layer.

The project is focused on one thing: running Atlassian operations from a terminal without starting an MCP server first.

## What It Does

- Talks to Jira and Confluence directly
- Supports Cloud and Server/Data Center deployments
- Reuses the upstream authentication and SSL handling
- Keeps the original server entrypoint available as an optional extra

## No Server Required

Typical usage goes through `atlassian-cli`:

```bash
uv run atlassian-cli jira project list --json
uv run atlassian-cli jira issue get DEMO-123 --json
uv run atlassian-cli confluence page get 12345 --json
```

You only need the legacy server mode if you explicitly want MCP transport:

```bash
uv run mcp-atlassian-server --transport stdio
```

## Installation

### From Source

```bash
uv sync
```

Then run:

```bash
uv run atlassian-cli --help
```

## Authentication

### Jira Cloud

```bash
export JIRA_URL="https://your-domain.atlassian.net"
export JIRA_USERNAME="your.email@example.com"
export JIRA_API_TOKEN="your_api_token"
```

### Jira Server / Data Center

```bash
export JIRA_URL="https://jira.example.com"
export JIRA_PERSONAL_TOKEN="your_personal_access_token"
export JIRA_SSL_VERIFY="false"
```

### Confluence Cloud

```bash
export CONFLUENCE_URL="https://your-domain.atlassian.net/wiki"
export CONFLUENCE_USERNAME="your.email@example.com"
export CONFLUENCE_API_TOKEN="your_api_token"
```

### Confluence Server / Data Center

```bash
export CONFLUENCE_URL="https://wiki.example.com"
export CONFLUENCE_PERSONAL_TOKEN="your_personal_access_token"
export CONFLUENCE_SSL_VERIFY="false"
```

### Legacy Env Compatibility

If you already have MCP-style shell config, the direct CLI also accepts:

- `JIRA_TOKEN` as an alias for `JIRA_API_TOKEN`
- `CONFLUENCE_TOKEN` as an alias for `CONFLUENCE_API_TOKEN`

## Commands

### Jira

```bash
uv run atlassian-cli jira project list --json
uv run atlassian-cli jira issue search --jql "project = DEMO ORDER BY updated DESC" --json
uv run atlassian-cli jira issue create \
  --project-key DEMO \
  --summary "Ship direct CLI" \
  --issue-type Task \
  --description "Add a terminal-first Atlassian workflow." \
  --json
uv run atlassian-cli jira issue update DEMO-123 --summary "Updated summary" --json
uv run atlassian-cli jira issue transition DEMO-123 Done --json
uv run atlassian-cli jira issue comment add DEMO-123 --body "Looks good." --json
```

### Confluence

```bash
uv run atlassian-cli confluence page get 12345 --json
uv run atlassian-cli confluence page search --query 'text ~ "runbook"' --json
uv run atlassian-cli confluence page create \
  --space-key ENG \
  --title "CLI Runbook" \
  --body-file ./body.md \
  --json
uv run atlassian-cli confluence page update 12345 \
  --title "CLI Runbook" \
  --body-file ./body.md \
  --json
```

## Development

Run the focused test set for the direct CLI:

```bash
uv run pytest tests/unit/test_cli_app.py -q
```

Run the server regression tests alongside the CLI tests:

```bash
uv run pytest tests/unit/test_main_transport_selection.py tests/unit/test_cli_app.py -q
```

Lint the new CLI layer:

```bash
uv run ruff check src/mcp_atlassian/cli tests/unit/test_cli_app.py
```

## Security

- Never commit `.env` files or real tokens
- Use placeholder domains like `jira.example.com` in docs and scripts
- Prefer a GitHub noreply email for public commits if you do not want company email addresses in history

## Upstream

This repository is derived from the open-source `mcp-atlassian` project and keeps its core Jira / Confluence client implementation while adding a direct terminal workflow.

## License

MIT. Not an official Atlassian product.
