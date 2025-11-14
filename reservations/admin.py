from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "reference_code",
        "guest_full_name",
        "unit",
        "check_in",
        "check_out",
        "status",
        "is_key_active",
    )
    list_filter = ("status", "key_delivery_method", "unit")
    search_fields = (
        "reference_code",
        "guest_full_name",
        "guest_email",
        "guest_phone",
    )
    ordering = ("-check_in",)
    readonly_fields = ("created_at", "updated_at")
