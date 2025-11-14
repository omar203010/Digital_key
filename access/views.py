from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import models
from django.views.generic import ListView

from .models import AccessEvent, AccessGrant


class AccessGrantListView(LoginRequiredMixin, ListView):
    model = AccessGrant
    template_name = "access/accessgrant_list.html"
    context_object_name = "grants"
    paginate_by = 25

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related(
                "reservation",
                "reservation__unit",
                "lock_device",
            )
        )
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class AccessEventListView(LoginRequiredMixin, ListView):
    model = AccessEvent
    template_name = "access/accessevent_list.html"
    context_object_name = "events"
    paginate_by = 25

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related(
                "lock_device",
                "grant",
                "grant__reservation",
                "grant__reservation__unit",
            )
        )
        event_type = self.request.GET.get("event_type")
        if event_type:
            queryset = queryset.filter(event_type=event_type)
        search = self.request.GET.get("q")
        if search:
            queryset = queryset.filter(
                models.Q(lock_device__hardware_id__icontains=search)
                | models.Q(grant__reservation__reference_code__icontains=search)
            )
        return queryset
