'''Recommendation generation module.
It consumes the results of other intelligence engines and produces a list of
actionable, static recommendations based solely on simple rule-based mapping.
No new analysis or regex is performed – the engine is deterministic and offline.
'''

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from .leakage import LeakageAnalysis
from .validation_models import ValidationAnalysis
from .quality import QualityAnalysis
from .entropy import EntropyAnalysis
from .metadata import MetadataAnalysis
from .fingerprint import SecretFingerprint
from .encoding import EncodingAnalysis


# ---------------------------------------------------------------------------
# Data models (local – not in types.py)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Recommendation:
    """Single recommendation entry.
    ``title`` – short actionable headline.
    ``description`` – longer explanatory text.
    ``priority`` – one of ``"High"``, ``"Medium"``, ``"Low"``.
    ``category`` – broad grouping (e.g. ``"Secret Quality"``).
    """

    title: str
    description: str
    priority: str
    category: str


@dataclass(frozen=True)
class RecommendationAnalysis:
    """Container for all generated recommendations.
    ``recommendations`` – list of :class:`Recommendation` objects.
    ``summary`` – concise human‑readable overview.
    """

    recommendations: List[Recommendation] = field(default_factory=list)
    summary: str = ""


class RecommendationEngine:
    """Generates security recommendations from existing analysis results.
    The ``generate`` method takes the concrete analysis objects produced by the
    other engines. It returns a :class:`RecommendationAnalysis`.
    """

    @staticmethod
    def _add(rec_list: List[Recommendation], title: str, description: str, priority: str, category: str) -> None:
        rec_list.append(Recommendation(title=title, description=description, priority=priority, category=category))

    @staticmethod
    def _deduplicate(rec_list: List[Recommendation]) -> List[Recommendation]:
        seen = set()
        unique = []
        for r in rec_list:
            key = (r.title, r.category)
            if key not in seen:
                seen.add(key)
                unique.append(r)
        return unique

    @staticmethod
    def _recommend_leakage(leakage: LeakageAnalysis) -> List[Recommendation]:
        recs: List[Recommendation] = []
        if leakage.contains_credentials:
            RecommendationEngine._add(
                recs,
                title="Avoid embedded credentials",
                description="Do not embed usernames or passwords directly inside URLs or connection strings.",
                priority="High",
                category="Credential Exposure",
            )
        if leakage.contains_connection_string:
            RecommendationEngine._add(
                recs,
                title="Remove credentials from connection strings",
                description="Store database credentials separately; use secret references instead.",
                priority="High",
                category="Credential Exposure",
            )
        if leakage.contains_database_url:
            RecommendationEngine._add(
                recs,
                title="Secure database URLs",
                description="Database URLs should not contain plaintext credentials.",
                priority="High",
                category="Credential Exposure",
            )
        if leakage.contains_bearer_token:
            RecommendationEngine._add(
                recs,
                title="Rotate exposed bearer token",
                description="Bearer tokens should not appear in plaintext; rotate immediately.",
                priority="High",
                category="Authentication",
            )
        if leakage.contains_cookie:
            RecommendationEngine._add(
                recs,
                title="Protect session cookies",
                description="Cookies containing session data should be secured and rotated.",
                priority="Medium",
                category="Authentication",
            )
        if leakage.contains_environment_variable:
            RecommendationEngine._add(
                recs,
                title="Avoid secrets in environment variable assignments",
                description="Do not hardcode secret values in environment variable assignments.",
                priority="High",
                category="Credential Exposure",
            )
        if leakage.contains_private_ip:
            RecommendationEngine._add(
                recs,
                title="Review private network exposure",
                description="Ensure internal network addresses are not unintentionally exposed.",
                priority="Medium",
                category="Network",
            )
        if leakage.contains_public_ip:
            RecommendationEngine._add(
                recs,
                title="Review public IP exposure",
                description="Verify that public IP addresses in secrets are intentional.",
                priority="Low",
                category="Network",
            )
        if leakage.contains_email:
            RecommendationEngine._add(
                recs,
                title="Remove email addresses from secrets",
                description="Email addresses should not be embedded in secret values.",
                priority="Low",
                category="Data Exposure",
            )
        if leakage.warnings:
            for w in leakage.warnings:
                RecommendationEngine._add(
                    recs,
                    title="Address leakage warning",
                    description=w,
                    priority="Medium",
                    category="Leakage",
                )
        return recs

    @staticmethod
    def _recommend_entropy(entropy: EntropyAnalysis) -> List[Recommendation]:
        recs: List[Recommendation] = []
        if entropy.weak:
            RecommendationEngine._add(
                recs,
                title="Increase secret entropy",
                description="Use a longer, more random secret generated by a cryptographically secure RNG.",
                priority="High",
                category="Entropy",
            )
        if entropy.repeated_sequence:
            RecommendationEngine._add(
                recs,
                title="Avoid repeated sequences in secrets",
                description="Repeated patterns significantly reduce effective entropy.",
                priority="Medium",
                category="Entropy",
            )
        if entropy.length < 16:
            RecommendationEngine._add(
                recs,
                title="Increase secret length",
                description="Short secrets have lower entropy; use at least 32 characters for high-security contexts.",
                priority="Medium",
                category="Entropy",
            )
        return recs

    @staticmethod
    def _recommend_validation(validation: ValidationAnalysis) -> List[Recommendation]:
        recs: List[Recommendation] = []
        if not validation.is_valid:
            RecommendationEngine._add(
                recs,
                title="Replace malformed credential",
                description="The credential does not match the expected format for its provider.",
                priority="High",
                category="Validation",
            )
        if validation.validation_score < 50:
            RecommendationEngine._add(
                recs,
                title="Review credential format",
                description=f"Validation score is low ({validation.validation_score}/100); verify the secret structure.",
                priority="Medium",
                category="Validation",
            )
        if validation.issues:
            for issue in validation.issues:
                if "checksum" in issue.lower():
                    RecommendationEngine._add(
                        recs,
                        title="Fix checksum validation failure",
                        description="The secret failed checksum verification; it may be corrupted or mistyped.",
                        priority="High",
                        category="Validation",
                    )
                elif "format" in issue.lower() or "structure" in issue.lower():
                    RecommendationEngine._add(
                        recs,
                        title="Correct credential format",
                        description=f"Format issue: {issue}",
                        priority="High",
                        category="Validation",
                    )
        return recs

    @staticmethod
    def _recommend_quality(quality: QualityAnalysis) -> List[Recommendation]:
        recs: List[Recommendation] = []
        if quality.quality_level == "Very Weak":
            RecommendationEngine._add(
                recs,
                title="Use a stronger secret",
                description="Replace this secret with a randomly generated value of sufficient length and entropy.",
                priority="High",
                category="Secret Quality",
            )
        elif quality.quality_level == "Weak":
            RecommendationEngine._add(
                recs,
                title="Improve secret quality",
                description="Consider using a generated secret with mixed character classes and no predictable patterns.",
                priority="Medium",
                category="Secret Quality",
            )
        if quality.dictionary_match:
            RecommendationEngine._add(
                recs,
                title="Avoid dictionary words in secrets",
                description="Dictionary words make secrets vulnerable to dictionary attacks.",
                priority="High",
                category="Secret Quality",
            )
        if quality.sequential_patterns:
            RecommendationEngine._add(
                recs,
                title="Avoid sequential patterns",
                description="Sequential characters (e.g., 123456, abcdef) drastically reduce secret strength.",
                priority="High",
                category="Secret Quality",
            )
        if quality.repeated_patterns:
            RecommendationEngine._add(
                recs,
                title="Avoid repeated patterns",
                description="Repeated substrings (e.g., ababab) lower entropy and predictability.",
                priority="Medium",
                category="Secret Quality",
            )
        if not quality.strengths:
            RecommendationEngine._add(
                recs,
                title="Add character diversity",
                description="Include uppercase, lowercase, digits, and symbols to increase strength.",
                priority="Medium",
                category="Secret Quality",
            )
        return recs

    @staticmethod
    def _recommend_metadata(metadata: MetadataAnalysis) -> List[Recommendation]:
        recs: List[Recommendation] = []
        if metadata.environment == "Production":
            RecommendationEngine._add(
                recs,
                title="Enforce strict rotation for production secrets",
                description="Production secrets should be rotated frequently and monitored.",
                priority="High",
                category="Operations",
            )
        if metadata.compliance_tags:
            for tag in metadata.compliance_tags:
                RecommendationEngine._add(
                    recs,
                    title=f"Ensure {tag} compliance",
                    description=f"This secret is tagged for {tag}; verify handling meets requirements.",
                    priority="High",
                    category="Compliance",
                )
        if metadata.rotation_recommendation:
            RecommendationEngine._add(
                recs,
                title="Follow rotation schedule",
                description=f"Recommended rotation: {metadata.rotation_recommendation}.",
                priority="Medium",
                category="Operations",
            )
        return recs

    def generate(
        self,
        fingerprint: SecretFingerprint,
        encoding: EncodingAnalysis,
        entropy: EntropyAnalysis,
        metadata: MetadataAnalysis,
        leakage: LeakageAnalysis,
        validation: ValidationAnalysis,
        quality: QualityAnalysis,
    ) -> RecommendationAnalysis:
        recommendations: List[Recommendation] = []

        recommendations.extend(self._recommend_leakage(leakage))
        recommendations.extend(self._recommend_entropy(entropy))
        recommendations.extend(self._recommend_validation(validation))
        recommendations.extend(self._recommend_quality(quality))
        recommendations.extend(self._recommend_metadata(metadata))

        # Provider-specific best practices
        if fingerprint.provider == "OpenAI":
            self._add(
                recommendations,
                title="Store API keys securely",
                description="Store API keys in a dedicated secret management solution instead of source code.",
                priority="Medium",
                category="Provider Best Practice",
            )
        if fingerprint.provider == "AWS":
            self._add(
                recommendations,
                title="Use IAM roles over access keys",
                description="Prefer IAM roles for AWS workloads; rotate access keys regularly.",
                priority="Medium",
                category="Provider Best Practice",
            )
        if fingerprint.provider == "GitHub":
            self._add(
                recommendations,
                title="Use fine-grained PATs",
                description="Prefer fine-grained personal access tokens with minimal scopes.",
                priority="Medium",
                category="Provider Best Practice",
            )

        # Deduplicate
        recommendations = self._deduplicate(recommendations)

        # Build summary
        if recommendations:
            summary = f"{len(recommendations)} recommendation{'s' if len(recommendations) != 1 else ''} generated from leakage, entropy, validation, quality, and metadata analysis."
        else:
            summary = "No security recommendations generated."

        return RecommendationAnalysis(recommendations=recommendations, summary=summary)