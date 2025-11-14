from django.urls import path

from .views import (
    LockDeviceCreateView,
    LockDeviceListView,
    LockDeviceUpdateView,
    UnitCreateView,
    UnitListView,
    UnitUpdateView,
)

app_name = "units"

urlpatterns = [
    path("", UnitListView.as_view(), name="list"),
    path("create/", UnitCreateView.as_view(), name="create"),
    path("<slug:slug>/edit/", UnitUpdateView.as_view(), name="edit"),
    path("locks/", LockDeviceListView.as_view(), name="locks"),
    path("locks/create/", LockDeviceCreateView.as_view(), name="lock-create"),
    path("locks/<uuid:pk>/edit/", LockDeviceUpdateView.as_view(), name="lock-edit"),
]


