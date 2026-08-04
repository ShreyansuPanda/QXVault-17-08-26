"""Model summarising the decision taken for a request.

Purpose:
    Communicates the selected policy, algorithm and storage back‑end along with
    reasoning and alternatives.
Owner:
    Decision Engine
Created By:
    Decision Service
Consumed By:
    Audit Service, Telemetry Service
Lifecycle:
    Produced after policy evaluation and used for logging and reporting.
Example:
    >>> from ace.models import DecisionReport
    >>> dr = DecisionReport(
    ...     selected_policy="strict",
    ...     selected_algorithm="AES256_GCM",
    ...     selected_storage="hashicorp_vault",
    ...     decision_reason="Compliance requirement",
    ...     confidence=0.99,
    ...     alternative_decisions=["lenient"],
    ...     warnings=[],
    ...     recommendations=["enable_audit"],
    ... )
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field
from ace.constants.algorithms import SupportedAlgorithm
from ace.constants.storage import StorageProvider

__all__: list[str] = ["DecisionReport"]


class DecisionReport(BaseModel):
    """Immutable representation of the engine's decision for a request."""

    model_config = ConfigDict(frozen=True)

    selected_policy: str = Field(..., description="Policy level identifier (e.g., strict)")
    selected_algorithm: SupportedAlgorithm = Field(..., description="Chosen cryptographic algorithm")
    selected_storage: StorageProvider = Field(..., description="Chosen storage provider")
    decision_reason: str = Field(..., description="Human‑readable justification")
    confidence: float = Field(..., description="Confidence score (0‑1)")
    alternative_decisions: List[str] = Field(..., description="Other viable decisions")
    warnings: List[str] = Field(..., description="Any warnings generated during decision")
    rejected_options: List[str] = Field(..., description="Options that were evaluated but not selected")
    rationale: str = Field(..., description="Detailed explainability rationale for the decision")
    recommendations: List[str] = Field(..., description="Post‑decision recommendations")
