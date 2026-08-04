from __future__ import annotations

import streamlit as st

from dashboard.services.api_client import APIClient, ApiError
from dashboard.components.secret_form import render_secret_form
from dashboard.components.toast import show_success, show_error
from dashboard.components.loading_overlay import loading_overlay
from dashboard.utils.validators import SUPPORTED_SECRET_TYPES

__all__: list[str] = ["render_update_secret_page"]


def render_update_secret_page() -> None:
    """Render the secret update workflow.
    """
    secret_id = st.session_state.get("selected_secret_id")
    if not secret_id:
        st.warning("No secret selected for update.")
        return
    api = APIClient()
    # Load current data to pre‑fill the form.
    with loading_overlay("Loading current secret…"):
        try:
            resp = api.retrieve_secret(secret_id)
            current = resp.data
        except ApiError as err:
            show_error(f"Failed to load secret: {err}")
            return
    if not current:
        st.error("Secret not found.")
        return
    # Convert stored enum name (e.g., "API_KEY") to enum value (e.g., "api_key") for dropdown
    stored_type = (current.metadata.additional or {}).get("secret_type", "API_KEY")
    secret_type_value = stored_type.lower() if stored_type in ["API_KEY", "PASSWORD", "CERTIFICATE", "TOKEN", "OTHER", "UNKNOWN", "PRIVATE_KEY"] else "api_key"
    initial = {
        "name": current.name,
        "secret_type": secret_type_value,
        "value": "",
        "labels": current.metadata.labels or {},
    }
    # ------------------------------------------------------------------
    # Layout – place the update form in a clean container
    # ------------------------------------------------------------------
    with st.container():
        st.subheader("Update Protection")
        st.caption("Modify the protection settings of an existing asset.")
        form_data = render_secret_form(mode="update", initial_data=initial)
        if not form_data:
            return
        with loading_overlay("Updating secret…"):
            try:
                api.update_secret(
                    secret_id=secret_id,
                    value=form_data["value"],
                    name=form_data["name"],
                    tags=form_data["labels"],
                )
                show_success("Secret updated successfully.")
                st.session_state["selected_page"] = "secret_details"
            except ApiError as err:
                show_error(f"Update failed: {err}")
