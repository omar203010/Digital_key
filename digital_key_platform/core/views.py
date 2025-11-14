import base64
import json
import time
import uuid

from django.conf import settings
from django.http import HttpResponse

from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account


def generate_final_pass(request):
    try:
        creds = service_account.Credentials.from_service_account_file(
            settings.GOOGLE_SERVICE_ACCOUNT_FILE,
            scopes=["https://www.googleapis.com/auth/wallet_object.issuer"],
        )
        authed_session = AuthorizedSession(creds)
        class_id = f"{settings.GOOGLE_ISSUER_ID}.DigitalKeyClass_v2"  # <--- التغيير هنا
        object_id = f"{settings.GOOGLE_ISSUER_ID}.FINAL-V2-TEST-OBJECT"  # <--- تغيير اسم الكائن أيضاً

        pass_object_data = {
            "id": object_id,
            "classId": class_id,
            "state": "ACTIVE",
            "textModulesData": [
                {"header": "Guest Name", "body": "Final Test Customer", "id": "guest_name"},
                {"header": "Apartment", "body": "Apartment 101", "id": "apartment_name"},
                {"header": "Check-out", "body": "2025-12-31", "id": "checkout"},
            ],
            "barcode": {"type": "TEXT_ONLY", "value": f"BOOKING_FINAL_{uuid.uuid4()}"},
        }

        response = authed_session.get(
            f"https://walletobjects.googleapis.com/walletobjects/v1/eventTicketObject/{object_id}"
        )
        if response.status_code == 200:
            authed_session.put(
                f"https://walletobjects.googleapis.com/walletobjects/v1/eventTicketObject/{object_id}",
                json=pass_object_data,
            )
        else:
            authed_session.post(
                "https://walletobjects.googleapis.com/walletobjects/v1/eventTicketObject",
                json=pass_object_data,
            )

        payload = {
            "iss": creds.service_account_email,
            "aud": "google",
            "typ": "savetowallet",
            "iat": int(time.time()),
            "origins": ["https://pay.google.com"],  # <--- التعديل الوحيد هنا
            "payload": {
                "eventTicketObjects": [
                    {"id": object_id, "classId": class_id}
                ]
            },
        }

        signature = creds.signer.sign(json.dumps(payload).encode("utf-8"))

        header = {"alg": "RS256", "typ": "JWT"}
        jwt_parts = [
            base64.urlsafe_b64encode(json.dumps(header).encode("utf-8")).rstrip(b"="),
            base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).rstrip(b"="),
            base64.urlsafe_b64encode(signature).rstrip(b"="),
        ]
        token = b".".join(jwt_parts).decode("utf-8")

        wallet_link = f"https://pay.google.com/gp/v/save/{token}"

        html_response = f"""
        <html><body>
            <h1>The Real Final Pass Link</h1>
            <p>My apologies for the previous errors. This is the correct implementation.</p>
            <a href="{wallet_link}"><img src="https://storage.googleapis.com/wallet-lab-tools-codelab-artifacts-public/google-wallet-button.svg"></a>
        </body></html>
        """
        return HttpResponse(html_response)

    except Exception as exc:  # pragma: no cover - debugging helper
        import traceback

        traceback.print_exc()
        return HttpResponse(
            "<h1>An Exception Occurred</h1>"
            f"<p>{exc}</p>"
        )

