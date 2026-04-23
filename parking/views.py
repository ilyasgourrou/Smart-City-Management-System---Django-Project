from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from vehicles.models import Vehicle
from .forms import ChargingSessionForm, ChargingStationForm, ParkingForm
from .models import ChargingSession, ChargingStation, Parking
from .services import sync_charging_session_state


class ParkingListView(LoginRequiredMixin, ListView):
    model = Parking
    template_name = "parking/parking_list.html"
    context_object_name = "parkings"
    paginate_by = 10

    def get_queryset(self):
        queryset = Parking.objects.select_related("zone")
        q = self.request.GET.get("q", "").strip()
        saturation = self.request.GET.get("saturation", "").strip()

        if q:
            queryset = queryset.filter(Q(nom__icontains=q) | Q(zone__nom__icontains=q))

        if saturation == "sature":
            queryset = queryset.filter(places_occupees__gte=F("capacite"))
        elif saturation == "disponible":
            queryset = queryset.filter(places_occupees__lt=F("capacite"))

        return queryset.order_by("nom")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["q"] = self.request.GET.get("q", "")
        context["selected_saturation"] = self.request.GET.get("saturation", "")
        return context


class SaturatedParkingListView(LoginRequiredMixin, ListView):
    model = Parking
    template_name = "parking/saturated_parkings.html"
    context_object_name = "parkings"
    paginate_by = 10

    def get_queryset(self):
        return Parking.objects.select_related("zone").filter(
            places_occupees__gte=F("capacite")
        ).order_by("nom")


class AvailableParkingListView(LoginRequiredMixin, ListView):
    model = Parking
    template_name = "parking/available_parkings.html"
    context_object_name = "parkings"
    paginate_by = 10

    def get_queryset(self):
        return Parking.objects.select_related("zone").filter(
            places_occupees__lt=F("capacite"), actif=True
        ).order_by("nom")


class ParkingDetailView(LoginRequiredMixin, DetailView):
    model = Parking
    template_name = "parking/parking_detail.html"
    context_object_name = "parking"

    def get_queryset(self):
        return Parking.objects.select_related("zone").prefetch_related("stations")


class ParkingCreateView(LoginRequiredMixin, CreateView):
    model = Parking
    form_class = ParkingForm
    template_name = "parking/parking_form.html"
    success_url = reverse_lazy("parking:parking_list")

    def form_valid(self, form):
        messages.success(self.request, "Le parking a été créé avec succès.")
        return super().form_valid(form)


class ParkingUpdateView(LoginRequiredMixin, UpdateView):
    model = Parking
    form_class = ParkingForm
    template_name = "parking/parking_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Le parking a été modifié avec succès.")
        return super().form_valid(form)


class ParkingDeleteView(LoginRequiredMixin, DeleteView):
    model = Parking
    template_name = "parking/parking_confirm_delete.html"
    success_url = reverse_lazy("parking:parking_list")

    def form_valid(self, form):
        messages.success(self.request, "Le parking a été supprimé avec succès.")
        return super().form_valid(form)


class ChargingStationListView(LoginRequiredMixin, ListView):
    model = ChargingStation
    template_name = "parking/chargingstation_list.html"
    context_object_name = "stations"
    paginate_by = 10

    def get_queryset(self):
        queryset = ChargingStation.objects.select_related("parking", "parking__zone")
        q = self.request.GET.get("q", "").strip()
        statut = self.request.GET.get("statut", "").strip()

        if q:
            queryset = queryset.filter(
                Q(code__icontains=q) | Q(parking__nom__icontains=q)
            )

        if statut:
            queryset = queryset.filter(statut=statut)

        return queryset.order_by("code")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statut_choices"] = ChargingStation.STATUT_CHOICES
        context["q"] = self.request.GET.get("q", "")
        context["selected_statut"] = self.request.GET.get("statut", "")
        return context


class ChargingStationDetailView(LoginRequiredMixin, DetailView):
    model = ChargingStation
    template_name = "parking/chargingstation_detail.html"
    context_object_name = "station"

    def get_queryset(self):
        return ChargingStation.objects.select_related("parking", "parking__zone")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sessions"] = self.object.sessions.select_related("vehicle")
        return context


class ChargingStationCreateView(LoginRequiredMixin, CreateView):
    model = ChargingStation
    form_class = ChargingStationForm
    template_name = "parking/chargingstation_form.html"
    success_url = reverse_lazy("parking:chargingstation_list")

    def form_valid(self, form):
        messages.success(self.request, "La borne de recharge a été créée avec succès.")
        return super().form_valid(form)


class ChargingStationUpdateView(LoginRequiredMixin, UpdateView):
    model = ChargingStation
    form_class = ChargingStationForm
    template_name = "parking/chargingstation_form.html"

    def form_valid(self, form):
        messages.success(self.request, "La borne de recharge a été modifiée avec succès.")
        return super().form_valid(form)


class ChargingStationDeleteView(LoginRequiredMixin, DeleteView):
    model = ChargingStation
    template_name = "parking/chargingstation_confirm_delete.html"
    success_url = reverse_lazy("parking:chargingstation_list")

    def form_valid(self, form):
        messages.success(self.request, "La borne de recharge a été supprimée avec succès.")
        return super().form_valid(form)


class ChargingSessionListView(LoginRequiredMixin, ListView):
    model = ChargingSession
    template_name = "parking/chargingsession_list.html"
    context_object_name = "sessions"
    paginate_by = 10

    def get_queryset(self):
        queryset = ChargingSession.objects.select_related(
            "station", "station__parking", "vehicle", "vehicle__type_vehicule"
        )
        statut = self.request.GET.get("statut", "").strip()

        if statut:
            queryset = queryset.filter(statut=statut)

        return queryset.order_by("-heure_debut")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statut_choices"] = ChargingSession.STATUT_CHOICES
        context["selected_statut"] = self.request.GET.get("statut", "")
        return context


class ChargingVehiclesListView(LoginRequiredMixin, ListView):
    model = Vehicle
    template_name = "parking/charging_vehicles.html"
    context_object_name = "vehicles"
    paginate_by = 10

    def get_queryset(self):
        return Vehicle.objects.filter(
            is_electric=True,
            charging_sessions__statut="active",
        ).select_related("type_vehicule", "route_actuelle", "zone_actuelle").distinct()


class ChargingSessionDetailView(LoginRequiredMixin, DetailView):
    model = ChargingSession
    template_name = "parking/chargingsession_detail.html"
    context_object_name = "session"

    def get_queryset(self):
        return ChargingSession.objects.select_related(
            "station", "station__parking", "vehicle", "vehicle__type_vehicule"
        )


class ChargingSessionCreateView(LoginRequiredMixin, CreateView):
    model = ChargingSession
    form_class = ChargingSessionForm
    template_name = "parking/chargingsession_form.html"
    success_url = reverse_lazy("parking:chargingsession_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        sync_charging_session_state(self.object)
        messages.success(self.request, "La session de recharge a été créée avec succès.")
        return response


class ChargingSessionUpdateView(LoginRequiredMixin, UpdateView):
    model = ChargingSession
    form_class = ChargingSessionForm
    template_name = "parking/chargingsession_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        sync_charging_session_state(self.object)
        messages.success(self.request, "La session de recharge a été modifiée avec succès.")
        return response


class ChargingSessionDeleteView(LoginRequiredMixin, DeleteView):
    model = ChargingSession
    template_name = "parking/chargingsession_confirm_delete.html"
    success_url = reverse_lazy("parking:chargingsession_list")

    def form_valid(self, form):
        messages.success(self.request, "La session de recharge a été supprimée avec succès.")
        return super().form_valid(form)
