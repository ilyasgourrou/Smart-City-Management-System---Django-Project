from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from traffic.models import Intersection
from .forms import TrafficLightForm
from .models import TrafficLight
from .services import register_traffic_light_change


class TrafficLightListView(LoginRequiredMixin, ListView):
    model = TrafficLight
    template_name = "traffic_signals/trafficlight_list.html"
    context_object_name = "traffic_lights"
    paginate_by = 10

    def get_queryset(self):
        queryset = TrafficLight.objects.select_related("intersection", "intersection__zone")
        q = self.request.GET.get("q", "").strip()
        etat = self.request.GET.get("etat", "").strip()
        mode = self.request.GET.get("mode", "").strip()

        if q:
            queryset = queryset.filter(
                Q(code__icontains=q) | Q(intersection__nom__icontains=q)
            )

        if etat:
            queryset = queryset.filter(etat_actuel=etat)

        if mode:
            queryset = queryset.filter(mode_fonctionnement=mode)

        return queryset.order_by("code")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["etat_choices"] = TrafficLight.ETAT_CHOICES
        context["mode_choices"] = TrafficLight.MODE_CHOICES
        context["q"] = self.request.GET.get("q", "")
        context["selected_etat"] = self.request.GET.get("etat", "")
        context["selected_mode"] = self.request.GET.get("mode", "")
        return context


class ActiveTrafficLightListView(LoginRequiredMixin, ListView):
    model = TrafficLight
    template_name = "traffic_signals/active_lights.html"
    context_object_name = "traffic_lights"
    paginate_by = 12

    def get_queryset(self):
        return TrafficLight.objects.select_related("intersection", "intersection__zone").filter(
            actif=True
        ).order_by("code")


class TrafficLightDetailView(LoginRequiredMixin, DetailView):
    model = TrafficLight
    template_name = "traffic_signals/trafficlight_detail.html"
    context_object_name = "traffic_light"

    def get_queryset(self):
        return TrafficLight.objects.select_related("intersection", "intersection__zone")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["history"] = self.object.state_history.all()
        return context


class TrafficLightCreateView(LoginRequiredMixin, CreateView):
    model = TrafficLight
    form_class = TrafficLightForm
    template_name = "traffic_signals/trafficlight_form.html"
    success_url = reverse_lazy("traffic_signals:trafficlight_list")

    def form_valid(self, form):
        messages.success(self.request, "Le feu de circulation a été créé avec succès.")
        return super().form_valid(form)


class TrafficLightUpdateView(LoginRequiredMixin, UpdateView):
    model = TrafficLight
    form_class = TrafficLightForm
    template_name = "traffic_signals/trafficlight_form.html"

    def form_valid(self, form):
        ancien_etat = self.get_object().etat_actuel
        response = super().form_valid(form)
        register_traffic_light_change(
            self.object,
            ancien_etat=ancien_etat,
            nouvel_etat=form.cleaned_data["etat_actuel"],
            commentaire=form.cleaned_data.get("commentaire_changement", ""),
        )
        messages.success(self.request, "Le feu de circulation a été modifié avec succès.")
        return response


class TrafficLightDeleteView(LoginRequiredMixin, DeleteView):
    model = TrafficLight
    template_name = "traffic_signals/trafficlight_confirm_delete.html"
    success_url = reverse_lazy("traffic_signals:trafficlight_list")

    def form_valid(self, form):
        messages.success(self.request, "Le feu de circulation a été supprimé avec succès.")
        return super().form_valid(form)
