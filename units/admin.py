from django.contrib import admin

from .models import LockDevice, Unit


@admin.register(LockDevice)
class LockDeviceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "hardware_id",
        "status",
        "is_active",
        "battery_level",
        "last_heartbeat_at",
    )
    list_filter = ("status", "is_active")
    search_fields = ("name", "hardware_id", "manufacturer", "model")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "capacity",
        "nightly_rate",
        "lock_device",
        "is_active",
    )
    list_filter = ("is_active", "city", "state")
    search_fields = ("name", "slug", "address_line_1", "address_line_2")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
