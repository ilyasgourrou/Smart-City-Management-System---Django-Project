from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from traffic.models import Route
from vehicles.models import Vehicle
from .models import Incident, IncidentRouteImpact, IncidentVehicleImpact


class IncidentForm(BootstrapFormMixin, forms.ModelForm):
    routes_impactees = forms.ModelMultipleChoiceField(
        required=False,
        queryset=Route.objects.none(),
        label="Routes impactées",
        widget=forms.SelectMultiple(attrs={"size": 8}),
    )
    vehicules_impactes = forms.ModelMultipleChoiceField(
        required=False,
        queryset=Vehicle.objects.none(),
        label="Véhicules impactés",
        widget=forms.SelectMultiple(attrs={"size": 8}),
    )
    niveau_impact_global = forms.ChoiceField(
        required=False,
        choices=[("", "---------")] + IncidentRouteImpact.IMPACT_CHOICES,
        label="Niveau d'impact global sur les routes",
    )
    route_bloquee_global = forms.BooleanField(
        required=False,
        label="Routes bloquées",
    )
    impact_vehicle_type = forms.ChoiceField(
        required=False,
        choices=[("", "---------")] + IncidentVehicleImpact.IMPACT_TYPE_CHOICES,
        label="Type d'impact sur les véhicules",
    )

    class Meta:
        model = Incident
        fields = [
            "titre",
            "type_incident",
            "date_heure",
            "localisation",
            "gravite",
            "duree_estimee",
            "statut",
            "description",
        ]
        labels = {
            "titre": "Titre de l'incident",
            "type_incident": "Type d'incident",
            "date_heure": "Date et heure",
            "localisation": "Localisation",
            "gravite": "Gravité",
            "duree_estimee": "Durée estimée (minutes)",
            "statut": "Statut",
            "description": "Description",
        }
        widgets = {
            "date_heure": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["routes_impactees"].queryset = Route.objects.select_related("zone").order_by("nom")
        self.fields["vehicules_impactes"].queryset = Vehicle.objects.select_related("type_vehicule").order_by("immatriculation")
        self.apply_bootstrap()

        if self.instance and self.instance.pk:
            self.fields["routes_impactees"].initial = self.instance.route_impacts.values_list(
                "route_id", flat=True
            )
            self.fields["vehicules_impactes"].initial = self.instance.vehicle_impacts.values_list(
                "vehicle_id", flat=True
            )
            first_route_impact = self.instance.route_impacts.first()
            first_vehicle_impact = self.instance.vehicle_impacts.first()

            if first_route_impact:
                self.fields["niveau_impact_global"].initial = first_route_impact.niveau_impact
                self.fields["route_bloquee_global"].initial = first_route_impact.route_bloquee

            if first_vehicle_impact:
                self.fields["impact_vehicle_type"].initial = first_vehicle_impact.impact_type

    def clean(self):
        cleaned_data = super().clean()
        routes_impactees = cleaned_data.get("routes_impactees")
        vehicules_impactes = cleaned_data.get("vehicules_impactes")
        niveau_impact_global = cleaned_data.get("niveau_impact_global")
        impact_vehicle_type = cleaned_data.get("impact_vehicle_type")

        if routes_impactees and not niveau_impact_global:
            self.add_error(
                "niveau_impact_global",
                "Veuillez renseigner le niveau d'impact pour les routes sélectionnées.",
            )

        if vehicules_impactes and not impact_vehicle_type:
            self.add_error(
                "impact_vehicle_type",
                "Veuillez renseigner le type d'impact pour les véhicules sélectionnés.",
            )

        return cleaned_data