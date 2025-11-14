from __future__ import annotations

from django.conf import settings
from django.core.management.base import BaseCommand

from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession


class Command(BaseCommand):
    help = "Creates a new Google Wallet Pass Class for the Digital Key project."

    def handle(self, *args, **options):
        self.stdout.write("Starting to create Google Wallet Class...")

        if not settings.GOOGLE_SERVICE_ACCOUNT_FILE.exists():
            self.stderr.write(
                f"Service account file not found at {settings.GOOGLE_SERVICE_ACCOUNT_FILE}"
            )
            return

        if not settings.GOOGLE_ISSUER_ID:
            self.stderr.write(
                "GOOGLE_ISSUER_ID is not set. Please define it in your environment."
            )
            return

        class_suffix = "DigitalKeyClass_v2"
        class_id = f"{settings.GOOGLE_ISSUER_ID}.{class_suffix}"

        wallet_class = {
            "id": class_id,
            "issuerName": "Digital Key Project",
            "reviewStatus": "UNDER_REVIEW",
            "eventName": {
                "defaultValue": {
                    "language": "en-US",
                    "value": "Apartment Digital Key",
                }
            },
            "logo": {
                "sourceUri": {
                    "uri": "https://i.imgur.com/2s08V5t.png",
                },
                "contentDescription": {
                    "defaultValue": {
                        "language": "en-US",
                        "value": "Logo",
                    }
                },
            },
            "hexBackgroundColor": "#003366",
            "textModulesData": [
                {"header": "Guest Name", "body": "Guest Name", "id": "guest_name"},
                {"header": "Apartment", "body": "Apartment", "id": "apartment_name"},
                {"header": "Check-out", "body": "Check-out", "id": "checkout"},
            ],
        }

        try:
            creds = service_account.Credentials.from_service_account_file(
                str(settings.GOOGLE_SERVICE_ACCOUNT_FILE),
                scopes=["https://www.googleapis.com/auth/wallet_object.issuer"],
            )

            authed_session = AuthorizedSession(creds)

            response = authed_session.get(
                f"https://walletobjects.googleapis.com/walletobjects/v1/eventTicketClass/{class_id}"
            )

            if response.status_code == 200:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Class '{class_id}' already exists. No action needed."
                    )
                )
                return

            response = authed_session.post(
                "https://walletobjects.googleapis.com/walletobjects/v1/eventTicketClass",
                json=wallet_class,
            )

            if response.status_code == 201:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Successfully created class: {response.json().get('id')}"
                    )
                )
            else:
                self.stderr.write(
                    f"Error creating class. Status: {response.status_code}"
                )
                self.stderr.write(response.text)

        except Exception as exc:  # pragma: no cover - network errors
            self.stderr.write(f"An error occurred: {exc}")

