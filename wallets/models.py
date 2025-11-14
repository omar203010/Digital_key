import secrets

from django.db import models
from django.utils import timezone

from access.models import AccessGrant
from digital_key_platform.core.models import BaseModel
from reservations.models import Reservation


def generate_token(length: int = 40) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


class WalletPass(BaseModel):
    class Platform(models.TextChoices):
        APPLE = "apple", "محفظة آبل"
        GOOGLE = "google", "محفظة جوجل"

    grant = models.ForeignKey(
        AccessGrant,
        on_delete=models.CASCADE,
        related_name="wallet_passes",
        verbose_name="الصلاحية",
    )
    platform = models.CharField("المنصة", max_length=16, choices=Platform.choices)
    serial_number = models.CharField(
        max_length=48,
        unique=True,
        editable=False,
        verbose_name="الرقم التسلسلي",
        help_text="المعرف الفريد المطلوب من منصات المحافظ الرقمية.",
    )
    download_token = models.CharField(
        max_length=64,
        unique=True,
        editable=False,
        verbose_name="رمز التنزيل",
        help_text="رمز آمن يستخدم لتقديم رابط تحميل البطاقة.",
    )
    payload = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="بيانات البطاقة",
        help_text="بيانات JSON التي تمثل هيكل البطاقة وجاهزة للتوليد.",
    )
    file = models.FileField(
        upload_to="wallet_passes/",
        blank=True,
        verbose_name="ملف البطاقة",
        help_text="ملف البطاقة المولّد (.pkpass) أو الحزمة المقابلة.",
    )
    download_url = models.URLField(
        blank=True,
        verbose_name="رابط التنزيل",
        help_text="الرابط العام الذي يُرسل للضيوف لتحميل البطاقة.",
    )
    expires_at = models.DateTimeField("تاريخ انتهاء الصلاحية")
    delivered_at = models.DateTimeField("تاريخ التسليم", null=True, blank=True)
    delivery_method = models.CharField(
        max_length=16,
        choices=Reservation.KeyDeliveryMethod.choices,
        default=Reservation.KeyDeliveryMethod.EMAIL,
        verbose_name="طريقة التسليم",
    )

    class Meta:
        unique_together = ("grant", "platform")
        ordering = ("-created_at",)
        verbose_name = "بطاقة رقمية"
        verbose_name_plural = "البطاقات الرقمية"

    def __str__(self) -> str:
        return f"{self.platform} pass for {self.grant}"

    def save(self, *args, **kwargs):
        if not self.serial_number:
            self.serial_number = generate_token(24)
        if not self.download_token:
            self.download_token = generate_token(48)
        super().save(*args, **kwargs)

    @property
    def is_expired(self) -> bool:
        return timezone.now() >= self.expires_at

    def mark_delivered(self):
        self.delivered_at = timezone.now()
        self.save(update_fields=["delivered_at", "updated_at"])
