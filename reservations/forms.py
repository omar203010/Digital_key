from django import forms
from django.utils import timezone

from .models import Reservation


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            "unit",
            "guest_full_name",
            "guest_email",
            "guest_phone",
            "check_in",
            "check_out",
            "status",
            "key_delivery_method",
            "notes",
            "access_instructions",
        ]
        widgets = {
            "check_in": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "check_out": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
            "access_instructions": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {
            "unit": "الوحدة",
            "guest_full_name": "اسم الضيف الكامل",
            "guest_email": "البريد الإلكتروني للضيف",
            "guest_phone": "رقم هاتف الضيف",
            "check_in": "تاريخ ووقت الوصول",
            "check_out": "تاريخ ووقت المغادرة",
            "status": "الحالة",
            "key_delivery_method": "طريقة إرسال البطاقة",
            "notes": "ملاحظات داخلية",
            "access_instructions": "تعليمات الدخول",
        }

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get("check_in")
        check_out = cleaned_data.get("check_out")
        if check_in and check_in.tzinfo is None:
            cleaned_data["check_in"] = timezone.make_aware(check_in)
        if check_out and check_out.tzinfo is None:
            cleaned_data["check_out"] = timezone.make_aware(check_out)
        return cleaned_data

