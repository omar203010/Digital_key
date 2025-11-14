from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import models, transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView

from access.models import AccessGrant
from access.tasks import provision_access_grant, revoke_access_grant
from .forms import ReservationForm
from .models import Reservation


class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    paginate_by = 25
    template_name = "reservations/reservation_list.html"
    context_object_name = "reservations"

    def get_queryset(self):
        queryset = super().get_queryset().select_related("unit")
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        search = self.request.GET.get("q")
        if search:
            queryset = queryset.filter(
                models.Q(reference_code__icontains=search)
                | models.Q(guest_full_name__icontains=search)
                | models.Q(guest_email__icontains=search)
            )
        return queryset


class ReservationDetailView(LoginRequiredMixin, DetailView):
    model = Reservation
    template_name = "reservations/reservation_detail.html"
    context_object_name = "reservation"
    slug_field = "reference_code"
    slug_url_kwarg = "reference_code"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        grants = (
            self.object.access_grants.select_related("lock_device").prefetch_related(
                "wallet_passes"
            )
        )
        for grant in grants:
            for wallet_pass in grant.wallet_passes.all():
                if wallet_pass.download_url:
                    wallet_pass.absolute_download_url = self.request.build_absolute_uri(
                        wallet_pass.download_url
                    )
                else:
                    wallet_pass.absolute_download_url = ""

        context["access_grants"] = grants
        return context


class ReservationCreateView(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "reservations/reservation_form.html"

    def get_success_url(self):
        return reverse("reservations:detail", kwargs={"reference_code": self.object.reference_code})

    def form_valid(self, form):
        messages.success(self.request, "تم إنشاء الحجز وإرسال الطلب للأقفال الذكية.")
        response = super().form_valid(form)
        self.trigger_provisioning(self.object)
        return response

    def trigger_provisioning(self, reservation: Reservation):
        lock = reservation.unit.lock_device
        if lock is None:
            return
        grant = AccessGrant.objects.create(
            reservation=reservation,
            lock_device=lock,
            valid_from=reservation.check_in,
            valid_until=reservation.check_out,
            status=AccessGrant.Status.PROVISIONING,
        )
        transaction.on_commit(
            lambda: provision_access_grant.delay(str(grant.pk))
        )


class ReservationUpdateView(LoginRequiredMixin, UpdateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "reservations/reservation_form.html"
    slug_field = "reference_code"
    slug_url_kwarg = "reference_code"

    def get_success_url(self):
        return reverse("reservations:detail", kwargs={"reference_code": self.object.reference_code})

    def form_valid(self, form):
        messages.success(self.request, "تم تحديث بيانات الحجز.")
        return super().form_valid(form)


class ReservationStatusUpdateView(LoginRequiredMixin, View):
    def post(self, request, reference_code, status):
        reservation = get_object_or_404(Reservation, reference_code=reference_code)
        if status not in Reservation.Status.values:
            messages.error(request, "حالة غير صالحة.")
            return redirect("reservations:detail", reference_code=reference_code)
        reservation.status = status
        reservation.save(update_fields=["status", "updated_at"])
        if status in (
            Reservation.Status.CANCELLED,
            Reservation.Status.COMPLETED,
        ):
            affected_grants = list(
                reservation.access_grants.filter(
                    status__in=[
                        AccessGrant.Status.ACTIVE,
                        AccessGrant.Status.PROVISIONING,
                    ]
                ).values_list("pk", flat=True)
            )
            if affected_grants:
                transaction.on_commit(
                    lambda: [
                        revoke_access_grant.delay(str(pk)) for pk in affected_grants
                    ]
                )
        messages.success(request, "تم تحديث حالة الحجز.")
        return redirect("reservations:detail", reference_code=reference_code)
