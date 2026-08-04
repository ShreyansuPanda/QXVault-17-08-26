"""Global theme injector for the QxVault Streamlit UI.
Provides a single function ``apply_theme`` that reads the CSS defined in
``dashboard/styles/theme.css`` and injects it via ``st.markdown``.
The function should be called once, early in the app (e.g., in ``app.py``).
"""

import streamlit as st
from pathlib import Path

def apply_theme() -> None:
    """Inject the design‑system CSS into the Streamlit page.
    The CSS uses data‑testid selectors to style native Streamlit widgets,
    preserving the Streamlit execution model.
    """
    css_path = Path(__file__).with_name("styles").joinpath("theme.css")
    if not css_path.is_file():
        raise FileNotFoundError(f"Theme CSS not found at {css_path}")
    css = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
