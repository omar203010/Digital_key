from django.urls import path

from .views import (
    ReservationCreateView,
    ReservationDetailView,
    ReservationListView,
    ReservationStatusUpdateView,
    ReservationUpdateView,
)

app_name = "reservations"

urlpatterns = [
    path("", ReservationListView.as_view(), name="list"),
    path("create/", ReservationCreateView.as_view(), name="create"),
    path("<str:reference_code>/", ReservationDetailView.as_view(), name="detail"),
    path("<str:reference_code>/edit/", ReservationUpdateView.as_view(), name="edit"),
    path(
        "<str:reference_code>/status/<str:status>/",
        ReservationStatusUpdateView.as_view(),
        name="status-update",
    ),
]


