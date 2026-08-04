'''Explainability engine – produces a human‑readable list of reasons
why a particular fingerprint, encoding, entropy, metadata, leakage,
validation, and quality assessment was made. The output is wrapped
in an :class:`Explanation` dataclass.
'''

from __future__ import annotations

from typing import List

from .types import (
    SecretFingerprint,
    EncodingAnalysis,
    EntropyAnalysis,
    MetadataAnalysis,
    Explanation,
)
from .leakage import LeakageAnalysis
from .validation_models import ValidationAnalysis
from .quality import QualityAnalysis


class ExplainabilityEngine:
    """Collects explanatory strings from the individual analysis results.
    The goal is transparency – each reason references the concrete observation
    that contributed to the final report.
    """

    @staticmethod
    def _explain_fingerprint(fp: SecretFingerprint) -> List[str]:
        if not fp.provider:
            return ["No known fingerprint pattern matched."]
        reasons = [
            f"Provider identified as **{fp.provider}**.",
            f"Credential type inferred as **{fp.credential_type}**.",
        ]
        if fp.details:
            rot = fp.details.get("rotation_recommendation")
            if rot:
                reasons.append(f"Recommended rotation: {rot}.")
            match_score = fp.details.get("match_score")
            if match_score is not None:
                reasons.append(f"Pattern match score: {match_score}/100.")
            matched_by = fp.details.get("matched_by")
            if matched_by:
                reasons.append(f"Matched by: {', '.join(matched_by)}.")
        return reasons

    @staticmethod
    def _explain_encoding(enc: EncodingAnalysis) -> List[str]:
        if not enc.encoding:
            return ["Encoding could not be determined."]
        reasons = [f"Detected encoding: **{enc.encoding}** (confidence {enc.confidence:.0%})."]
        if enc.decoded_payload:
            reasons.append("Decoded JWT payload available.")
        return reasons

    @staticmethod
    def _explain_entropy(ent: EntropyAnalysis) -> List[str]:
        msgs = [
            f"Shannon entropy: {ent.entropy:.2f} bits per character.",
            f"Length: {ent.length} characters.",
        ]
        if ent.repeated_sequence:
            msgs.append("Repeated sequence detected – may indicate low randomness.")
        if ent.weak:
            msgs.append("Secret considered weak based on entropy and length.")
        return msgs

    @staticmethod
    def _explain_metadata(meta: MetadataAnalysis) -> List[str]:
        msgs: List[str] = []
        if meta.environment:
            msgs.append(f"Environment inferred as **{meta.environment}**.")
        if meta.business_domain:
            msgs.append(f"Business domain inferred as **{meta.business_domain}**.")
        if meta.compliance_tags:
            tags = ", ".join(meta.compliance_tags)
            msgs.append(f"Compliance tags detected: {tags}.")
        if meta.rotation_recommendation:
            msgs.append(f"Rotation recommendation: {meta.rotation_recommendation}.")
        return msgs

    @staticmethod
    def _explain_leakage(leakage: LeakageAnalysis) -> List[str]:
        if not leakage.matches and not leakage.detected_items:
            return ["No leakage patterns detected."]
        reasons = []
        if leakage.contains_credentials:
            reasons.append("Embedded credentials found (e.g., username:password@).")
        if leakage.contains_connection_string:
            reasons.append("Database connection string detected – may contain credentials.")
        if leakage.contains_database_url:
            reasons.append("Database URL detected.")
        if leakage.contains_private_ip:
            reasons.append("Private IP address found – internal network exposure risk.")
        if leakage.contains_public_ip:
            reasons.append("Public IP address found.")
        if leakage.contains_domain:
            reasons.append("Domain name detected.")
        if leakage.contains_email:
            reasons.append("Email address detected.")
        if leakage.contains_url:
            reasons.append("URL detected.")
        if leakage.contains_port:
            reasons.append("Port number detected.")
        if leakage.contains_bearer_token:
            reasons.append("Bearer token exposed in plaintext.")
        if leakage.contains_cookie:
            reasons.append("Cookie detected.")
        if leakage.contains_environment_variable:
            reasons.append("Environment variable assignment detected.")
        if leakage.warnings:
            reasons.append(f"Warnings: {len(leakage.warnings)} issue(s) flagged.")
        # Include specific match details
        for m in leakage.matches:
            reasons.append(f"Leakage match: {m.match_type} – {m.description}")
        return reasons

    @staticmethod
    def _explain_validation(validation: ValidationAnalysis) -> List[str]:
        if validation.is_valid:
            reasons = ["Validation passed."]
        else:
            reasons = ["Validation failed."]
        if validation.provider:
            reasons.append(f"Validated against provider: **{validation.provider}**.")
        if validation.secret_type:
            reasons.append(f"Credential type: **{validation.secret_type}**.")
        reasons.append(f"Validation score: {validation.validation_score}/100.")
        reasons.append(f"Confidence in validation result: {validation.confidence:.0%}.")
        if validation.issues:
            reasons.append(f"Issues found: {len(validation.issues)} – " + "; ".join(validation.issues))
        if validation.warnings:
            reasons.append(f"Warnings: {len(validation.warnings)} – " + "; ".join(validation.warnings))
        if validation.validated_checks:
            reasons.append(f"Checks passed: {', '.join(validation.validated_checks)}.")
        return reasons

    @staticmethod
    def _explain_quality(quality: QualityAnalysis) -> List[str]:
        reasons = [
            f"Quality score: {quality.quality_score}/100 ({quality.quality_level})."
        ]
        if quality.strengths:
            reasons.append(f"Strengths: {', '.join(quality.strengths)}.")
        if quality.weaknesses:
            reasons.append(f"Weaknesses: {len(quality.weaknesses)} – " + "; ".join(quality.weaknesses))
        if quality.dictionary_match:
            reasons.append("Dictionary word detected – reduces unpredictability.")
        if quality.repeated_patterns:
            reasons.append("Repeated patterns detected – lowers entropy.")
        if quality.sequential_patterns:
            reasons.append("Sequential patterns detected – predictable structure.")
        if quality.character_diversity > 0:
            reasons.append(f"Character diversity: {quality.character_diversity:.0%} of classes present.")
        return reasons

    @classmethod
    def explain(
        cls,
        fingerprint: SecretFingerprint,
        encoding: EncodingAnalysis,
        entropy: EntropyAnalysis,
        metadata: MetadataAnalysis,
        leakage: LeakageAnalysis,
        validation: ValidationAnalysis,
        quality: QualityAnalysis,
    ) -> Explanation:
        reasons: List[str] = []
        reasons.extend(cls._explain_fingerprint(fingerprint))
        reasons.extend(cls._explain_encoding(encoding))
        reasons.extend(cls._explain_entropy(entropy))
        reasons.extend(cls._explain_metadata(metadata))
        reasons.extend(cls._explain_leakage(leakage))
        reasons.extend(cls._explain_validation(validation))
        reasons.extend(cls._explain_quality(quality))
        return Explanation(reasons=reasons)