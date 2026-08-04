"""Reusable secret form component.

The form is used for both creating a new secret and updating an existing one.
It validates required fields locally before invoking the API client.
"""

from __future__ import annotations

import streamlit as st
from typing import Optional, List, Dict

from dashboard.utils.validators import (
    validate_non_empty,
    validate_secret_type,
    SUPPORTED_SECRET_TYPES,
    parse_labels,
)

__all__: list[str] = ["render_secret_form"]


def render_secret_form(
    *,
    mode: str = "create",
    initial_data: Optional[Dict] = None,
) -> Optional[Dict]:
    """Render a streamlit form and return a dict with cleaned data.

    Args:
    mode: ``"create"`` or ``"update"`` – determines which fields are required.
    initial_data: Optional mapping with keys ``name``, ``secret_type``, ``value``, ``tags``.

    Returns:
    ``None`` if the user cancels/submits invalid data; otherwise a dict with
    ``name``, ``secret_type``, ``value``, ``tags`` (list of strings).
    """
    data = initial_data or {}
    # Render inputs without a Streamlit form to allow live updates
# Using explicit keys so values are stored in st.session_state
# The submit button will act as the form trigger

    name = st.text_input("Name", value=data.get("name", ""), key="name")
    secret_type = st.selectbox(
        "Asset Type", key="secret_type",
        options=SUPPORTED_SECRET_TYPES,
        index=SUPPORTED_SECRET_TYPES.index(data.get("secret_type", SUPPORTED_SECRET_TYPES[0]))
        if data.get("secret_type") in SUPPORTED_SECRET_TYPES
        else 0,
    )
    value = st.text_area("Protected Value", value=data.get("value", ""), height=150, key="value")
    labels_str = st.text_area(
        "Labels (key=value, one per line or comma‑separated)",
        value="\n".join([f"{k}={v}" for k, v in (data.get("labels", {})).items()])
        if isinstance(data.get("labels"), dict)
        else "",
    )
    submit = st.button("Submit")
    if not submit:
        return None
    # Validate fields – raise error messages via Streamlit
    try:
        validate_non_empty(name, "Name")
        validate_non_empty(value, "Protected Value")
        validate_secret_type(secret_type)
    except ValueError as ve:
        st.error(str(ve))
        return None
    try:
        labels = parse_labels(labels_str)
    except ValueError as ve:
        st.error(str(ve))
        return None
    return {
        "name": name,
        "secret_type": secret_type,
        "value": value,
        "labels": labels,
    }
