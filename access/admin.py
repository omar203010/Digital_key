from django.contrib import admin

from .models import AccessEvent, AccessGrant


@admin.register(AccessGrant)
class AccessGrantAdmin(admin.ModelAdmin):
    list_display = (
        "reservation",
        "lock_device",
        "status",
        "valid_from",
        "valid_until",
        "last_synced_at",
    )
    list_filter = ("status", "lock_device")
    search_fields = (
        "reservation__reference_code",
        "lock_device__hardware_id",
        "external_credential_id",
    )
    readonly_fields = ("created_at", "updated_at", "last_synced_at", "revoked_at")


@admin.register(AccessEvent)
class AccessEventAdmin(admin.ModelAdmin):
    list_display = (
        "lock_device",
        "event_type",
        "occurred_at",
    )
    list_filter = ("event_type", "lock_device")
    search_fields = (
        "lock_device__hardware_id",
        "grant__reservation__reference_code",
    )
    readonly_fields = ("created_at", "updated_at")
