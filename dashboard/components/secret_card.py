"""Executive summary card displaying details of a single secret.

Used on the Secret Details page. Shows classification, risk, policy, crypto,
and metadata in a consolidated view.
"""

from __future__ import annotations

import streamlit as st

from dashboard.models.secret import Secret
from dashboard.utils.formatter import format_datetime, tags_to_str
from .risk_badge import render_risk_badge
from .policy_badge import render_policy_badge

__all__: list[str] = ["render_secret_card"]


def render_secret_card(secret: Secret) -> None:
    """Render an executive summary card with the secret's core information.
    """
    metadata = secret.metadata
    
    st.subheader(secret.name)
    
    # Classification badge
    if metadata.classification:
        st.markdown(f"**Classification:** {metadata.classification}")
    
    # Risk and policy badges
    risk_level = (metadata.risk_level or "unknown").lower()
    policy_result = (metadata.policy_result or "unknown").lower()
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Risk Level:**")
        render_risk_badge(risk_level)
    with col2:
        st.write("**Policy:**")
        render_policy_badge(policy_result)
    
    # Risk score
    if metadata.risk_score is not None:
        st.metric(label="Risk Score", value=metadata.risk_score)
    
    # Crypto profile
    if metadata.crypto_profile:
        st.markdown(f"**Crypto Profile:** {metadata.crypto_profile}")
    
    # Algorithms
    st.markdown(f"**Primary Algorithm:** {metadata.primary_algorithm or secret.algorithm}")
    if metadata.secondary_algorithm:
        st.markdown(f"**Secondary Algorithm:** {metadata.secondary_algorithm}")
    
    # Rotation
    if metadata.rotation_days is not None:
        st.markdown(f"**Rotation Days:** {metadata.rotation_days}")
    
    # Timestamps
    st.markdown(f"**Created:** {format_datetime(secret.created_at)}")
    st.markdown(f"**Updated:** {format_datetime(secret.updated_at)}")
    if metadata.encrypted_at:
        st.markdown(f"**Encrypted At:** {metadata.encrypted_at}")
    
    # Labels
    if metadata.labels:
        label_str = ", ".join([f"{k}={v}" for k, v in metadata.labels.items()])
        st.markdown(f"**Labels:** {label_str}")