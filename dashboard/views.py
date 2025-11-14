from datetime import datetime, time, timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.views.generic import TemplateView

from access.models import AccessEvent
from reservations.models import Reservation
from units.models import LockDevice, Unit


class DashboardHomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()
        today = timezone.localdate(now)
        start_of_day = timezone.make_aware(datetime.combine(today, time.min))
        end_of_day = timezone.make_aware(datetime.combine(today, time.max))

        reservations_today = Reservation.objects.filter(
            check_in__gte=start_of_day,
            check_in__lte=end_of_day,
        )
        departures_today = Reservation.objects.filter(
            check_out__gte=start_of_day,
            check_out__lte=end_of_day,
        )
        active_reservations = Reservation.objects.filter(
            check_in__lte=now,
            check_out__gte=now,
            status__in=[Reservation.Status.UPCOMING, Reservation.Status.ACTIVE],
        )

        unit_count = Unit.objects.filter(is_active=True).count() or 1
        occupancy_rate = round((active_reservations.count() / unit_count) * 100, 1)

        context.update(
            {
                "bookings_today": reservations_today.count(),
                "departures_today": departures_today.count(),
                "active_reservations": active_reservations.select_related("unit")[:10],
                "next_reservations": Reservation.objects.filter(
                    check_in__gte=now
                )
                .select_related("unit")
                .order_by("check_in")[:10],
                "available_units": max(
                    Unit.objects.filter(is_active=True).count()
                    - active_reservations.count(),
                    0,
                ),
                "total_units": unit_count,
                "occupancy_rate": occupancy_rate,
                "online_locks": LockDevice.objects.filter(
                    status=LockDevice.Status.ONLINE, is_active=True
                ).count(),
                "offline_locks": LockDevice.objects.filter(
                    status=LockDevice.Status.OFFLINE, is_active=True
                ).count(),
                "recent_events": AccessEvent.objects.select_related(
                    "lock_device", "grant__reservation", "grant__reservation__unit"
                ).order_by("-occurred_at")[:10],
                "time_now": now,
                "time_window": (now, now + timedelta(days=7)),
            }
        )
        return context
