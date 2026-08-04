"""Context Builder orchestrator.

Transforms a raw :class:`ace.models.Secret` and an :class:`ace.models.request.Operation`
into a fully populated :class:`ace.models.ExecutionContext`.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from ace.models import (
    ExecutionContext,
    Request,
    Secret,
    SecretMetadata,
    PipelineStage,
    ProcessingState,
    Operation,
)

# Component imports
from ace.context.validator import Validator
from ace.context.normalizer import Normalizer
from ace.context.metadata_extractor import MetadataExtractor
from ace.context.type_detector import TypeDetector

__all__: list[str] = ["ContextBuilder"]


class ContextBuilder:
    """Orchestrates the context‑building pipeline.

    The builder validates, normalizes, extracts metadata, detects the secret type,
    and finally assembles a :class:`ExecutionContext`.
    """

    def __init__(self) -> None:
        self._validator = Validator()
        self._normalizer = Normalizer()
        self._metadata_extractor = MetadataExtractor()
        self._type_detector = TypeDetector()

    def build(self, secret: Secret, operation: Operation) -> ExecutionContext:
        """Validate, normalize, enrich and construct an ``ExecutionContext``.

        Args:
            secret: The raw secret supplied by the caller.
            operation: The requested operation (e.g. ENCRYPT).

        Returns:
            A fully populated ``ExecutionContext`` ready for the pipeline.
        """
        # Validation – may raise ``ValidationError``.
        self._validator.validate(secret)
        # Normalization – returns a new ``Secret`` instance.
        normalized_secret = self._normalizer.normalize(secret)
        # Metadata extraction.
        metadata = self._metadata_extractor.extract(normalized_secret)
        # Type detection – currently a thin wrapper.
        _ = self._type_detector.detect(normalized_secret)
        # Build request.
        now = datetime.now(timezone.utc)
        request = Request(
            request_id=str(uuid.uuid4()),
            operation=operation,
            timestamp=now,
            user_id="system",
            project_id="system",
            correlation_id=str(uuid.uuid4()),
        )
        # Assemble ExecutionContext.
        context = ExecutionContext(
            request=request,
            secret=normalized_secret,
            metadata=metadata,
            context_id=str(uuid.uuid4()),
            pipeline_stage=PipelineStage.INGESTION,
            processing_state=ProcessingState.PENDING,
            start_time=now,
            end_time=None,
        )
        return context
