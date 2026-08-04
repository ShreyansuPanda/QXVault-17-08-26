"""Secret classification pipeline stage.

Adds a ``SecretClassification`` object to the ``ExecutionContext``.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage
from ace.classification import classify_secret

__all__: list[str] = ["SecretClassifierStage"]


class SecretClassifierStage:
    """Pipeline stage that classifies a secret and stores the result.
    """

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        # Use the helper to obtain a classification based on secret attributes.
        classification = classify_secret(
            secret_type=getattr(context.secret, "secret_type", ""),
            name=getattr(context.secret, "name", ""),
            labels=getattr(context.secret, "labels", {}),
        )
        # Return a new immutable context with the classification attached.
        return context.model_copy(update={"classification": classification})