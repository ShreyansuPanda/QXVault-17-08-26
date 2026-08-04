"""Utility helpers for consistent API responses.
"""

from __future__ import annotations

from .schemas import SuccessResponse, ErrorResponse

__all__: list[str] = ["make_success", "make_error"]


def make_success(message: str, data: any = None):
    return SuccessResponse(message=message, data=data)


def make_error(message: str, data: any = None):
    return ErrorResponse(message=message, data=data)
