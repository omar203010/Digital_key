from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .views import (
    AccessEventViewSet,
    AccessGrantViewSet,
    LockDeviceViewSet,
    ReservationViewSet,
    UnitViewSet,
    WalletPassViewSet,
)

router = DefaultRouter()
router.register("units", UnitViewSet)
router.register("locks", LockDeviceViewSet)
router.register("reservations", ReservationViewSet, basename="reservation")
router.register("access-grants", AccessGrantViewSet)
router.register("access-events", AccessEventViewSet, basename="access-event")
router.register("wallet-passes", WalletPassViewSet, basename="wallet-pass")

urlpatterns = [
    path("auth/token/", obtain_auth_token, name="api-token"),
    path("", include(router.urls)),
]


