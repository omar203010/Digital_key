from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from units.models import LockDevice, Unit
from .models import Reservation


class ReservationModelTests(TestCase):
    def setUp(self):
        self.lock = LockDevice.objects.create(
            name="Test Lock",
            hardware_id="LOCK-001",
        )
        self.unit = Unit.objects.create(
            name="شقة 101",
            slug="apartment-101",
            capacity=2,
            lock_device=self.lock,
        )

    def test_reference_code_generated(self):
        reservation = Reservation.objects.create(
            unit=self.unit,
            guest_full_name="ضيف تجريبي",
            guest_email="guest@example.com",
            guest_phone="0500000000",
            check_in=timezone.now(),
            check_out=timezone.now() + timedelta(days=2),
        )
        self.assertTrue(reservation.reference_code)
        self.assertEqual(len(reservation.reference_code), 8)

    def test_validation_fails_if_checkout_before_checkin(self):
        reservation = Reservation(
            unit=self.unit,
            guest_full_name="ضيف",
            guest_email="guest@example.com",
            check_in=timezone.now(),
            check_out=timezone.now() - timedelta(days=1),
        )
        with self.assertRaises(Exception):
            reservation.full_clean()
