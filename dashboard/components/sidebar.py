"""Sidebar navigation component.

Provides a simple selection between the four primary pages.
"""

import streamlit as st

# Mapping of sidebar label → internal page identifier used in ``app.py``
_PAGES = {
    "Security Overview": "dashboard",
    "Protect New Asset": "create_secret",
    "Security Report": "secret_details",
    "Update Protection": "update_secret",
    "Architecture": "architecture",
    "Benchmark": "benchmark",
}

__all__: list[str] = ["render_sidebar"]


def render_sidebar() -> str:
    """Render the sidebar and return the selected page identifier.
    
    The function now respects ``st.session_state`` as the source of truth. It
    initialises the ``selectbox`` with the current ``selected_page`` value and
    only updates the session state when the user actively changes the selection.
    """
    st.sidebar.header("Navigation")
    # Determine the currently selected page (default to "dashboard")
    current_page = st.session_state.get("selected_page", "dashboard")
    # Find the label that corresponds to the current page identifier
    default_label = next((label for label, key in _PAGES.items() if key == current_page), "Dashboard")
    # Render the selectbox with the current value pre‑selected
    choice = st.sidebar.selectbox(
        "Go to",
        list(_PAGES.keys()),
        index=list(_PAGES.keys()).index(default_label),
    )
    page_key = _PAGES[choice]
    # Update session state only if the user actually chose a different page
    if st.session_state.get("selected_page") != page_key:
        st.session_state["selected_page"] = page_key
    return page_key
