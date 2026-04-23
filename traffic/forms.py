from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from core.models import Zone
from .models import Intersection, Route, RouteIntersection


class IntersectionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Intersection
        fields = ["nom", "code", "zone", "latitude", "longitude", "statut"]
        labels = {
            "nom": "Nom de l'intersection",
            "code": "Code",
            "zone": "Zone",
            "latitude": "Latitude",
            "longitude": "Longitude",
            "statut": "Statut",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["zone"].queryset = Zone.objects.filter(actif=True).order_by("nom")
        self.apply_bootstrap()


class RouteForm(BootstrapFormMixin, forms.ModelForm):
    intersections = forms.ModelMultipleChoiceField(
        queryset=Intersection.objects.none(),
        label="Intersections liées",
        help_text="Sélectionnez au moins une intersection pour la route.",
        widget=forms.SelectMultiple(attrs={"size": 8}),
    )

    class Meta:
        model = Route
        fields = [
            "nom",
            "code",
            "zone",
            "longueur",
            "limitation_vitesse",
            "sens_circulation",
            "nombre_voies",
            "etat",
            "description",
        ]
        labels = {
            "nom": "Nom de la route",
            "code": "Code",
            "zone": "Zone",
            "longueur": "Longueur (km)",
            "limitation_vitesse": "Limitation de vitesse (km/h)",
            "sens_circulation": "Sens de circulation",
            "nombre_voies": "Nombre de voies",
            "etat": "État",
            "description": "Description",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["zone"].queryset = Zone.objects.filter(actif=True).order_by("nom")
        self.fields["intersections"].queryset = Intersection.objects.select_related("zone").order_by(
            "zone__nom", "nom"
        )
        if self.instance and self.instance.pk:
            self.fields["intersections"].initial = self.instance.intersections.all()
        self.apply_bootstrap()

    def clean_intersections(self):
        intersections = self.cleaned_data.get("intersections")
        if not intersections:
            raise ValidationError("Une route doit être liée à au moins une intersection.")
        return intersections

    def save_intersections(self, route):
        selected_intersections = list(self.cleaned_data.get("intersections", []))

        route.route_intersections.exclude(
            intersection__in=selected_intersections
        ).delete()

        for index, intersection in enumerate(selected_intersections, start=1):
            relation, created = RouteIntersection.objects.get_or_create(
                route=route,
                intersection=intersection,
                defaults={
                    "ordre": index,
                    "type_connexion": "directe",
                },
            )
            if not created:
                relation.ordre = index
                relation.save(update_fields=["ordre"])


class RouteIntersectionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = RouteIntersection
        fields = ["route", "intersection", "ordre", "type_connexion"]
        labels = {
            "route": "Route",
            "intersection": "Intersection",
            "ordre": "Ordre",
            "type_connexion": "Type de connexion",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()