"""Page for creating a new secret.
"""

import uuid
import streamlit as st

from dashboard.services.api_client import APIClient, ApiError
from dashboard.components.secret_form import render_secret_form
from dashboard.components.toast import show_success, show_error
from dashboard.components.loading_overlay import loading_overlay
from dashboard.components.ace_intelligence import render_ace_intelligence

__all__: list[str] = ["render_create_secret_page"]


def render_create_secret_page() -> None:
    """Render the secret creation workflow.
    """
    st.subheader("Protect New Asset")
    st.caption("Create a new protected asset using adaptive cryptography.")
    # Layout: left side – form (≈60%), right side – ACE Intelligence panel (≈40%)
    col_left, col_right = st.columns([3, 2])
    with col_left:
        form_data = render_secret_form(mode="create")
    with col_right:
        # The panel updates live based on the current session_state values

        render_ace_intelligence()
    if not form_data:
        # Form not submitted yet.
        return
    # Build a unique identifier for the secret.
    identifier = str(uuid.uuid4())
    api = APIClient()
    # ------------------------------------------------------------------
    # Simulated pipeline visualization
    # ------------------------------------------------------------------
    steps = [
        "Building Context",
        "Classifying Secret",
        "Risk Analysis",
        "Policy Evaluation",
        "Crypto Selection",
        "Encryption",
        "Storage Complete",
    ]
    progress_placeholder = st.empty()
    progress_bar = st.progress(0)
    for i, step in enumerate(steps, start=1):
        progress_placeholder.write(f"✔ {step}")
        progress_bar.progress(i / len(steps))
        # Brief pause to make the animation perceptible
        import time
        time.sleep(0.3)
    # ------------------------------------------------------------------
    # Actual API call to store the secret
    # ------------------------------------------------------------------
    with loading_overlay("Creating secret…"):
        try:
            resp = api.create_secret(
                identifier=identifier,
                name=form_data["name"],
                value=form_data["value"],
                secret_type=form_data["secret_type"],
                tags=form_data["labels"],
            )
            show_success("Secret created successfully.")
            # ------------------------------------------------------------------
            # Analysis card – display key details without raw JSON
            # ------------------------------------------------------------------
            secret = resp.data
            if secret:
                with st.container():
                    st.subheader("Asset Analysis")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        metadata = secret.metadata
                        st.markdown(f"**Classification:** {metadata.classification or 'N/A'}")
                        st.markdown(f"**Risk Score:** {metadata.risk_score if metadata.risk_score is not None else 'N/A'}")
                        st.markdown(f"**Risk Level:** {metadata.risk_level or 'N/A'}")
                        st.markdown(f"**Crypto Profile:** {metadata.crypto_profile or 'N/A'}")
                    with col_b:
                        metadata = secret.metadata
                        st.markdown(f"**Primary Algorithm:** {metadata.primary_algorithm or secret.algorithm}")
                        st.markdown(f"**Secondary Algorithm:** {metadata.secondary_algorithm or 'N/A'}")
                        st.markdown(f"**PQ Key:** N/A")  # until backend provides it
                        st.markdown(f"**Rotation Days:** {metadata.rotation_days if metadata.rotation_days is not None else 'N/A'}")
                        st.markdown(f"**Environment:** {metadata.labels.get('environment', 'N/A')}")
            # Return to dashboard after creation.
            st.session_state["selected_page"] = "dashboard"
        except ApiError as err:
            show_error(f"Failed to create secret: {err}")
