from django.db import models
from django.utils import timezone

from digital_key_platform.core.models import BaseModel
from reservations.models import Reservation
from units.models import LockDevice


class AccessGrant(BaseModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "مسودة"
        PROVISIONING = "provisioning", "قيد الإصدار"
        ACTIVE = "active", "مفعّلة"
        EXPIRED = "expired", "منتهية"
        REVOKED = "revoked", "ملغاة"
        ERROR = "error", "خطأ"

    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name="access_grants",
        verbose_name="الحجز",
    )
    lock_device = models.ForeignKey(
        LockDevice,
        on_delete=models.PROTECT,
        related_name="access_grants",
        verbose_name="القفل",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name="الحالة",
    )
    valid_from = models.DateTimeField("تاريخ بدء الصلاحية")
    valid_until = models.DateTimeField("تاريخ انتهاء الصلاحية")
    external_credential_id = models.CharField(
        max_length=128,
        blank=True,
        verbose_name="معرّف الصلاحية من المزود",
        help_text="المعرف المعاد من مزود الأقفال لهذه الصلاحية.",
    )
    provisioning_payload = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="بيانات الإصدار",
        help_text="البيانات المرسلة إلى واجهة القفل أثناء إصدار الصلاحية.",
    )
    last_synced_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="آخر مزامنة",
        help_text="وقت آخر محاولة لمزامنة الحالة مع مزود القفل.",
    )
    revoked_at = models.DateTimeField("تاريخ الإلغاء", null=True, blank=True)
    error_message = models.TextField("رسالة الخطأ", blank=True)

    class Meta:
        ordering = ("-valid_from",)
        verbose_name = "صلاحية دخول"
        verbose_name_plural = "صلاحيات الدخول"
        indexes = [
            models.Index(fields=("status", "valid_from")),
            models.Index(fields=("reservation", "status")),
        ]

    def __str__(self) -> str:
        return f"{self.reservation.reference_code} · {self.lock_device.hardware_id}"

    def mark_active(self):
        self.status = self.Status.ACTIVE
        self.last_synced_at = timezone.now()
        self.error_message = ""
        self.save(update_fields=["status", "last_synced_at", "error_message", "updated_at"])

    def mark_error(self, message: str):
        self.status = self.Status.ERROR
        self.error_message = message[:500]
        self.last_synced_at = timezone.now()
        self.save(update_fields=["status", "error_message", "last_synced_at", "updated_at"])

    def mark_revoked(self):
        self.status = self.Status.REVOKED
        self.revoked_at = timezone.now()
        self.save(update_fields=["status", "revoked_at", "updated_at"])

    @property
    def is_active(self) -> bool:
        now = timezone.now()
        return self.status == self.Status.ACTIVE and self.valid_from <= now < self.valid_until


class AccessEvent(BaseModel):
    class EventType(models.TextChoices):
        DOOR_UNLOCKED = "door_unlocked", "تم فتح الباب"
        DOOR_LOCKED = "door_locked", "تم إغلاق الباب"
        ACCESS_DENIED = "access_denied", "دخول مرفوض"
        BATTERY_LOW = "battery_low", "بطارية منخفضة"
        STATUS = "status", "تحديث حالة"

    grant = models.ForeignKey(
        AccessGrant,
        on_delete=models.CASCADE,
        related_name="events",
        verbose_name="الصلاحية",
    )
    lock_device = models.ForeignKey(
        LockDevice,
        on_delete=models.CASCADE,
        related_name="events",
        verbose_name="القفل",
    )
    event_type = models.CharField(
        "نوع الحدث", max_length=32, choices=EventType.choices
    )
    occurred_at = models.DateTimeField("تاريخ حدوث الحدث", default=timezone.now)
    payload = models.JSONField("بيانات إضافية", blank=True, default=dict)

    class Meta:
        ordering = ("-occurred_at",)
        verbose_name = "حدث دخول"
        verbose_name_plural = "سجل الدخول"
        indexes = [
            models.Index(fields=("lock_device", "occurred_at")),
            models.Index(fields=("event_type",)),
        ]

    def __str__(self) -> str:
        return f"{self.lock_device.hardware_id} · {self.event_type} at {self.occurred_at:%Y-%m-%d %H:%M}"
