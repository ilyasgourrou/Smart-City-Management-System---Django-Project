from django import forms
from core.forms import BootstrapFormMixin
from core.models import Zone
from vehicles.models import Vehicle
from .models import ChargingSession, ChargingStation, Parking


class ParkingForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Parking
        fields = [
            "nom",
            "zone",
            "capacite",
            "places_occupees",
            "tarif_horaire",
            "actif",
            "latitude",
            "longitude",
        ]
        labels = {
            "nom": "Nom du parking",
            "zone": "Zone",
            "capacite": "Capacité",
            "places_occupees": "Places occupées",
            "tarif_horaire": "Tarif horaire",
            "actif": "Parking actif",
            "latitude": "Latitude",
            "longitude": "Longitude",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["zone"].queryset = Zone.objects.filter(actif=True).order_by("nom")
        self.apply_bootstrap()


class ChargingStationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ChargingStation
        fields = ["parking", "code", "puissance", "disponible", "statut"]
        labels = {
            "parking": "Parking",
            "code": "Code",
            "puissance": "Puissance (kW)",
            "disponible": "Disponible",
            "statut": "Statut",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parking"].queryset = Parking.objects.select_related("zone").order_by("nom")
        self.apply_bootstrap()


class ChargingSessionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ChargingSession
        fields = [
            "station",
            "vehicle",
            "heure_debut",
            "heure_fin_prevue",
            "duree_estimee",
            "statut",
        ]
        labels = {
            "station": "Borne",
            "vehicle": "Véhicule électrique",
            "heure_debut": "Heure de début",
            "heure_fin_prevue": "Heure de fin prévue",
            "duree_estimee": "Durée estimée (minutes)",
            "statut": "Statut",
        }
        widgets = {
            "heure_debut": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "heure_fin_prevue": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        station_queryset = ChargingStation.objects.select_related("parking").order_by("code")
        vehicle_queryset = Vehicle.objects.select_related("type_vehicule").filter(is_electric=True).order_by("immatriculation")

        self.fields["station"].queryset = station_queryset
        self.fields["vehicle"].queryset = vehicle_queryset
        self.apply_bootstrap()