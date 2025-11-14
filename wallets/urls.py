from django.urls import path

from .views import WalletPassDetailView, WalletPassLandingView, WalletPassListView

app_name = "wallets"

urlpatterns = [
    path("", WalletPassListView.as_view(), name="list"),
    path("<uuid:pk>/", WalletPassDetailView.as_view(), name="detail"),
    path("download/<str:token>/", WalletPassLandingView.as_view(), name="download"),
]

