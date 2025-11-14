from django.urls import path

from .views import AccessEventListView, AccessGrantListView

app_name = "access"

urlpatterns = [
    path("grants/", AccessGrantListView.as_view(), name="grants"),
    path("events/", AccessEventListView.as_view(), name="events"),
]


