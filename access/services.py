from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests
from django.conf import settings

from .models import AccessGrant

logger = logging.getLogger(__name__)


class SmartLockError(Exception):
    """Raised when communication with the smart lock provider fails."""


@dataclass
class ProvisioningResponse:
    credential_id: str
    payload: Dict[str, Any]


class SmartLockClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        session: Optional[requests.Session] = None,
    ):
        resolved_base_url = (base_url or settings.SMART_LOCK_API_BASE_URL or "").strip()
        self.base_url = resolved_base_url.rstrip("/") if resolved_base_url else ""
        self.api_key = (api_key or settings.SMART_LOCK_API_KEY or "").strip()
        self.session = session or requests.Session()
        self.simulated = settings.DEBUG or not (self.base_url and self.api_key)

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _post(self, path: str, json: Dict[str, Any]) -> Dict[str, Any]:
        if not self.base_url:
            logger.info("Smart lock base URL not configured; returning stub response.")
            return {"status": "simulated", "payload": json}
        url = f"{self.base_url}/{path.lstrip('/')}"
        if self.simulated:
            logger.info("Smart lock client running in simulated mode.")
            return {"status": "simulated", "payload": json}

        try:
            response = self.session.post(
                url, json=json, headers=self._headers(), timeout=10
            )
        except requests.RequestException as exc:
            raise SmartLockError("Failed to contact smart lock provider") from exc
        if response.status_code >= 400:
            raise SmartLockError(f"Error from smart lock API: {response.text}")
        return response.json()

    def create_credential(self, grant: AccessGrant) -> ProvisioningResponse:
        payload = {
            "lock_id": grant.lock_device.hardware_id,
            "reservation_reference": grant.reservation.reference_code,
            "valid_from": grant.valid_from.isoformat(),
            "valid_until": grant.valid_until.isoformat(),
        }
        data = self._post("credentials", payload)
        credential_id = data.get("credential_id") or data.get("id") or "simulated"
        return ProvisioningResponse(credential_id=credential_id, payload=data)

    def revoke_credential(self, grant: AccessGrant) -> None:
        if self.simulated:
            logger.info("Simulated revoke for credential %s", grant.external_credential_id)
            return
        if not grant.external_credential_id:
            return
        payload = {"credential_id": grant.external_credential_id}
        self._post("credentials/revoke", payload)

