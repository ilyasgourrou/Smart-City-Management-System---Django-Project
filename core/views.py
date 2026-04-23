from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import ZoneForm
from .models import Zone


class HomeView(TemplateView):
    template_name = "core/home.html"


class AboutView(TemplateView):
    template_name = "core/about.html"


class ZoneListView(LoginRequiredMixin, ListView):
    model = Zone
    template_name = "core/zone_list.html"
    context_object_name = "zones"
    paginate_by = 10

    def get_queryset(self):
        queryset = Zone.objects.all()
        q = self.request.GET.get("q", "").strip()
        type_zone = self.request.GET.get("type_zone", "").strip()
        actif = self.request.GET.get("actif", "").strip()

        if q:
            queryset = queryset.filter(
                Q(nom__icontains=q) | Q(description__icontains=q)
            )

        if type_zone:
            queryset = queryset.filter(type_zone=type_zone)

        if actif in {"true", "false"}:
            queryset = queryset.filter(actif=(actif == "true"))

        return queryset.order_by("nom")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["type_choices"] = Zone.TYPE_CHOICES
        context["selected_type_zone"] = self.request.GET.get("type_zone", "")
        context["selected_actif"] = self.request.GET.get("actif", "")
        context["q"] = self.request.GET.get("q", "")
        return context


class ZoneDetailView(LoginRequiredMixin, DetailView):
    model = Zone
    template_name = "core/zone_detail.html"
    context_object_name = "zone"


class ZoneCreateView(LoginRequiredMixin, CreateView):
    model = Zone
    form_class = ZoneForm
    template_name = "core/zone_form.html"
    success_url = reverse_lazy("core:zone_list")

    def form_valid(self, form):
        messages.success(self.request, "La zone a été créée avec succès.")
        return super().form_valid(form)


class ZoneUpdateView(LoginRequiredMixin, UpdateView):
    model = Zone
    form_class = ZoneForm
    template_name = "core/zone_form.html"

    def form_valid(self, form):
        messages.success(self.request, "La zone a été modifiée avec succès.")
        return super().form_valid(form)


class ZoneDeleteView(LoginRequiredMixin, DeleteView):
    model = Zone
    template_name = "core/zone_confirm_delete.html"
    success_url = reverse_lazy("core:zone_list")

    def form_valid(self, form):
        messages.success(self.request, "La zone a été supprimée avec succès.")
        return super().form_valid(form)
