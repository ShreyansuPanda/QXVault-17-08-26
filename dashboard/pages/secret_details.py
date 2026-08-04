"""Secret Details page – shows full information and actions.
"""

import streamlit as st
import json
from datetime import datetime

from dashboard.services.api_client import APIClient, ApiError
from dashboard.models.secret import Secret
from dashboard.components.secret_card import render_secret_card
from dashboard.components.toast import show_success, show_error
from dashboard.components.loading_overlay import loading_overlay

__all__: list[str] = ["render_secret_details_page"]


def render_secret_details_page() -> None:
    """Render details for the secret selected in the dashboard table.
    """
    secret_id = st.session_state.get("selected_secret_id")
    if not secret_id:
        st.warning("No secret selected.")
        return

    # Session state keys for this secret
    revealed_key = f"revealed_secret_{secret_id}"
    timestamp_key = f"reveal_timestamp_{secret_id}"
    copy_pending_key = f"copy_pending_{secret_id}"

    # Clear stale reveal state when navigating between secrets
    last_viewed = st.session_state.get("last_viewed_secret_id")
    if last_viewed is not None and last_viewed != secret_id:
        # Clear reveal state for the previously viewed secret
        st.session_state.pop(f"revealed_secret_{last_viewed}", None)
        st.session_state.pop(f"reveal_timestamp_{last_viewed}", None)
        st.session_state.pop(f"copy_pending_{last_viewed}", None)
    st.session_state["last_viewed_secret_id"] = secret_id

    api = APIClient()
    with loading_overlay("Loading secret details…"):
        try:
            resp = api.retrieve_secret(secret_id)
            secret: Secret = resp.data
        except ApiError as err:
            show_error(f"Failed to retrieve secret: {err}")
            return
    if not secret:
        st.error("Secret not found.")
        return

    st.subheader("Security Report")
    st.caption("Detailed security analysis for the selected asset.")
    render_secret_card(secret)
    # ------------------------------------------------------------------
    # Structured information sections – use normalized Metadata model directly
    # ------------------------------------------------------------------
    metadata = secret.metadata

    # ---- General Information ----
    with st.expander("General Information", expanded=True):
        st.markdown(f"**Name:** {secret.name}")
        st.markdown(f"**Algorithm:** {secret.algorithm}")
        st.markdown(f"**Created:** {secret.created_at}")
        st.markdown(f"**Updated:** {secret.updated_at}")
        if metadata.classification:
            st.markdown(f"**Classification:** {metadata.classification}")

    # ---- Risk Information ----
    with st.expander("Risk Information", expanded=True):
        st.metric(label="Risk Level", value=metadata.risk_level or "N/A")
        st.metric(label="Risk Score", value=str(metadata.risk_score) if metadata.risk_score is not None else "N/A")
        st.metric(label="Policy Result", value=metadata.policy_result or "N/A")

    # ---- Crypto Information ----
    with st.expander("Crypto Information", expanded=True):
        st.metric(label="Crypto Profile", value=metadata.crypto_profile or "N/A")
        st.metric(label="Primary Algorithm", value=metadata.primary_algorithm or secret.algorithm)
        st.metric(label="Secondary Algorithm", value=metadata.secondary_algorithm or "N/A")
        st.metric(label="Rotation Days", value=str(metadata.rotation_days) if metadata.rotation_days is not None else "N/A")
        hybrid_enabled = "Yes" if metadata.hybrid else "No"
        st.metric(label="Hybrid Enabled", value=hybrid_enabled)

    # ---- Encryption Information ----
    with st.expander("Encryption Information", expanded=True):
        st.metric(label="Encrypted At", value=metadata.encrypted_at or "N/A")

    # ---- Metadata (Labels) ----
    with st.expander("Metadata", expanded=False):
        if metadata.labels:
            label_str = ", ".join([f"{k}={v}" for k, v in metadata.labels.items()])
            st.markdown(f"**Labels:** {label_str}")
        else:
            st.markdown("**Labels:** None")

    # ------------------------------------------------------------------
    # Action buttons
    # ------------------------------------------------------------------
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Update Protection"):
            # Clear reveal state when navigating away
            st.session_state.pop(revealed_key, None)
            st.session_state.pop(timestamp_key, None)
            st.session_state.pop(copy_pending_key, None)
            st.session_state["selected_page"] = "update_secret"
    with col2:
        if st.button("Remove Protected Asset"):
            if st.checkbox("Confirm deletion", key="delete_confirm"):
                with loading_overlay("Deleting secret…"):
                    try:
                        api.delete_secret(secret_id)
                        show_success("Secret deleted.")
                        st.session_state["selected_page"] = "dashboard"
                    except ApiError as err:
                        show_error(f"Deletion failed: {err}")
    with col3:
        # Reveal / Hide button logic
        if revealed_key not in st.session_state:
            if st.button("Reveal Secret"):
                with loading_overlay("Revealing secret…"):
                    try:
                        reveal_resp = api.reveal_secret(secret_id)
                        plaintext = reveal_resp.data.get("plaintext")
                        if plaintext:
                            st.session_state[revealed_key] = plaintext
                            st.session_state[timestamp_key] = datetime.utcnow().isoformat()
                            show_success("Secret revealed.")
                        else:
                            show_error("Plaintext not available.")
                    except ApiError as err:
                        show_error(f"Reveal failed: {err}")
        else:
            if st.button("Hide Secret"):
                # Clear only the revealed secret and timestamp for this secret
                st.session_state.pop(revealed_key, None)
                st.session_state.pop(timestamp_key, None)
                show_success("Secret hidden.")

    # ------------------------------------------------------------------
    # Display revealed plaintext from session state (outside button handlers)
    # ------------------------------------------------------------------
    if revealed_key in st.session_state:
        plaintext = st.session_state[revealed_key]
        timestamp = st.session_state.get(timestamp_key)
        # Auto-hide after 30 seconds
        if timestamp:
            try:
                reveal_time = datetime.fromisoformat(timestamp)
                elapsed = (datetime.utcnow() - reveal_time).total_seconds()
                if elapsed > 30:
                    # Clear revealed state automatically
                    st.session_state.pop(revealed_key, None)
                    st.session_state.pop(timestamp_key, None)
                    show_success("Secret auto-hidden after 30 seconds.")
                    st.rerun()
            except ValueError:
                # Invalid timestamp format - ignore and continue showing
                pass
        
        st.subheader("Plaintext")
        # Show plaintext and copy button side by side
        col_plain, col_copy = st.columns([4, 1])
        with col_plain:
            st.code(plaintext)
        with col_copy:
            if st.button("Copy Secret", key=f"copy_{secret_id}"):
                # Store plaintext for client-side copy on next render
                st.session_state[copy_pending_key] = plaintext
                st.rerun()
        if timestamp:
            st.caption(f"Revealed at: {timestamp}")

    # ------------------------------------------------------------------
    # Handle pending copy (client-side clipboard write)
    # ------------------------------------------------------------------
    if copy_pending_key in st.session_state:
        plaintext_to_copy = st.session_state.pop(copy_pending_key)
        # Inject a script that copies to clipboard
        js = f"""
        <script>
            navigator.clipboard.writeText({json.dumps(plaintext_to_copy)});
        </script>
        """
        st.components.v1.html(js, height=0)
        show_success("Secret copied to clipboard.")