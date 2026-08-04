"""AdaptiveCryptographyEngine – public entry point for ACE.

The engine is the only class that external applications interact with.  It
creates a :class:`ace.gateway.ACEGateway` and coordinates the high‑level flow:

1. Build a :class:`ace.models.Request` (generated identifiers, timestamps).
2. Assemble an initial :class:`ace.models.ExecutionContext` containing the
   request, the supplied secret, and minimal metadata.
3. Hand the context to the gateway for orchestration.
4. Return the final ``ExecutionContext`` to the caller.

All heavy lifting (risk analysis, policy evaluation, encryption, etc.) is
performed by subsystems that will be implemented in later sprints.
"""

from __future__ import annotations

from ace.gateway import ACEGateway
from ace.models import ExecutionContext, Secret, Operation
from ace.version import VersionInfo, __version__

__all__: list[str] = ["AdaptiveCryptographyEngine"]


class AdaptiveCryptographyEngine:
    """Public façade of the Adaptive Cryptography Engine.

    The engine owns a single ``ACEGateway`` instance and exposes an ``execute``
    method that accepts a raw :class:`ace.models.Secret` and an :class:`ace.models.request.Operation`.
    It delegates to the Context Builder subsystem to create an ``ExecutionContext``
    and then forwards it to the ``ACEGateway``.
    """

    def __init__(self) -> None:
        self.gateway = ACEGateway()
        self.version = __version__
        self.version_info = VersionInfo(major=2, minor=0, patch=0, stage="alpha")

    def execute(self, secret: Secret, operation: Operation) -> ExecutionContext:
        """Build an ``ExecutionContext`` from ``secret`` and ``operation`` and execute the pipeline.

        The heavy lifting of constructing the context is performed by the
        ``ace.context.builder.ContextBuilder`` subsystem.
        """

        from ace.context.builder import ContextBuilder
        builder = ContextBuilder()
        ctx = builder.build(secret, operation)
        return self.gateway.execute(ctx)
