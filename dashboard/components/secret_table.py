"""Table component for listing secrets on the dashboard page.

The component shows a searchable table and adds a ``View`` button for each row.
When a button is pressed the secret identifier is stored in ``st.session_state``
under the key ``selected_secret_id`` so the parent page can navigate to the
Details view.
"""

from __future__ import annotations

import streamlit as st
from typing import List

from dashboard.models.secret import Secret
from dashboard.utils.formatter import format_datetime

__all__: list[str] = ["render_secret_table"]


def render_secret_table(secrets: List[Secret]) -> None:
    """Render a searchable table of secrets.

    Args:
        secrets: List of ``Secret`` objects to display.
    """
    if not secrets:
        st.info("No secrets stored yet.")
        return

    # Simple text filter on name
    search = st.text_input("Search by name", "")
    filtered = [s for s in secrets if search.lower() in s.name.lower()]

    for secret in filtered:
        cols = st.columns([2, 2, 2, 1])
        with cols[0]:
            st.write(secret.name)
        with cols[1]:
            st.write(secret.algorithm)
        with cols[2]:
            st.write(format_datetime(secret.created_at))
        with cols[3]:
            if st.button("View", key=secret.secret_id):
                st.session_state["selected_secret_id"] = secret.secret_id
                st.session_state["selected_page"] = "secret_details"
