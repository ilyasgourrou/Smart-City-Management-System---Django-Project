from django import forms
from .models import Zone


class BootstrapFormMixin:
    """
    Ajoute automatiquement les classes Bootstrap 5 aux widgets des formulaires.
    """

    def apply_bootstrap(self):
        for _, field in self.fields.items():
            current_class = field.widget.attrs.get("class", "")

            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = f"{current_class} form-check-input".strip()
            elif isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs["class"] = f"{current_class} form-select".strip()
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs["class"] = f"{current_class} form-control".strip()
                field.widget.attrs.setdefault("rows", 4)
            else:
                field.widget.attrs["class"] = f"{current_class} form-control".strip()


class ZoneForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Zone
        fields = ["nom", "description", "type_zone", "actif"]
        labels = {
            "nom": "Nom de la zone",
            "description": "Description",
            "type_zone": "Type de zone",
            "actif": "Zone active",
        }
        widgets = {
            "description": forms.Textarea(attrs={"placeholder": "Description de la zone"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()