"""Utility functions for formatting data for the UI.

All functions are pure and return strings that can be fed directly to
Streamlit components.
"""

from __future__ import annotations

from datetime import datetime
from typing import List

__all__: list[str] = ["format_datetime", "tags_to_str", "str_to_tags"]


def format_datetime(dt: datetime) -> str:
    """Format a ``datetime`` instance as a short readable string.

    Example: ``2023-07-09 14:23:05``
    """

    return dt.strftime("%Y-%m-%d %H:%M:%S")


def tags_to_str(tags: List[str]) -> str:
    """Join a list of tags into a comma‑separated string for display or input.
    """

    return ", ".join(tags)


def str_to_tags(tag_string: str) -> List[str]:
    """Parse a comma‑separated tag string into a list, trimming whitespace.
    Empty entries are discarded.
    """

    return [t.strip() for t in tag_string.split(",") if t.strip()]
