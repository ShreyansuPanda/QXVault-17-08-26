"""Header component – renders the top banner for the dashboard.

Only a simple title is required for the MVP.
"""

import streamlit as st

__all__: list[str] = ["render_header"]


def render_header() -> None:
    """Display the application title centred at the top of the page.
    """
    st.title("Adaptive Cryptography Engine – Enterprise Security Intelligence Platform")
