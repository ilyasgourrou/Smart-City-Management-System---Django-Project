from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from core.models import Zone
from traffic.models import Route
from .models import (
    ElectricVehicleProfile,
    PriorityMission,
    PriorityVehicleProfile,
    Vehicle,
    VehicleType,
)


class VehicleTypeForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VehicleType
        fields = ["nom", "description"]
        labels = {
            "nom": "Nom du type",
            "description": "Description",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class VehicleForm(BootstrapFormMixin, forms.ModelForm):
    niveau_batterie = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=100,
        label="Niveau de batterie (%)",
    )
    besoin_recharge = forms.BooleanField(required=False, label="Besoin de recharge")
    autonomie_estimee = forms.DecimalField(
        required=False,
        min_value=0,
        decimal_places=2,
        max_digits=7,
        label="Autonomie estimée (km)",
    )
    station_preferee = forms.ModelChoiceField(
        required=False,
        queryset=None,
        label="Borne préférée",
    )
    en_recharge = forms.BooleanField(required=False, label="Actuellement en recharge")

    service_type = forms.ChoiceField(
        required=False,
        choices=[("", "---------")] + PriorityVehicleProfile.SERVICE_CHOICES,
        label="Type de service prioritaire",
    )
    niveau_priorite = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=5,
        label="Niveau de priorité (1 à 5)",
    )
    mission_statut = forms.ChoiceField(
        required=False,
        choices=[("", "---------")] + PriorityVehicleProfile.MISSION_STATUS_CHOICES,
        label="Statut de mission",
    )
    passage_prioritaire_active = forms.BooleanField(
        required=False,
        label="Passage prioritaire activé",
    )
    progression_mission = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=100,
        label="Progression de mission (%)",
    )

    class Meta:
        model = Vehicle
        fields = [
            "immatriculation",
            "type_vehicule",
            "etat_actuel",
            "vitesse_moyenne",
            "route_actuelle",
            "point_depart",
            "destination",
            "zone_actuelle",
            "is_electric",
            "is_priority",
        ]
        labels = {
            "immatriculation": "Immatriculation / Identifiant",
            "type_vehicule": "Type de véhicule",
            "etat_actuel": "État actuel",
            "vitesse_moyenne": "Vitesse moyenne (km/h)",
            "route_actuelle": "Route actuelle",
            "point_depart": "Point de départ",
            "destination": "Destination",
            "zone_actuelle": "Zone actuelle",
            "is_electric": "Véhicule électrique",
            "is_priority": "Véhicule prioritaire",
        }

    def __init__(self, *args, **kwargs):
        from parking.models import ChargingStation

        super().__init__(*args, **kwargs)
        self.fields["zone_actuelle"].queryset = Zone.objects.filter(actif=True).order_by("nom")
        self.fields["route_actuelle"].queryset = Route.objects.order_by("nom")
        self.fields["station_preferee"].queryset = ChargingStation.objects.select_related("parking").order_by("code")
        self.apply_bootstrap()

        if self.instance and self.instance.pk:
            if hasattr(self.instance, "electric_profile"):
                ev = self.instance.electric_profile
                self.fields["niveau_batterie"].initial = ev.niveau_batterie
                self.fields["besoin_recharge"].initial = ev.besoin_recharge
                self.fields["autonomie_estimee"].initial = ev.autonomie_estimee
                self.fields["station_preferee"].initial = ev.station_preferee
                self.fields["en_recharge"].initial = ev.en_recharge

            if hasattr(self.instance, "priority_profile"):
                pp = self.instance.priority_profile
                self.fields["service_type"].initial = pp.service_type
                self.fields["niveau_priorite"].initial = pp.niveau_priorite
                self.fields["mission_statut"].initial = pp.mission_statut
                self.fields["passage_prioritaire_active"].initial = pp.passage_prioritaire_active
                self.fields["progression_mission"].initial = pp.progression_mission

    def clean(self):
        cleaned_data = super().clean()
        is_electric = cleaned_data.get("is_electric")
        is_priority = cleaned_data.get("is_priority")

        if is_electric:
            if cleaned_data.get("niveau_batterie") is None:
                self.add_error("niveau_batterie", "Le niveau de batterie est requis pour un véhicule électrique.")
            if cleaned_data.get("autonomie_estimee") is None:
                self.add_error("autonomie_estimee", "L'autonomie estimée est requise pour un véhicule électrique.")

        if is_priority:
            if not cleaned_data.get("service_type"):
                self.add_error("service_type", "Le type de service est requis pour un véhicule prioritaire.")
            if cleaned_data.get("niveau_priorite") is None:
                self.add_error("niveau_priorite", "Le niveau de priorité est requis pour un véhicule prioritaire.")
            if not cleaned_data.get("mission_statut"):
                self.add_error("mission_statut", "Le statut de mission est requis pour un véhicule prioritaire.")
            if cleaned_data.get("progression_mission") is None:
                cleaned_data["progression_mission"] = 0

        return cleaned_data


class PriorityMissionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PriorityMission
        fields = [
            "priority_vehicle_profile",
            "titre",
            "origine",
            "destination",
            "statut",
            "impact_circulation",
            "date_debut",
            "date_fin_prevue",
        ]
        labels = {
            "priority_vehicle_profile": "Véhicule prioritaire",
            "titre": "Titre de la mission",
            "origine": "Origine",
            "destination": "Destination",
            "statut": "Statut",
            "impact_circulation": "Impact sur la circulation",
            "date_debut": "Date de début",
            "date_fin_prevue": "Date de fin prévue",
        }
        widgets = {
            "impact_circulation": forms.Textarea(attrs={"rows": 4}),
            "date_debut": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "date_fin_prevue": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["priority_vehicle_profile"].queryset = PriorityVehicleProfile.objects.select_related(
            "vehicle"
        ).order_by("vehicle__immatriculation")
        self.apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        date_debut = cleaned_data.get("date_debut")
        date_fin_prevue = cleaned_data.get("date_fin_prevue")
        if date_debut and date_fin_prevue and date_fin_prevue <= date_debut:
            raise ValidationError("La date de fin prévue doit être postérieure à la date de début.")
        return cleaned_data