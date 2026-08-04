"""API route definitions.

All routes delegate to controller functions and declare response models.
"""

from __future__ import annotations

from fastapi import APIRouter

from .controllers import (
    create_secret,
    list_secrets,
    get_secret,
    update_secret,
    delete_secret,
    reveal_secret,
)
from .schemas import SuccessResponse

router = APIRouter(prefix="/api/v1/vault", tags=["vault"])

router.post("/secrets", response_model=SuccessResponse)(create_secret)
router.get("/secrets", response_model=SuccessResponse)(list_secrets)
router.get("/secrets/{secret_id}", response_model=SuccessResponse)(get_secret)
router.put("/secrets/{secret_id}", response_model=SuccessResponse)(update_secret)
router.delete("/secrets/{secret_id}", response_model=SuccessResponse)(delete_secret)
router.get("/secrets/{secret_id}/reveal", response_model=SuccessResponse)(reveal_secret)
