from rest_framework import serializers

from access.models import AccessEvent, AccessGrant
from reservations.models import Reservation
from units.models import LockDevice, Unit
from wallets.models import WalletPass


class LockDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LockDevice
        fields = [
            "id",
            "name",
            "hardware_id",
            "manufacturer",
            "model",
            "firmware_version",
            "status",
            "is_active",
            "battery_level",
            "last_heartbeat_at",
            "metadata",
        ]
        read_only_fields = [
            "status",
            "battery_level",
            "last_heartbeat_at",
        ]


class UnitSerializer(serializers.ModelSerializer):
    lock_device = LockDeviceSerializer(read_only=True)
    lock_device_id = serializers.UUIDField(
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Unit
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "capacity",
            "nightly_rate",
            "primary_photo_url",
            "default_check_in_time",
            "default_check_out_time",
            "is_active",
            "lock_device",
            "lock_device_id",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "country",
            "postal_code",
        ]
        read_only_fields = ["slug"]

    def update(self, instance, validated_data):
        lock_device_id = validated_data.pop("lock_device_id", None)
        if lock_device_id is not None:
            instance.lock_device_id = lock_device_id
        return super().update(instance, validated_data)

    def create(self, validated_data):
        lock_device_id = validated_data.pop("lock_device_id", None)
        unit = super().create(validated_data)
        if lock_device_id:
            unit.lock_device_id = lock_device_id
            unit.save(update_fields=["lock_device", "updated_at"])
        return unit


class ReservationSerializer(serializers.ModelSerializer):
    unit = UnitSerializer(read_only=True)
    unit_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "reference_code",
            "unit",
            "unit_id",
            "guest_full_name",
            "guest_email",
            "guest_phone",
            "check_in",
            "check_out",
            "status",
            "key_delivery_method",
            "notes",
            "access_instructions",
            "is_key_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "reference_code",
            "is_key_active",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        unit_id = validated_data.pop("unit_id")
        reservation = Reservation.objects.create(unit_id=unit_id, **validated_data)
        return reservation

    def update(self, instance, validated_data):
        unit_id = validated_data.pop("unit_id", None)
        if unit_id:
            instance.unit_id = unit_id
        return super().update(instance, validated_data)


class AccessGrantSerializer(serializers.ModelSerializer):
    reservation = ReservationSerializer(read_only=True)
    reservation_id = serializers.UUIDField(write_only=True)
    lock_device = LockDeviceSerializer(read_only=True)
    lock_device_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = AccessGrant
        fields = [
            "id",
            "reservation",
            "reservation_id",
            "lock_device",
            "lock_device_id",
            "status",
            "valid_from",
            "valid_until",
            "external_credential_id",
            "provisioning_payload",
            "last_synced_at",
            "revoked_at",
            "error_message",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "last_synced_at",
            "revoked_at",
            "error_message",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        reservation_id = validated_data.pop("reservation_id")
        lock_device_id = validated_data.pop("lock_device_id")
        grant = AccessGrant.objects.create(
            reservation_id=reservation_id,
            lock_device_id=lock_device_id,
            **validated_data,
        )
        return grant


class AccessEventSerializer(serializers.ModelSerializer):
    grant = AccessGrantSerializer(read_only=True)
    grant_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = AccessEvent
        fields = [
            "id",
            "grant",
            "grant_id",
            "lock_device",
            "event_type",
            "occurred_at",
            "payload",
            "created_at",
        ]
        read_only_fields = [
            "created_at",
            "lock_device",
        ]

    def create(self, validated_data):
        grant_id = validated_data.pop("grant_id")
        grant = AccessGrant.objects.get(pk=grant_id)
        event = AccessEvent.objects.create(
            grant=grant,
            lock_device=grant.lock_device,
            **validated_data,
        )
        return event


class WalletPassSerializer(serializers.ModelSerializer):
    grant = AccessGrantSerializer(read_only=True)
    grant_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = WalletPass
        fields = [
            "id",
            "grant",
            "grant_id",
            "platform",
            "serial_number",
            "download_token",
            "download_url",
            "expires_at",
            "delivered_at",
            "delivery_method",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "serial_number",
            "download_token",
            "download_url",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        grant_id = validated_data.pop("grant_id")
        wallet_pass = WalletPass.objects.create(grant_id=grant_id, **validated_data)
        return wallet_pass


