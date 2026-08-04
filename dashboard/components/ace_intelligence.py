"""ACE Intelligence Panel – lightweight deterministic inference.
This component reads the current form values from ``st.session_state`` and
produces a set of security‑focused insights without any backend calls.
"""

import streamlit as st
from typing import List

# ----- Helper inference functions ------------------------------------------------

def _contains_any(text: str, keywords: List[str]) -> bool:
    lower = text.lower()
    return any(k in lower for k in keywords)

# Business context inference based on asset name
def infer_business_context(name: str) -> str:
    name = name.lower()
    if any(k in name for k in ["stripe", "payment", "billing"]):
        return "Payment Infrastructure"
    if any(k in name for k in ["jwt", "oauth", "auth"]):
        return "Authentication"
    if any(k in name for k in ["github", "gitlab", "repo"]):
        return "Development"
    if any(k in name for k in ["prod", "production"]):
        return "Production Environment"
    if any(k in name for k in ["test", "dev", "development"]):
        return "Development Environment"
    return "General"

# Simple deterministic risk score (0‑100)
def infer_risk_score(name: str) -> int:
    score = 20  # base
    if _contains_any(name, ["stripe", "payment", "billing"]):
        score += 30
    if _contains_any(name, ["secret", "key", "token"]):
        score += 25
    if _contains_any(name, ["prod", "production"]):
        score += 15
    # Clamp
    return min(score, 100)

def infer_threat_level(score: int) -> str:
    if score >= 80:
        return "High"
    if score >= 50:
        return "Medium"
    return "Low"

def infer_protection(score: int) -> str:
    # Simple mapping – higher score prefers hybrid
    if score >= 70:
        return "Hybrid Enterprise"
    return "Standard Encryption"

def infer_storage(_: str) -> str:
    # For now always the same – can be extended later
    return "Encrypted Vault"

def infer_rotation(_: str) -> str:
    return "30‑Day Rotation"

def generate_observations(name: str, context: str, score: int) -> List[str]:
    obs = []
    if "Production" in context:
        obs.append("Production environment detected.")
    if "Payment" in context:
        obs.append("Financial workload inferred.")
    if score >= 70:
        obs.append("Hybrid encryption recommended.")
    obs.append("30‑day rotation advised.")
    # Ensure 3‑6 observations
    return obs[:6]

# ----- Main render function ------------------------------------------------------

def render_ace_intelligence() -> None:
    """Render the ACE Intelligence side‑panel.
    Reads ``st.session_state`` values ``name``, ``secret_type`` and ``value``.
    All values are optional – missing values yield placeholder output.
    """
    # Pull current values; default to empty string if missing
    name = st.session_state.get("name", "")
    # secret_type and value are not used for the simple rules but may be useful later
    # secret_type = st.session_state.get("secret_type", "")
    # value = st.session_state.get("value", "")

    # Compute derived pieces
    business = infer_business_context(name) if name else "—"
    risk = infer_risk_score(name) if name else "—"
    threat = infer_threat_level(int(risk)) if isinstance(risk, int) else "—"
    protection = infer_protection(int(risk)) if isinstance(risk, int) else "—"
    storage = infer_storage(name)
    rotation = infer_rotation(name)
    confidence = "Low"
    # Confidence: more fields filled → higher confidence
    filled = sum(bool(st.session_state.get(k)) for k in ["name", "secret_type", "value"])
    if filled == 3:
        confidence = "High"
    elif filled == 2:
        confidence = "Medium"

    observations = generate_observations(name, business, int(risk) if isinstance(risk, int) else 0)

    # Render panel – use Streamlit markdown for headings
    st.subheader("ACE Intelligence")
    st.markdown(f"**ACE Status:** Operational")
    st.markdown(f"**Business Context:** {business}")
    st.markdown(f"**Risk Score:** {risk}")
    st.markdown(f"**Confidence:** {confidence}")
    st.markdown(f"**Threat Level:** {threat}")
    st.markdown(f"**Recommended Protection:** {protection}")
    st.markdown(f"**Recommended Storage:** {storage}")
    st.markdown(f"**Rotation Recommendation:** {rotation}")
    st.markdown("**ACE Observations:**")
    for obs in observations:
        st.markdown(f"- {obs}")
