"""Policy badge component – displays pass/fail outcome.
"""

import streamlit as st

__all__: list[str] = ["render_policy_badge"]

_POLICY_COLORS = {
    "pass": "green",
    "fail": "red",
    "unknown": "gray",
}


def render_policy_badge(result: str) -> None:
    """Render a coloured badge indicating policy compliance.

    Args:
        result: ``pass``, ``fail`` or ``unknown``.
    """
    color = _POLICY_COLORS.get(result.lower(), "gray")
    st.markdown(f"<span style='color:{color};font-weight:bold'>{result.title()}</span>", unsafe_allow_html=True)
