from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView, TemplateView

from .models import WalletPass


class WalletPassListView(LoginRequiredMixin, ListView):
    model = WalletPass
    template_name = "wallets/walletpass_list.html"
    context_object_name = "wallet_passes"
    paginate_by = 25

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related(
                "grant",
                "grant__reservation",
                "grant__reservation__unit",
            )
        )
        platform = self.request.GET.get("platform")
        if platform:
            queryset = queryset.filter(platform=platform)
        return queryset


class WalletPassDetailView(LoginRequiredMixin, DetailView):
    model = WalletPass
    template_name = "wallets/walletpass_detail.html"
    context_object_name = "wallet_pass"


class WalletPassLandingView(TemplateView):
    template_name = "wallets/pass_landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        token = self.kwargs["token"]
        wallet_pass = get_object_or_404(WalletPass, download_token=token)
        context["wallet_pass"] = wallet_pass
        context["expired"] = wallet_pass.is_expired
        return context

    def render_to_response(self, context, **response_kwargs):
        wallet_pass = context["wallet_pass"]
        if self.request.GET.get("download") == "1":
            if wallet_pass.is_expired:
                raise Http404("انتهت صلاحية البطاقة.")
            if not wallet_pass.file:
                messages.error(self.request, "البطاقة غير جاهزة للتحميل بعد. حاول لاحقاً.")
            else:
                if not wallet_pass.delivered_at:
                    wallet_pass.mark_delivered()
                filename = f"{wallet_pass.serial_number}.pkpass"
                return FileResponse(
                    wallet_pass.file.open("rb"),
                    as_attachment=True,
                    filename=filename,
                    content_type="application/vnd.apple.pkpass",
                )
        return super().render_to_response(context, **response_kwargs)


