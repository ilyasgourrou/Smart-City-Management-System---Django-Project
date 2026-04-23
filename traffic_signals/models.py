from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class TrafficLight(models.Model):
    ETAT_CHOICES = [
        ("rouge", "Rouge"),
        ("orange", "Orange"),
        ("vert", "Vert"),
    ]

    MODE_CHOICES = [
        ("fixe", "Fixe"),
        ("adaptatif", "Adaptatif"),
    ]

    code = models.CharField(max_length=50, unique=True)
    intersection = models.ForeignKey(
        "traffic.Intersection",
        on_delete=models.CASCADE,
        related_name="traffic_lights",
    )
    etat_actuel = models.CharField(max_length=10, choices=ETAT_CHOICES, default="rouge")
    duree_cycle = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Durée du cycle en secondes.",
    )
    mode_fonctionnement = models.CharField(
        max_length=20,
        choices=MODE_CHOICES,
        default="fixe",
    )
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "Feu de circulation"
        verbose_name_plural = "Feux de circulation"

    def __str__(self):
        return f"{self.code} - {self.intersection.nom}"

    def get_absolute_url(self):
        return reverse("traffic_signals:trafficlight_detail", kwargs={"pk": self.pk})

    def clean(self):
        if self.duree_cycle <= 0:
            raise ValidationError({"duree_cycle": "La durée du cycle doit être supérieure à 0."})

    @property
    def impact_fluidite(self):
        if self.etat_actuel == "vert":
            return "Fluidité bonne"
        if self.etat_actuel == "orange":
            return "Fluidité modérée"
        return "Arrêt / attente"


class TrafficLightStateHistory(models.Model):
    traffic_light = models.ForeignKey(
        TrafficLight,
        on_delete=models.CASCADE,
        related_name="state_history",
    )
    ancien_etat = models.CharField(max_length=10, choices=TrafficLight.ETAT_CHOICES)
    nouvel_etat = models.CharField(max_length=10, choices=TrafficLight.ETAT_CHOICES)
    date_changement = models.DateTimeField(auto_now_add=True)
    commentaire = models.TextField(blank=True)

    class Meta:
        ordering = ["-date_changement"]
        verbose_name = "Historique de changement de feu"
        verbose_name_plural = "Historique des changements de feux"

    def __str__(self):
        return f"{self.traffic_light.code} : {self.ancien_etat} → {self.nouvel_etat}"
