from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Parking(models.Model):
    nom = models.CharField(max_length=120, unique=True)
    zone = models.ForeignKey(
        "core.Zone",
        on_delete=models.CASCADE,
        related_name="parkings",
    )
    capacite = models.PositiveIntegerField()
    places_occupees = models.PositiveIntegerField(default=0)
    tarif_horaire = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    actif = models.BooleanField(default=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Parking"
        verbose_name_plural = "Parkings"

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("parking:parking_detail", kwargs={"pk": self.pk})

    def clean(self):
        errors = {}

        if self.capacite <= 0:
            errors["capacite"] = "La capacité doit être supérieure à 0."

        if self.places_occupees > self.capacite:
            errors["places_occupees"] = "Les places occupées ne peuvent pas dépasser la capacité."

        if errors:
            raise ValidationError(errors)

    @property
    def places_disponibles(self):
        return max(self.capacite - self.places_occupees, 0)

    @property
    def taux_occupation(self):
        if self.capacite == 0:
            return 0
        return round((self.places_occupees / self.capacite) * 100, 2)

    @property
    def is_saturated(self):
        return self.places_occupees >= self.capacite


class ChargingStation(models.Model):
    STATUT_CHOICES = [
        ("disponible", "Disponible"),
        ("occupee", "Occupée"),
        ("maintenance", "Maintenance"),
        ("hors_service", "Hors service"),
    ]

    parking = models.ForeignKey(
        Parking,
        on_delete=models.CASCADE,
        related_name="stations",
    )
    code = models.CharField(max_length=50, unique=True)
    puissance = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0.1)],
        help_text="Puissance en kW.",
    )
    disponible = models.BooleanField(default=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="disponible")

    class Meta:
        ordering = ["code"]
        verbose_name = "Borne de recharge"
        verbose_name_plural = "Bornes de recharge"

    def __str__(self):
        return f"{self.code} - {self.parking.nom}"

    def get_absolute_url(self):
        return reverse("parking:chargingstation_detail", kwargs={"pk": self.pk})

    def clean(self):
        if self.statut in {"occupee", "maintenance", "hors_service"} and self.disponible:
            raise ValidationError({"disponible": "Une borne non disponible ne peut pas être marquée disponible."})


class ChargingSession(models.Model):
    STATUT_CHOICES = [
        ("planifiee", "Planifiée"),
        ("active", "Active"),
        ("terminee", "Terminée"),
        ("annulee", "Annulée"),
    ]

    station = models.ForeignKey(
        ChargingStation,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.CASCADE,
        related_name="charging_sessions",
    )
    heure_debut = models.DateTimeField()
    heure_fin_prevue = models.DateTimeField()
    duree_estimee = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Durée estimée en minutes.",
    )
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="planifiee")

    class Meta:
        ordering = ["-heure_debut"]
        verbose_name = "Session de recharge"
        verbose_name_plural = "Sessions de recharge"

    def __str__(self):
        return f"{self.vehicle.immatriculation} sur {self.station.code}"

    def get_absolute_url(self):
        return reverse("parking:chargingsession_detail", kwargs={"pk": self.pk})

    def clean(self):
        errors = {}

        if not self.vehicle.is_electric:
            errors["vehicle"] = "Seul un véhicule électrique peut avoir une session de recharge."

        if self.heure_fin_prevue <= self.heure_debut:
            errors["heure_fin_prevue"] = "L'heure de fin prévue doit être postérieure à l'heure de début."

        if self.duree_estimee <= 0:
            errors["duree_estimee"] = "La durée estimée doit être supérieure à 0."

        if errors:
            raise ValidationError(errors)