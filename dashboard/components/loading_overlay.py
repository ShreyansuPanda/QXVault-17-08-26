"""Loading overlay – thin wrapper around ``st.spinner``.

Usage::

    with loading_overlay("Fetching secrets…"):
        secrets = api_client.list_secrets()
"""

from __future__ import annotations

import contextlib
import streamlit as st

__all__: list[str] = ["loading_overlay"]


@contextlib.contextmanager
def loading_overlay(message: str = "Loading…"):
    """Display a spinner while executing the wrapped block.
    """
    with st.spinner(message):
        yield
