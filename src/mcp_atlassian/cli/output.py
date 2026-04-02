"""Output helpers for the direct Atlassian CLI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import click
from pydantic import BaseModel


def to_data(value: Any) -> Any:
    """Convert models and nested values into JSON-serializable data."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", exclude_none=True)
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {key: to_data(item) for key, item in value.items()}
    if isinstance(value, list | tuple | set):
        return [to_data(item) for item in value]
    return value


def emit_result(value: Any, *, json_output: bool) -> None:
    """Write command output to stdout."""
    data = to_data(value)
    if isinstance(data, str) and not json_output:
        click.echo(data)
        return

    click.echo(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=None if json_output else 2,
            sort_keys=not json_output,
        )
    )

