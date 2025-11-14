from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from reservations.models import Reservation
from units.models import LockDevice, Unit
from .models import AccessGrant


class AccessGrantTests(TestCase):
    def setUp(self):
        self.lock = LockDevice.objects.create(
            name="الباب الرئيسي",
            hardware_id="LOCK-XYZ",
            status=LockDevice.Status.ONLINE,
        )
        self.unit = Unit.objects.create(
            name="شقة 201",
            slug="apt-201",
            lock_device=self.lock,
        )
        self.reservation = Reservation.objects.create(
            unit=self.unit,
            guest_full_name="ضيف",
            guest_email="guest@example.com",
            check_in=timezone.now() - timedelta(hours=1),
            check_out=timezone.now() + timedelta(days=1),
        )

    def test_is_active_property(self):
        grant = AccessGrant.objects.create(
            reservation=self.reservation,
            lock_device=self.lock,
            valid_from=self.reservation.check_in,
            valid_until=self.reservation.check_out,
            status=AccessGrant.Status.ACTIVE,
        )
        self.assertTrue(grant.is_active)

    def test_mark_error(self):
        grant = AccessGrant.objects.create(
            reservation=self.reservation,
            lock_device=self.lock,
            valid_from=self.reservation.check_in,
            valid_until=self.reservation.check_out,
        )
        grant.mark_error("Network error")
        grant.refresh_from_db()
        self.assertEqual(grant.status, AccessGrant.Status.ERROR)
        self.assertEqual(grant.error_message, "Network error")
