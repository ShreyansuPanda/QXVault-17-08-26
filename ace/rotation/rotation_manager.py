"""Standalone RotationManager – pure utility for key‑rotation eligibility.

The manager provides a single static method `should_rotate` that computes whether
 a secret created at ``created_at`` is due for rotation based on a required
 ``rotation_days`` interval.

It performs input validation and raises ``ValueError`` for invalid parameters.
No side‑effects, globals, logging, or external configuration are used – the
class is deterministic and thread‑safe.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional


class RotationManager:
    """Utility class to decide if a key should be rotated.

    The method is deliberately stateless and pure; it can be called from any
    component without requiring instantiation.
    """

    @staticmethod
    def should_rotate(
        created_at: datetime,
        rotation_days: int,
        now: Optional[datetime] = None,
    ) -> bool:
        """Return ``True`` when the key is older than or equal to ``rotation_days``.

        Parameters
        ----------
        created_at: datetime
            Timestamp when the key (or secret) was originally created.
        rotation_days: int
            Positive number of days after which rotation is required.
        now: datetime | None, optional
            Reference time; defaults to ``datetime.utcnow()``.

        Raises
        ------
        ValueError
            * If ``rotation_days`` is not a positive integer.
            * If ``created_at`` is in the future relative to ``now``.
        """
        now = now or datetime.utcnow()

        # Normalise possible timezone awareness – work in UTC for reliable comparison.
        if created_at.tzinfo is not None:
            created_at = created_at.astimezone(timezone.utc).replace(tzinfo=None)
        if now.tzinfo is not None:
            now = now.astimezone(timezone.utc).replace(tzinfo=None)

        if rotation_days <= 0:
            raise ValueError(
                f"Invalid rotation period: rotation_days must be > 0 (got {rotation_days})."
            )
        if created_at > now:
            raise ValueError("The creation timestamp cannot be later than the reference time.")

        elapsed_days = (now - created_at).days
        return elapsed_days >= rotation_days
