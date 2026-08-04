"""REST API client for QxVault dashboard.

All HTTP communication with the backend goes through this thin wrapper. It
uses ``requests`` with a shared ``Session`` to benefit from connection pooling.
Each method returns strongly‑typed model objects defined in ``dashboard.models``.
"""

from __future__ import annotations

import json
import logging
from typing import List, Optional, Dict

import requests
from requests import Session, HTTPError, RequestException

from dashboard.models.secret import Secret
from dashboard.models.responses import ApiResponse

LOGGER = logging.getLogger(__name__)


class ApiError(Exception):
    """Raised when the API returns a non‑2xx status or a network problem occurs.
    """

    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class APIClient:
    """Encapsulates all interactions with the QxVault backend.

    The base URL defaults to ``http://localhost:8000`` – adjust via the
    ``BASE_URL`` environment variable if the server runs elsewhere.
    """

    def __init__(self, base_url: str = "http://localhost:8000") -> None:
        self.base_url = base_url.rstrip('/')
        self.session: Session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        # Reasonable timeout for all calls (seconds)
        self.timeout: int = 15

    # ------------------------------------------------------------------
    # Helper methods
    # ------------------------------------------------------------------
    def _handle_response(self, response: requests.Response) -> dict:
        try:
            response.raise_for_status()
        except HTTPError as http_err:
            # Try to extract error message from JSON payload
            try:
                error_detail = response.json().get("message", response.text)
            except Exception:
                error_detail = response.text
            raise ApiError(str(error_detail), status_code=response.status_code) from http_err
        try:
            return response.json()
        except json.JSONDecodeError as json_err:
            raise ApiError("Invalid JSON response from server.") from json_err

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------
    def create_secret(
        self,
        identifier: str,
        name: str,
        value: str,
        secret_type: str,
        tags: Optional[Dict[str, str]] = None,
    ) -> ApiResponse[Secret]:
        """Create a new secret via ``POST /api/v1/vault/secrets``.
        """
        payload = {
            "identifier": identifier,
            "name": name,
            "value": value,
            "secret_type": secret_type,
            "labels": tags or {},
        }
        try:
            resp = self.session.post(
                f"{self.base_url}/api/v1/vault/secrets",
                json=payload,
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            secret = Secret.from_dict(data["data"]) if "data" in data else None
            return ApiResponse(message=data.get("message", ""), data=secret)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc

    def list_secrets(self) -> ApiResponse[List[Secret]]:
        """Retrieve all stored secrets.
        """
        try:
            resp = self.session.get(
                f"{self.base_url}/api/v1/vault/secrets",
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            # Backend wraps list in SecretListResponse under "secrets"
            secret_items = data.get("data", {}).get("secrets", [])
            secrets = [Secret.from_dict(item) for item in secret_items]
            return ApiResponse(message=data.get("message", ""), data=secrets)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc

    def retrieve_secret(self, secret_id: str) -> ApiResponse[Secret]:
        """Fetch a single secret by its identifier.
        """
        try:
            resp = self.session.get(
                f"{self.base_url}/api/v1/vault/secrets/{secret_id}",
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            secret = Secret.from_dict(data["data"]) if "data" in data else None
            return ApiResponse(message=data.get("message", ""), data=secret)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc

    def update_secret(
        self,
        secret_id: str,
        value: str,
        name: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ) -> ApiResponse[Secret]:
        """Update an existing secret via ``PUT``.
        """
        payload: dict = {"value": value}
        if name is not None:
            payload["name"] = name
        if tags is not None:
            payload["labels"] = tags
        try:
            resp = self.session.put(
                f"{self.base_url}/api/v1/vault/secrets/{secret_id}",
                json=payload,
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            secret = Secret.from_dict(data["data"]) if "data" in data else None
            return ApiResponse(message=data.get("message", ""), data=secret)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc

    def delete_secret(self, secret_id: str) -> ApiResponse[None]:
        """Delete a secret via ``DELETE``.
        """
        try:
            resp = self.session.delete(
                f"{self.base_url}/api/v1/vault/secrets/{secret_id}",
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            return ApiResponse(message=data.get("message", ""), data=None)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc

    def reveal_secret(self, secret_id: str) -> ApiResponse[dict]:
        """Reveal the plaintext of a secret via ``GET /reveal``.
        Returns a dict with keys: secret_id, name, plaintext.
        """
        try:
            resp = self.session.get(
                f"{self.base_url}/api/v1/vault/secrets/{secret_id}/reveal",
                timeout=self.timeout,
            )
            data = self._handle_response(resp)
            # data['data'] contains the revealed fields
            revealed = data.get("data", {})
            return ApiResponse(message=data.get("message", ""), data=revealed)
        except RequestException as exc:
            raise ApiError(str(exc)) from exc
