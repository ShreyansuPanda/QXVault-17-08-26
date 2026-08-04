"""Risk badge component – displays a coloured label based on risk level.
"""

import streamlit as st

__all__: list[str] = ["render_risk_badge"]

_RISK_COLORS = {
    "low": "green",
    "medium": "orange",
    "high": "red",
    "unknown": "gray",
}


def render_risk_badge(level: str) -> None:
    """Render a coloured badge for the given *level*.

    Args:
        level: One of ``low``, ``medium``, ``high`` or ``unknown``.
    """
    color = _RISK_COLORS.get(level.lower(), "gray")
    st.markdown(f"<span style='color:{color};font-weight:bold'>{level.title()}</span>", unsafe_allow_html=True)
