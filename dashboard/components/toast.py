"""Simple toast wrapper for success and error notifications.

Streamlit does not have built‑in toast pop‑ups; we emulate them with ``st.success``
and ``st.error`` which appear briefly at the top of the page.
"""

import streamlit as st

__all__: list[str] = ["show_success", "show_error"]


def show_success(message: str) -> None:
    """Display a success toast.
    """
    st.success(message)


def show_error(message: str) -> None:
    """Display an error toast.
    """
    st.error(message)
