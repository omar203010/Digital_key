from datetime import timedelta

from django.core.files.base import ContentFile
from django.test import TestCase
from django.utils import timezone

from access.models import AccessGrant
from reservations.models import Reservation
from units.models import LockDevice, Unit
from .models import WalletPass
from .services import DigitalWalletPassBuilder


class WalletPassBuilderTests(TestCase):
    def setUp(self):
        self.lock = LockDevice.objects.create(
            name="Lock",
            hardware_id="LOCK-123",
        )
        self.unit = Unit.objects.create(
            name="Unit 1",
            slug="unit-1",
            lock_device=self.lock,
        )
        self.reservation = Reservation.objects.create(
            unit=self.unit,
            guest_full_name="Tester",
            guest_email="guest@example.com",
            check_in=timezone.now(),
            check_out=timezone.now() + timedelta(days=2),
        )
        self.grant = AccessGrant.objects.create(
            reservation=self.reservation,
            lock_device=self.lock,
            valid_from=self.reservation.check_in,
            valid_until=self.reservation.check_out,
            status=AccessGrant.Status.ACTIVE,
        )
        self.wallet_pass = WalletPass.objects.create(
            grant=self.grant,
            platform=WalletPass.Platform.APPLE,
            expires_at=self.reservation.check_out,
        )

    def test_builder_creates_zip(self):
        builder = DigitalWalletPassBuilder()
        result = builder.build(self.wallet_pass)
        self.assertIsInstance(result.content, ContentFile)
        self.assertTrue(result.filename.endswith(".pkpass"))
