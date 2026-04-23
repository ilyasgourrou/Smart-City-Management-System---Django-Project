from django.shortcuts import render ,redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import PriorityMissionForm, VehicleForm, VehicleTypeForm
from .models import PriorityMission, Vehicle, VehicleType
from .services import sync_vehicle_profiles


class VehicleTypeListView(LoginRequiredMixin, ListView):
    model = VehicleType
    template_name = "vehicles/vehicletype_list.html"
    context_object_name = "vehicle_types"
    paginate_by = 10

    def get_queryset(self):
        q = self.request.GET.get("q", "").strip()
        queryset = VehicleType.objects.all()

        if q:
            queryset = queryset.filter(
                Q(nom__icontains=q) | Q(description__icontains=q)
            )

        return queryset.order_by("nom")


class VehicleTypeDetailView(LoginRequiredMixin, DetailView):
    model = VehicleType
    template_name = "vehicles/vehicletype_detail.html"
    context_object_name = "vehicle_type"


class VehicleTypeCreateView(LoginRequiredMixin, CreateView):
    model = VehicleType
    form_class = VehicleTypeForm
    template_name = "vehicles/vehicletype_form.html"
    success_url = reverse_lazy("vehicles:vehicletype_list")

    def form_valid(self, form):
        messages.success(self.request, "Le type de véhicule a été créé avec succès.")
        return super().form_valid(form)


class VehicleTypeUpdateView(LoginRequiredMixin, UpdateView):
    model = VehicleType
    form_class = VehicleTypeForm
    template_name = "vehicles/vehicletype_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Le type de véhicule a été modifié avec succès.")
        return super().form_valid(form)


class VehicleTypeDeleteView(LoginRequiredMixin, DeleteView):
    model = VehicleType
    template_name = "vehicles/vehicletype_confirm_delete.html"
    success_url = reverse_lazy("vehicles:vehicletype_list")

    def form_valid(self, form):
        messages.success(self.request, "Le type de véhicule a été supprimé avec succès.")
        return super().form_valid(form)


class VehicleListView(LoginRequiredMixin, ListView):
    model = Vehicle
    template_name = "vehicles/vehicle_list.html"
    context_object_name = "vehicles"
    paginate_by = 12

    def get_queryset(self):
        queryset = Vehicle.objects.select_related(
            "type_vehicule", "route_actuelle", "zone_actuelle"
        ).all()

        q = self.request.GET.get("q", "").strip()
        type_id = self.request.GET.get("type", "").strip()
        etat = self.request.GET.get("etat", "").strip()
        is_electric = self.request.GET.get("is_electric", "").strip()
        is_priority = self.request.GET.get("is_priority", "").strip()

        if q:
            queryset = queryset.filter(immatriculation__icontains=q)

        if type_id:
            queryset = queryset.filter(type_vehicule_id=type_id)

        if etat:
            queryset = queryset.filter(etat_actuel=etat)

        if is_electric in {"true", "false"}:
            queryset = queryset.filter(is_electric=(is_electric == "true"))

        if is_priority in {"true", "false"}:
            queryset = queryset.filter(is_priority=(is_priority == "true"))

        return queryset.order_by("immatriculation")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["vehicle_types"] = VehicleType.objects.order_by("nom")
        context["etat_choices"] = Vehicle.ETAT_CHOICES
        context["q"] = self.request.GET.get("q", "")
        context["selected_type"] = self.request.GET.get("type", "")
        context["selected_etat"] = self.request.GET.get("etat", "")
        context["selected_is_electric"] = self.request.GET.get("is_electric", "")
        context["selected_is_priority"] = self.request.GET.get("is_priority", "")
        return context


class VehicleDetailView(LoginRequiredMixin, DetailView):
    model = Vehicle
    template_name = "vehicles/vehicle_detail.html"
    context_object_name = "vehicle"

    def get_queryset(self):
        return Vehicle.objects.select_related(
            "type_vehicule", "route_actuelle", "zone_actuelle"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["incident_impacts"] = self.object.incident_impacts.select_related("incident")
        context["charging_sessions"] = self.object.charging_sessions.select_related("station")
        if hasattr(self.object, "priority_profile"):
            context["missions"] = self.object.priority_profile.missions.all()
        else:
            context["missions"] = []
        return context


class VehicleCreateView(LoginRequiredMixin, CreateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = "vehicles/vehicle_form.html"
    success_url = reverse_lazy("vehicles:vehicle_list")

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        sync_vehicle_profiles(self.object, form.cleaned_data)
        messages.success(self.request, "Le véhicule a été créé avec succès.")
        return redirect(self.object.get_absolute_url())


class VehicleUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = "vehicles/vehicle_form.html"

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        sync_vehicle_profiles(self.object, form.cleaned_data)
        messages.success(self.request, "Le véhicule a été modifié avec succès.")
        return redirect(self.object.get_absolute_url())


class VehicleDeleteView(LoginRequiredMixin, DeleteView):
    model = Vehicle
    template_name = "vehicles/vehicle_confirm_delete.html"
    success_url = reverse_lazy("vehicles:vehicle_list")

    def form_valid(self, form):
        messages.success(self.request, "Le véhicule a été supprimé avec succès.")
        return super().form_valid(form)


class PriorityMissionListView(LoginRequiredMixin, ListView):
    model = PriorityMission
    template_name = "vehicles/prioritymission_list.html"
    context_object_name = "missions"
    paginate_by = 10

    def get_queryset(self):
        queryset = PriorityMission.objects.select_related(
            "priority_vehicle_profile", "priority_vehicle_profile__vehicle"
        )

        statut = self.request.GET.get("statut", "").strip()
        q = self.request.GET.get("q", "").strip()

        if statut:
            queryset = queryset.filter(statut=statut)

        if q:
            queryset = queryset.filter(
                Q(titre__icontains=q)
                | Q(origine__icontains=q)
                | Q(destination__icontains=q)
            )

        return queryset.order_by("-date_debut")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statut_choices"] = PriorityMission.STATUT_CHOICES
        context["selected_statut"] = self.request.GET.get("statut", "")
        context["q"] = self.request.GET.get("q", "")
        return context


class OngoingPriorityMissionListView(LoginRequiredMixin, ListView):
    model = PriorityMission
    template_name = "vehicles/prioritymission_list.html"
    context_object_name = "missions"
    paginate_by = 10

    def get_queryset(self):
        return PriorityMission.objects.select_related(
            "priority_vehicle_profile", "priority_vehicle_profile__vehicle"
        ).filter(statut="en_cours").order_by("-date_debut")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ongoing_only"] = True
        context["statut_choices"] = PriorityMission.STATUT_CHOICES
        return context


class PriorityMissionDetailView(LoginRequiredMixin, DetailView):
    model = PriorityMission
    template_name = "vehicles/prioritymission_detail.html"
    context_object_name = "mission"


class PriorityMissionCreateView(LoginRequiredMixin, CreateView):
    model = PriorityMission
    form_class = PriorityMissionForm
    template_name = "vehicles/prioritymission_form.html"
    success_url = reverse_lazy("vehicles:prioritymission_list")

    def form_valid(self, form):
        messages.success(self.request, "La mission prioritaire a été créée avec succès.")
        return super().form_valid(form)


class PriorityMissionUpdateView(LoginRequiredMixin, UpdateView):
    model = PriorityMission
    form_class = PriorityMissionForm
    template_name = "vehicles/prioritymission_form.html"

    def form_valid(self, form):
        messages.success(self.request, "La mission prioritaire a été modifiée avec succès.")
        return super().form_valid(form)


class PriorityMissionDeleteView(LoginRequiredMixin, DeleteView):
    model = PriorityMission
    template_name = "vehicles/prioritymission_confirm_delete.html"
    success_url = reverse_lazy("vehicles:prioritymission_list")

    def form_valid(self, form):
        messages.success(self.request, "La mission prioritaire a été supprimée avec succès.")
        return super().form_valid(form)

