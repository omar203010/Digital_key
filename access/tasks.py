from __future__ import annotations

from celery import shared_task
from django.db import transaction

from reservations.models import Reservation
from wallets.models import WalletPass
from wallets.tasks import generate_wallet_pass

from .models import AccessGrant
from .services import SmartLockClient, SmartLockError


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def provision_access_grant(self, grant_id: str):
    grant = AccessGrant.objects.select_related(
        "reservation",
        "reservation__unit",
        "lock_device",
    ).get(pk=grant_id)
    client = SmartLockClient()
    try:
        response = client.create_credential(grant)
    except SmartLockError as exc:
        grant.mark_error(str(exc))
        raise self.retry(exc=exc)

    with transaction.atomic():
        grant.external_credential_id = response.credential_id
        grant.provisioning_payload = response.payload
        grant.mark_active()
        Reservation.objects.filter(pk=grant.reservation.pk).update(is_key_active=True)

        for platform in WalletPass.Platform.values:
            wallet_pass, _ = WalletPass.objects.get_or_create(
                grant=grant,
                platform=platform,
                defaults={
                    "expires_at": grant.valid_until,
                    "delivery_method": grant.reservation.key_delivery_method,
                },
            )
            if not wallet_pass.file:
                generate_wallet_pass.delay(str(wallet_pass.pk))


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def revoke_access_grant(self, grant_id: str):
    grant = AccessGrant.objects.get(pk=grant_id)
    client = SmartLockClient()
    try:
        client.revoke_credential(grant)
    except SmartLockError as exc:
        raise self.retry(exc=exc)
    grant.mark_revoked()


