from django.db.models import Prefetch
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from access.models import AccessEvent, AccessGrant
from access.tasks import provision_access_grant, revoke_access_grant
from reservations.models import Reservation
from units.models import LockDevice, Unit
from wallets.models import WalletPass

from .permissions import HasSmartLockAPIKey, IsAdminOrReadOnly
from .serializers import (
    AccessEventSerializer,
    AccessGrantSerializer,
    LockDeviceSerializer,
    ReservationSerializer,
    UnitSerializer,
    WalletPassSerializer,
)


class UnitViewSet(viewsets.ModelViewSet):
    queryset = Unit.objects.select_related("lock_device").all()
    serializer_class = UnitSerializer
    permission_classes = [IsAdminOrReadOnly]


class LockDeviceViewSet(viewsets.ModelViewSet):
    queryset = LockDevice.objects.all()
    serializer_class = LockDeviceSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[HasSmartLockAPIKey],
        url_path="status",
    )
    def update_status(self, request, pk=None):
        lock = self.get_object()
        status_value = request.data.get("status")
        battery_level = request.data.get("battery_level")
        if status_value:
            lock.status = status_value
        if battery_level is not None:
            lock.battery_level = battery_level
        lock.save(update_fields=["status", "battery_level", "updated_at"])
        return Response({"detail": "Status updated."})


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.select_related("unit", "unit__lock_device").all()
    serializer_class = ReservationSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "reference_code"

    @action(
        detail=True,
        methods=["post"],
        url_path="status",
        permission_classes=[IsAuthenticated],
    )
    def update_status(self, request, reference_code=None):
        reservation = self.get_object()
        status_value = request.data.get("status")
        if status_value not in Reservation.Status.values:
            return Response(
                {"detail": "Invalid status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reservation.status = status_value
        reservation.save(update_fields=["status", "updated_at"])
        return Response({"detail": "Status updated."})

    @action(
        detail=True,
        methods=["get"],
        url_path="passes",
        permission_classes=[IsAuthenticated],
    )
    def list_passes(self, request, reference_code=None):
        reservation = self.get_object()
        qs = reservation.access_grants.prefetch_related(
            Prefetch("wallet_passes", queryset=WalletPass.objects.all())
        )
        payload = []
        for grant in qs:
            for wallet_pass in grant.wallet_passes.all():
                payload.append(WalletPassSerializer(wallet_pass).data)
        return Response(payload)


class AccessGrantViewSet(viewsets.ModelViewSet):
    queryset = AccessGrant.objects.select_related(
        "reservation",
        "reservation__unit",
        "lock_device",
    ).all()
    serializer_class = AccessGrantSerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_create(self, serializer):
        grant = serializer.save()
        provision_access_grant.delay(str(grant.pk))

    def perform_destroy(self, instance):
        revoke_access_grant.delay(str(instance.pk))
        return super().perform_destroy(instance)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[HasSmartLockAPIKey],
        url_path="sync",
    )
    def sync_status(self, request, pk=None):
        grant = self.get_object()
        status_value = request.data.get("status")
        if status_value and status_value in AccessGrant.Status.values:
            grant.status = status_value
        error_message = request.data.get("error_message")
        if error_message:
            grant.error_message = error_message
        grant.last_synced_at = timezone.now()
        grant.save(
            update_fields=["status", "error_message", "last_synced_at", "updated_at"]
        )
        return Response({"detail": "Grant sync updated."})


class AccessEventViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = AccessEvent.objects.select_related(
        "lock_device",
        "grant",
        "grant__reservation",
        "grant__reservation__unit",
    ).all()
    serializer_class = AccessEventSerializer

    def get_permissions(self):
        if self.action == "create":
            permission_classes = [HasSmartLockAPIKey]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]


class WalletPassViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = WalletPass.objects.select_related(
        "grant",
        "grant__reservation",
        "grant__reservation__unit",
    )
    serializer_class = WalletPassSerializer
    permission_classes = [IsAuthenticated]
