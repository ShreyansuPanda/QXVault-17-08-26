# Architecture page – visual representation of the Adaptive Cryptography Engine pipeline.
# Reachable via the sidebar entry "Architecture".
# Uses simple Streamlit layout components to illustrate the data flow.

import streamlit as st

__all__: list[str] = ["render_architecture_page"]


def render_architecture_page() -> None:
    """Render the pipeline diagram using markdown and arrows."""
    st.subheader("Architecture")
    st.caption("Adaptive Cryptography Engine pipeline diagram")
    st.markdown("---")
    steps = [
        "User",
        "REST API",
        "Context Builder",
        "Secret Classifier",
        "Risk Engine",
        "Policy Engine",
        "Crypto Selector",
        "AES Encryption",
        "Hybrid (AES + ML‑KEM) Encryption",
        "Vault Storage",
    ]
    for i, step in enumerate(steps):
        st.subheader(step)
        if i < len(steps) - 1:
            st.markdown("⬇️")
    st.markdown("---")
    st.success("The pipeline runs automatically when a secret is stored.")
