from __future__ import annotations

import io
import json
import logging
import time
import zipfile
from dataclasses import dataclass
from typing import Dict, Optional

from django.conf import settings
from django.core.files.base import ContentFile

from reservations.models import Reservation
from .models import WalletPass

try:
    from google.auth import jwt as google_jwt
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
except ImportError:  # pragma: no cover - optional dependency
    google_jwt = None
    AuthorizedSession = None
    service_account = None

logger = logging.getLogger(__name__)


@dataclass
class PassGenerationResult:
    filename: str
    content: ContentFile


class DigitalWalletPassBuilder:
    """
    Lightweight `.pkpass` generator intended for development and testing.

    Production deployments should integrate مع PassKit الحقيقي.
    """

    def build(self, wallet_pass: WalletPass) -> PassGenerationResult:
        reservation: Reservation = wallet_pass.grant.reservation
        payload: Dict = {
            "formatVersion": 1,
            "passTypeIdentifier": "pass.digital-key.platform",
            "serialNumber": wallet_pass.serial_number,
            "teamIdentifier": "DIGITALKEY",
            "organizationName": "Digital Key Platform",
            "description": f"Access for {reservation.unit.name}",
            "logoText": "Digital Key",
            "foregroundColor": "rgb(255,255,255)",
            "backgroundColor": "rgb(0,122,255)",
            "labelColor": "rgb(255,255,255)",
            "generic": {
                "primaryFields": [
                    {
                        "label": "الوحدة",
                        "value": reservation.unit.name,
                    }
                ],
                "secondaryFields": [
                    {
                        "label": "تاريخ المغادرة",
                        "value": reservation.check_out.strftime("%Y-%m-%d %H:%M"),
                    }
                ],
                "auxiliaryFields": [
                    {
                        "label": "الضيف",
                        "value": reservation.guest_full_name,
                    }
                ],
                "backFields": [
                    {
                        "label": "تعليمات الدخول",
                        "value": reservation.access_instructions
                        or "استخدم هاتفك لفتح الباب عبر NFC.",
                    }
                ],
            },
            "barcodes": [
                {
                    "format": "PKBarcodeFormatQR",
                    "message": reservation.reference_code,
                    "messageEncoding": "iso-8859-1",
                }
            ],
        }

        content = self._build_zip(payload)
        filename = f"{wallet_pass.serial_number}.pkpass"
        return PassGenerationResult(
            filename=filename,
            content=ContentFile(content.getvalue(), name=filename),
        )

    def _build_zip(self, payload: Dict) -> io.BytesIO:
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("pass.json", json.dumps(payload, ensure_ascii=False))
            zf.writestr("manifest.json", json.dumps({}))
            if settings.STATIC_ROOT:
                # Placeholder for asset inclusion. Teams يمكنها إضافة الأصول لاحقاً.
                pass
        buffer.seek(0)
        return buffer


class GoogleWalletService:
    """
    Minimal helper around Google Wallet Objects API to generate "Save to Wallet"
    links. In بيئة التطوير يتم تقديم رابط محاكٍ إن تعذّر الاتصال بالخدمة.
    """

    BASE_API_URL = "https://walletobjects.googleapis.com/walletobjects/v1"
    CLASS_SUFFIX = "DigitalKeyClass_v1"

    def __init__(self) -> None:
        self.issuer_id: str = settings.GOOGLE_ISSUER_ID or ""
        self.class_id: str = (
            f"{self.issuer_id}.{self.CLASS_SUFFIX}" if self.issuer_id else ""
        )
        self.service_account_path = getattr(
            settings, "GOOGLE_SERVICE_ACCOUNT_FILE", None
        )
        self.enabled = (
            bool(self.issuer_id)
            and self.service_account_path
            and self.service_account_path.exists()
            and service_account is not None
            and AuthorizedSession is not None
            and google_jwt is not None
        )

        self.credentials = None
        self.session = None
        if self.enabled:
            try:
                self.credentials = service_account.Credentials.from_service_account_file(
                    str(self.service_account_path),
                    scopes=["https://www.googleapis.com/auth/wallet_object.issuer"],
                )
                self.session = AuthorizedSession(self.credentials)
            except Exception as exc:  # pragma: no cover - credential errors
                logger.warning("Failed to initialise Google Wallet client: %s", exc)
                self.enabled = False

    def generate_save_url(self, wallet_pass: WalletPass) -> str:
        if not self.enabled:
            return self._simulated_url(wallet_pass)

        try:
            object_id = self._ensure_object(wallet_pass)
            if not object_id:
                return self._simulated_url(wallet_pass)
            token = self._build_save_token(object_id)
            return f"https://pay.google.com/gp/v/save/{token}"
        except Exception as exc:  # pragma: no cover - network errors
            logger.error("Google Wallet integration failed: %s", exc)
            return self._simulated_url(wallet_pass)

    # ------------------------------------------------------------------ helpers
    def _object_id(self, wallet_pass: WalletPass) -> str:
        return f"{self.issuer_id}.{wallet_pass.serial_number}"

    def _ensure_object(self, wallet_pass: WalletPass) -> Optional[str]:
        if not self.session:
            return None

        object_id = self._object_id(wallet_pass)
        get_url = f"{self.BASE_API_URL}/eventTicketObject/{object_id}"
        response = self.session.get(get_url)
        if response.status_code == 200:
            return object_id

        payload = self._build_object_payload(wallet_pass, object_id)
        create_url = f"{self.BASE_API_URL}/eventTicketObject"
        response = self.session.post(create_url, json=payload)

        if response.status_code in (200, 201):
            return object_id

        logger.error(
            "Unable to create Google Wallet object %s (status %s): %s",
            object_id,
            response.status_code,
            response.text,
        )
        return None

    def _build_object_payload(
        self, wallet_pass: WalletPass, object_id: str
    ) -> Dict[str, object]:
        reservation = wallet_pass.grant.reservation
        return {
            "id": object_id,
            "classId": self.class_id,
            "state": "ACTIVE",
            "barcode": {
                "type": "QR_CODE",
                "value": wallet_pass.serial_number,
                "alternateText": reservation.reference_code,
            },
            "textModulesData": [
                {
                    "header": "Guest Name",
                    "body": reservation.guest_full_name,
                    "id": "guest_name",
                },
                {
                    "header": "Apartment",
                    "body": reservation.unit.name,
                    "id": "apartment_name",
                },
                {
                    "header": "Check-out",
                    "body": reservation.check_out.strftime("%Y-%m-%d %H:%M"),
                    "id": "checkout",
                },
            ],
            "validTimeInterval": {
                "start": {"dateTime": reservation.check_in.isoformat()},
                "end": {"dateTime": reservation.check_out.isoformat()},
            },
        }

    def _build_save_token(self, object_id: str) -> str:
        issued_at = int(time.time())
        payload = {
            "iss": self.credentials.service_account_email,
            "aud": "google",
            "typ": "savetowallet",
            "iat": issued_at,
            "exp": issued_at + 3600,
            "payload": {"eventTicketObjects": [{"id": object_id}]},
        }
        token = google_jwt.encode(self.credentials._signer, payload)
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        return token

    def _simulated_url(self, wallet_pass: WalletPass) -> str:
        return (
            f"https://pay.google.com/gp/v/save/simulated-{wallet_pass.serial_number}"
        )
