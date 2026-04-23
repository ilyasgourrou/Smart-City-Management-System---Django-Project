from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from traffic.models import Route
from vehicles.models import Vehicle
from .forms import IncidentForm
from .models import Incident
from .services import get_rerouting_suggestions_for_incident, sync_incident_impacts


class IncidentListView(LoginRequiredMixin, ListView):
    model = Incident
    template_name = "incidents/incident_list.html"
    context_object_name = "incidents"
    paginate_by = 10

    def get_queryset(self):
        queryset = Incident.objects.all()
        q = self.request.GET.get("q", "").strip()
        statut = self.request.GET.get("statut", "").strip()
        gravite = self.request.GET.get("gravite", "").strip()

        if q:
            queryset = queryset.filter(
                Q(titre__icontains=q)
                | Q(localisation__icontains=q)
                | Q(description__icontains=q)
            )

        if statut:
            queryset = queryset.filter(statut=statut)

        if gravite:
            queryset = queryset.filter(gravite=gravite)

        return queryset.order_by("-date_heure")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statut_choices"] = Incident.STATUT_CHOICES
        context["gravite_choices"] = Incident.GRAVITE_CHOICES
        context["q"] = self.request.GET.get("q", "")
        context["selected_statut"] = self.request.GET.get("statut", "")
        context["selected_gravite"] = self.request.GET.get("gravite", "")
        return context


class ActiveIncidentListView(LoginRequiredMixin, ListView):
    model = Incident
    template_name = "incidents/active_incidents.html"
    context_object_name = "incidents"
    paginate_by = 10

    def get_queryset(self):
        return Incident.objects.filter(statut__in=["actif", "en_cours"]).order_by("-date_heure")


class IncidentDetailView(LoginRequiredMixin, DetailView):
    model = Incident
    template_name = "incidents/incident_detail.html"
    context_object_name = "incident"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["route_impacts"] = self.object.route_impacts.select_related("route", "route__zone")
        context["vehicle_impacts"] = self.object.vehicle_impacts.select_related(
            "vehicle", "vehicle__type_vehicule"
        )
        context["rerouting_suggestions"] = get_rerouting_suggestions_for_incident(self.object)
        return context


class IncidentCreateView(LoginRequiredMixin, CreateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/incident_form.html"
    success_url = reverse_lazy("incidents:incident_list")

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        sync_incident_impacts(self.object, form.cleaned_data)
        messages.success(self.request, "L'incident a été créé avec succès.")
        return redirect(self.object.get_absolute_url())


class IncidentUpdateView(LoginRequiredMixin, UpdateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/incident_form.html"

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        sync_incident_impacts(self.object, form.cleaned_data)
        messages.success(self.request, "L'incident a été modifié avec succès.")
        return redirect(self.object.get_absolute_url())


class IncidentDeleteView(LoginRequiredMixin, DeleteView):
    model = Incident
    template_name = "incidents/incident_confirm_delete.html"
    success_url = reverse_lazy("incidents:incident_list")

    def form_valid(self, form):
        messages.success(self.request, "L'incident a été supprimé avec succès.")
        return super().form_valid(form)


class DisruptedRoutesListView(LoginRequiredMixin, ListView):
    model = Route
    template_name = "incidents/disrupted_routes.html"
    context_object_name = "routes"
    paginate_by = 10

    def get_queryset(self):
        return (
            Route.objects.filter(
                Q(etat__in=["perturbee", "bloquee", "travaux"])
                | Q(incident_impacts__incident__statut__in=["actif", "en_cours"])
            )
            .select_related("zone")
            .distinct()
            .order_by("nom")
        )


class ImpactedVehiclesListView(LoginRequiredMixin, ListView):
    model = Vehicle
    template_name = "incidents/impacted_vehicles.html"
    context_object_name = "vehicles"
    paginate_by = 10

    def get_queryset(self):
        return (
            Vehicle.objects.filter(
                incident_impacts__incident__statut__in=["actif", "en_cours"]
            )
            .select_related("type_vehicule", "route_actuelle", "zone_actuelle")
            .distinct()
            .order_by("immatriculation")
        )