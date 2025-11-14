from datetime import time

from django.db import models
from django.utils.text import slugify

from digital_key_platform.core.models import BaseModel


class LockDevice(BaseModel):
    class Status(models.TextChoices):
        ONLINE = "online", "متصل"
        OFFLINE = "offline", "غير متصل"
        UNKNOWN = "unknown", "غير معروف"

    name = models.CharField("اسم القفل", max_length=120)
    hardware_id = models.CharField(
        max_length=64,
        unique=True,
        verbose_name="معرّف العتاد",
        help_text="المعرّف الفريد المقدم من مزود القفل الذكي.",
    )
    manufacturer = models.CharField("الشركة المصنّعة", max_length=120, blank=True)
    model = models.CharField("الطراز", max_length=120, blank=True)
    firmware_version = models.CharField("إصدار البرمجيات", max_length=64, blank=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.UNKNOWN,
        verbose_name="حالة القفل",
    )
    is_active = models.BooleanField("نشط", default=True)
    battery_level = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="مستوى البطارية",
        help_text="نسبة البطارية في حال قام القفل بالإبلاغ عنها.",
    )
    last_heartbeat_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="آخر تواصل",
        help_text="وقت آخر نبضة حالة مستلمة من القفل.",
    )
    metadata = models.JSONField("بيانات إضافية", blank=True, default=dict)

    class Meta:
        ordering = ("name",)
        verbose_name = "قفل ذكي"
        verbose_name_plural = "الأقفال الذكية"

    def __str__(self) -> str:
        return f"{self.name} ({self.hardware_id})"

    @property
    def is_online(self) -> bool:
        return self.status == self.Status.ONLINE and self.is_active


class Unit(BaseModel):
    name = models.CharField("اسم الوحدة", max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    description = models.TextField("الوصف", blank=True)
    address_line_1 = models.CharField("العنوان - سطر 1", max_length=255, blank=True)
    address_line_2 = models.CharField("العنوان - سطر 2", max_length=255, blank=True)
    city = models.CharField("المدينة", max_length=120, blank=True)
    state = models.CharField("المنطقة", max_length=120, blank=True)
    country = models.CharField("الدولة", max_length=120, blank=True)
    postal_code = models.CharField("الرمز البريدي", max_length=20, blank=True)
    capacity = models.PositiveSmallIntegerField("السعة الاستيعابية", default=1)
    nightly_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="السعر الليلي",
        help_text="سعر الليلة المرجعي (اختياري لأغراض التقارير).",
    )
    lock_device = models.OneToOneField(
        LockDevice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="unit",
        verbose_name="القفل المرتبط",
    )
    primary_photo_url = models.URLField(
        blank=True,
        verbose_name="رابط الصورة الرئيسية",
        help_text="رابط لصورة مستضافة للوحدة (لتجنب تخزين ملفات كبيرة).",
    )
    housekeeping_notes = models.TextField("ملاحظات النظافة", blank=True)
    default_check_in_time = models.TimeField(
        "وقت تسجيل الدخول الافتراضي", default=time(15, 0)
    )
    default_check_out_time = models.TimeField(
        "وقت تسجيل الخروج الافتراضي", default=time(12, 0)
    )
    is_active = models.BooleanField("نشطة", default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "وحدة سكنية"
        verbose_name_plural = "الوحدات السكنية"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            index = 1
            while Unit.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                index += 1
                slug = f"{base_slug}-{index}"
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def full_address(self) -> str:
        parts = [
            self.address_line_1,
            self.address_line_2,
            self.city,
            self.state,
            self.postal_code,
            self.country,
        ]
        return ", ".join(filter(None, parts))

    @property
    def has_lock(self) -> bool:
        return self.lock_device is not None
