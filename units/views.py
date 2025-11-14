from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from .forms import LockDeviceForm, UnitForm
from .models import LockDevice, Unit


class UnitListView(LoginRequiredMixin, ListView):
    model = Unit
    template_name = "units/unit_list.html"
    context_object_name = "units"
    paginate_by = 25

    def get_queryset(self):
        queryset = super().get_queryset().select_related("lock_device")
        search = self.request.GET.get("q")
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset


class UnitCreateView(LoginRequiredMixin, CreateView):
    model = Unit
    form_class = UnitForm
    template_name = "units/unit_form.html"
    success_url = reverse_lazy("units:list")

    def form_valid(self, form):
        messages.success(self.request, "تم إنشاء الوحدة بنجاح.")
        return super().form_valid(form)


class UnitUpdateView(LoginRequiredMixin, UpdateView):
    model = Unit
    form_class = UnitForm
    template_name = "units/unit_form.html"
    success_url = reverse_lazy("units:list")
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def form_valid(self, form):
        messages.success(self.request, "تم تحديث بيانات الوحدة.")
        return super().form_valid(form)


class LockDeviceListView(LoginRequiredMixin, ListView):
    model = LockDevice
    template_name = "units/lockdevice_list.html"
    context_object_name = "locks"
    paginate_by = 25

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .prefetch_related("unit")
            .order_by("name")
        )
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class LockDeviceCreateView(LoginRequiredMixin, CreateView):
    model = LockDevice
    form_class = LockDeviceForm
    template_name = "units/lockdevice_form.html"
    success_url = reverse_lazy("units:locks")

    def form_valid(self, form):
        messages.success(self.request, "تم إضافة القفل الذكي.")
        return super().form_valid(form)


class LockDeviceUpdateView(LoginRequiredMixin, UpdateView):
    model = LockDevice
    form_class = LockDeviceForm
    template_name = "units/lockdevice_form.html"
    success_url = reverse_lazy("units:locks")

    def form_valid(self, form):
        messages.success(self.request, "تم تحديث بيانات القفل.")
        return super().form_valid(form)
