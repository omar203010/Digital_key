from django.contrib import admin

from .models import WalletPass


@admin.register(WalletPass)
class WalletPassAdmin(admin.ModelAdmin):
    list_display = (
        "grant",
        "platform",
        "serial_number",
        "expires_at",
        "delivered_at",
    )
    list_filter = ("platform", "delivery_method")
    search_fields = (
        "serial_number",
        "grant__reservation__reference_code",
    )
    readonly_fields = ("created_at", "updated_at", "serial_number", "download_token")
