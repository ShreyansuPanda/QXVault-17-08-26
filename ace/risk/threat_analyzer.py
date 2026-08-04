"""Threat analysis component.

Produces a :class:`ace.risk.models.ThreatProfile` based on simple deterministic
rules derived from the execution context.
"""

from __future__ import annotations

from typing import List

from ace.models import ExecutionContext
from ace.risk.models import ThreatProfile

__all__: list[str] = ["ThreatAnalyzer"]


class ThreatAnalyzer:
    """Analyze environmental threats for a secret.

    The analysis inspects ``ExecutionContext.metadata`` and ``Secret.labels``
    for known keys and maps them to a set of threat tags.
    """

    def analyze(self, context: ExecutionContext) -> ThreatProfile:
        """Return a deterministic ``ThreatProfile``.

        Args:
            context: The current ``ExecutionContext``.
        Returns:
            ThreatProfile with a list of identified threat tags and a brief
            description.
        """
        tags: List[str] = []
        # Environment tag from metadata
        env = getattr(context.metadata, "environment", None)
        if env:
            tags.append(env.lower())
        # Labels may expose additional context
        if context.secret.labels:
            for key, value in context.secret.labels.items():
                if isinstance(value, str):
                    tags.append(value.lower())
        # Deduplicate while preserving order
        seen = set()
        unique_tags = [t for t in tags if not (t in seen or seen.add(t))]
        description = f"Identified threats based on environment and labels: {', '.join(unique_tags)}"
        return ThreatProfile(tags=unique_tags, description=description)
