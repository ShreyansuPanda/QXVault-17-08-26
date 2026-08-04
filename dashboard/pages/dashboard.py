"""Main Dashboard page – lists secrets and provides navigation.
"""

import streamlit as st
from typing import List
import pandas as pd
import altair as alt

from dashboard.services.api_client import APIClient, ApiError
from dashboard.models.secret import Secret
from dashboard.components.secret_table import render_secret_table
from dashboard.components.toast import show_error, show_success
from dashboard.components.loading_overlay import loading_overlay

__all__: list[str] = ["render_dashboard_page"]


def render_dashboard_page() -> None:
    """Render the secret listing view with overview metrics."""

    # --- Layout containers -------------------------------------------------
    st.subheader("Security Overview")
    st.caption("Current protection posture and security intelligence overview.")

    container = st.container()

    with container:
        # Metric cards row
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(label="Total Secrets", value="0")
        with col2:
            st.metric(label="High Risk Secrets", value="0")
        with col3:
            st.metric(label="Low Risk Secrets", value="0")
        with col4:
            st.metric(label="Hybrid Protected", value="0")
        st.markdown("---")
        # Action buttons
        left, right = st.columns([1, 1])
        with left:
            if st.button("Refresh"):
                st.session_state["refresh_trigger"] = not st.session_state.get("refresh_trigger", False)
        with right:
            if st.button("Protect New Asset"):
                st.session_state["selected_page"] = "create_secret"
                return
    # --- Data fetching ------------------------------------------------------
    api = APIClient()
    with loading_overlay("Fetching secrets…"):
        try:
            response = api.list_secrets()
            secrets: List[Secret] = response.data or []
        except ApiError as err:
            show_error(f"Failed to load secrets: {err}")
            return
    # --- Compute metrics ----------------------------------------------------
    total = len(secrets)
    high_risk = sum(1 for s in secrets if (s.metadata.risk_level or "").lower() == "high")
    low_risk = sum(1 for s in secrets if (s.metadata.risk_level or "").lower() == "low")
    hybrid = sum(1 for s in secrets if s.metadata.hybrid)
    # Update metric values
    col1.metric(label="Total Secrets", value=str(total))
    col2.metric(label="High Risk Secrets", value=str(high_risk))
    col3.metric(label="Low Risk Secrets", value=str(low_risk))
    col4.metric(label="Hybrid Protected", value=str(hybrid))
    st.markdown("### Recent Secrets")
    # Show the most recent 5 secrets (sorted by creation date)
    recent = sorted(secrets, key=lambda s: s.created_at, reverse=True)[:5]
    render_secret_table(recent)

    # ---------------------------------------------------------------
    # Visual charts – risk distribution & crypto profile usage
    # ---------------------------------------------------------------
    # Risk distribution
    risk_counts = {}
    for s in secrets:
        level = (s.metadata.risk_level or "unknown").lower()
        risk_counts[level] = risk_counts.get(level, 0) + 1
    df_risk = pd.DataFrame(list(risk_counts.items()), columns=["Risk Level", "Count"]).sort_values("Risk Level")
    risk_chart = alt.Chart(df_risk).mark_bar().encode(
        x=alt.X("Risk Level:N", title="Risk Level"),
        y=alt.Y("Count:Q", title="Number of Secrets"),
        tooltip=["Risk Level", "Count"],
        color=alt.Color("Risk Level:N", legend=None)
    ).properties(height=300, title="Risk Level Distribution")
    st.altair_chart(risk_chart, use_container_width=True)

    # Crypto profile distribution
    profile_counts = {}
    for s in secrets:
        profile = s.metadata.crypto_profile or s.metadata.additional.get("crypto_profile") or "unknown"
        profile_counts[profile] = profile_counts.get(profile, 0) + 1
    df_profile = pd.DataFrame(list(profile_counts.items()), columns=["Crypto Profile", "Count"]).sort_values("Crypto Profile")
    profile_chart = alt.Chart(df_profile).mark_bar().encode(
        x=alt.X("Crypto Profile:N", title="Crypto Profile"),
        y=alt.Y("Count:Q", title="Number of Secrets"),
        tooltip=["Crypto Profile", "Count"],
        color=alt.Color("Crypto Profile:N", legend=None)
    ).properties(height=300, title="Crypto Profile Usage")
    st.altair_chart(profile_chart, use_container_width=True)
