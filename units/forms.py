from django import forms

from .models import LockDevice, Unit


class LockDeviceForm(forms.ModelForm):
    class Meta:
        model = LockDevice
        fields = [
            "name",
            "hardware_id",
            "manufacturer",
            "model",
            "firmware_version",
            "status",
            "is_active",
            "battery_level",
            "last_heartbeat_at",
            "metadata",
        ]
        widgets = {
            "last_heartbeat_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
        labels = {
            "name": "اسم القفل",
            "hardware_id": "معرّف العتاد",
            "manufacturer": "الشركة المصنّعة",
            "model": "الطراز",
            "firmware_version": "إصدار البرمجيات",
            "status": "حالة القفل",
            "is_active": "نشط",
            "battery_level": "مستوى البطارية",
            "last_heartbeat_at": "آخر تواصل",
            "metadata": "بيانات إضافية",
        }


class UnitForm(forms.ModelForm):
    class Meta:
        model = Unit
        fields = [
            "name",
            "slug",
            "description",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "country",
            "postal_code",
            "capacity",
            "nightly_rate",
            "lock_device",
            "primary_photo_url",
            "housekeeping_notes",
            "default_check_in_time",
            "default_check_out_time",
            "is_active",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "housekeeping_notes": forms.Textarea(attrs={"rows": 3}),
            "default_check_in_time": forms.TimeInput(attrs={"type": "time"}),
            "default_check_out_time": forms.TimeInput(attrs={"type": "time"}),
        }
        labels = {
            "name": "اسم الوحدة",
            "slug": "المعرّف المقروء",
            "description": "الوصف",
            "address_line_1": "العنوان - سطر 1",
            "address_line_2": "العنوان - سطر 2",
            "city": "المدينة",
            "state": "المنطقة",
            "country": "الدولة",
            "postal_code": "الرمز البريدي",
            "capacity": "السعة الاستيعابية",
            "nightly_rate": "السعر الليلي",
            "lock_device": "القفل المرتبط",
            "primary_photo_url": "رابط الصورة الرئيسية",
            "housekeeping_notes": "ملاحظات النظافة",
            "default_check_in_time": "وقت تسجيل الدخول الافتراضي",
            "default_check_out_time": "وقت تسجيل الخروج الافتراضي",
            "is_active": "الوحدة نشطة",
        }

