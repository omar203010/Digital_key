import secrets

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from digital_key_platform.core.models import BaseModel
from units.models import Unit


def generate_reference_code() -> str:
    """Generate a short, human-friendly booking code."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(8))


class Reservation(BaseModel):
    class Status(models.TextChoices):
        PENDING = "pending", "قيد التأكيد"
        UPCOMING = "upcoming", "قادمة"
        ACTIVE = "active", "نشطة"
        COMPLETED = "completed", "مكتملة"
        CANCELLED = "cancelled", "ملغاة"
        NO_SHOW = "no_show", "عدم حضور"

    class KeyDeliveryMethod(models.TextChoices):
        EMAIL = "email", "بريد إلكتروني"
        SMS = "sms", "رسالة نصية"
        WHATSAPP = "whatsapp", "واتساب"

    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="الوحدة",
    )
    guest_full_name = models.CharField("اسم الضيف الكامل", max_length=150)
    guest_email = models.EmailField("البريد الإلكتروني للضيف")
    guest_phone = models.CharField("رقم هاتف الضيف", max_length=30, blank=True)
    check_in = models.DateTimeField("تاريخ ووقت الوصول")
    check_out = models.DateTimeField("تاريخ ووقت المغادرة")
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="الحالة",
    )
    reference_code = models.CharField(
        max_length=12,
        unique=True,
        editable=False,
        verbose_name="رمز الحجز",
        help_text="رمز الحجز المولد تلقائياً والمشارك مع الضيف.",
    )
    key_delivery_method = models.CharField(
        max_length=16,
        choices=KeyDeliveryMethod.choices,
        default=KeyDeliveryMethod.EMAIL,
        verbose_name="طريقة إرسال البطاقة",
    )
    notes = models.TextField("ملاحظات داخلية", blank=True)
    access_instructions = models.TextField(
        blank=True,
        verbose_name="تعليمات الدخول",
        help_text="تعليمات اختيارية تظهر على البطاقة الرقمية.",
    )
    external_lock_credential_id = models.CharField(
        max_length=128,
        blank=True,
        verbose_name="معرّف الصلاحية من القفل",
        help_text="المعرف المعاد من منصة القفل الذكي لهذا الحجز.",
    )
    is_key_active = models.BooleanField(
        default=False,
        verbose_name="المفتاح مفعل",
        help_text="يشير إلى ما إذا كان المفتاح الرقمي مفعلًا حالياً على القفل.",
    )

    class Meta:
        ordering = ("-check_in",)
        verbose_name = "حجز"
        verbose_name_plural = "الحجوزات"
        indexes = [
            models.Index(fields=("reference_code",)),
            models.Index(fields=("status", "check_in")),
        ]

    def __str__(self) -> str:
        return f"{self.guest_full_name} · {self.unit.name} ({self.reference_code})"

    def clean(self):
        if self.check_in >= self.check_out:
            raise ValidationError("وقت المغادرة يجب أن يكون بعد وقت الوصول.")

    def save(self, *args, **kwargs):
        if not self.reference_code:
            code = generate_reference_code()
            while Reservation.objects.filter(reference_code=code).exists():
                code = generate_reference_code()
            self.reference_code = code
        super().save(*args, **kwargs)

    @property
    def is_active(self) -> bool:
        now = timezone.now()
        return self.check_in <= now < self.check_out and self.status in {
            self.Status.UPCOMING,
            self.Status.ACTIVE,
        }

    @property
    def is_future(self) -> bool:
        return timezone.now() < self.check_in

    @property
    def has_ended(self) -> bool:
        return timezone.now() >= self.check_out
