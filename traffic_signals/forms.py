from django import forms
from core.forms import BootstrapFormMixin
from traffic.models import Intersection
from .models import TrafficLight


class TrafficLightForm(BootstrapFormMixin, forms.ModelForm):
    commentaire_changement = forms.CharField(
        required=False,
        label="Commentaire du changement",
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    class Meta:
        model = TrafficLight
        fields = [
            "code",
            "intersection",
            "etat_actuel",
            "duree_cycle",
            "mode_fonctionnement",
            "actif",
        ]
        labels = {
            "code": "Code du feu",
            "intersection": "Intersection",
            "etat_actuel": "État actuel",
            "duree_cycle": "Durée du cycle (secondes)",
            "mode_fonctionnement": "Mode de fonctionnement",
            "actif": "Feu actif",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["intersection"].queryset = Intersection.objects.select_related("zone").order_by("nom")
        self.apply_bootstrap()