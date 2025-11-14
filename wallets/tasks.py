from __future__ import annotations

from celery import shared_task
from django.urls import reverse

from .models import WalletPass
from .services import DigitalWalletPassBuilder, GoogleWalletService


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def generate_wallet_pass(self, wallet_pass_id: str):
    wallet_pass = WalletPass.objects.select_related(
        "grant",
        "grant__reservation",
        "grant__reservation__unit",
    ).get(pk=wallet_pass_id)

    if wallet_pass.platform == WalletPass.Platform.APPLE:
        builder = DigitalWalletPassBuilder()
        result = builder.build(wallet_pass)
        wallet_pass.file.save(result.filename, result.content, save=False)
        wallet_pass.download_url = reverse(
            "wallets:download", args=[wallet_pass.download_token]
        )
        wallet_pass.save(update_fields=["file", "download_url", "updated_at"])
        return

    if wallet_pass.platform == WalletPass.Platform.GOOGLE:
        service = GoogleWalletService()
        wallet_pass.download_url = service.generate_save_url(wallet_pass)
        if wallet_pass.file:
            wallet_pass.file.delete(save=False)
        wallet_pass.save(update_fields=["download_url", "updated_at"])
        return

    # fallback for أي منصة مستقبلية
    wallet_pass.download_url = reverse(
        "wallets:download", args=[wallet_pass.download_token]
    )
    wallet_pass.save(update_fields=["download_url", "updated_at"])

