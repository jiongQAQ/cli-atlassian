"""Context helpers for the direct Atlassian CLI."""

from __future__ import annotations

import os

from mcp_atlassian.confluence import ConfluenceConfig, ConfluenceFetcher
from mcp_atlassian.jira import JiraConfig, JiraFetcher

_ENV_ALIASES = {
    "JIRA_TOKEN": "JIRA_API_TOKEN",
    "CONFLUENCE_TOKEN": "CONFLUENCE_API_TOKEN",
}


def apply_env_aliases() -> None:
    """Promote legacy MCP-style env vars to the config names used by the clients."""
    for legacy_name, canonical_name in _ENV_ALIASES.items():
        legacy_value = os.getenv(legacy_name)
        if legacy_value and not os.getenv(canonical_name):
            os.environ[canonical_name] = legacy_value


def build_jira_fetcher() -> JiraFetcher:
    """Build a Jira fetcher from the current environment."""
    apply_env_aliases()
    return JiraFetcher(config=JiraConfig.from_env())


def build_confluence_fetcher() -> ConfluenceFetcher:
    """Build a Confluence fetcher from the current environment."""
    apply_env_aliases()
    return ConfluenceFetcher(config=ConfluenceConfig.from_env())

