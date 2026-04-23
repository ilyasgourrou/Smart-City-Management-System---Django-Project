from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class VehicleType(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Type de véhicule"
        verbose_name_plural = "Types de véhicules"

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("vehicles:vehicletype_detail", kwargs={"pk": self.pk})


class Vehicle(models.Model):
    ETAT_CHOICES = [
        ("en_route", "En route"),
        ("stationne", "Stationné"),
        ("maintenance", "Maintenance"),
        ("en_panne", "En panne"),
        ("en_recharge", "En recharge"),
        ("indisponible", "Indisponible"),
    ]

    immatriculation = models.CharField(max_length=50, unique=True)
    type_vehicule = models.ForeignKey(
        VehicleType,
        on_delete=models.PROTECT,
        related_name="vehicles",
    )
    etat_actuel = models.CharField(max_length=20, choices=ETAT_CHOICES, default="stationne")
    vitesse_moyenne = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0,
    )
    route_actuelle = models.ForeignKey(
        "traffic.Route",
        on_delete=models.SET_NULL,
        related_name="vehicles",
        null=True,
        blank=True,
    )
    point_depart = models.CharField(max_length=150)
    destination = models.CharField(max_length=150)
    zone_actuelle = models.ForeignKey(
        "core.Zone",
        on_delete=models.SET_NULL,
        related_name="vehicles",
        null=True,
        blank=True,
    )
    is_electric = models.BooleanField(default=False)
    is_priority = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["immatriculation"]
        verbose_name = "Véhicule"
        verbose_name_plural = "Véhicules"

    def __str__(self):
        return f"{self.immatriculation} - {self.type_vehicule.nom}"

    def get_absolute_url(self):
        return reverse("vehicles:vehicle_detail", kwargs={"pk": self.pk})

    def clean(self):
        errors = {}

        if self.vitesse_moyenne is not None and self.vitesse_moyenne < 0:
            errors["vitesse_moyenne"] = "La vitesse moyenne doit être positive ou nulle."

        if not self.point_depart:
            errors["point_depart"] = "Le point de départ est obligatoire."

        if not self.destination:
            errors["destination"] = "La destination est obligatoire."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.immatriculation = self.immatriculation.upper().strip()
        super().save(*args, **kwargs)

    @property
    def electric_profile_exists(self):
        return hasattr(self, "electric_profile")

    @property
    def priority_profile_exists(self):
        return hasattr(self, "priority_profile")


class ElectricVehicleProfile(models.Model):
    vehicle = models.OneToOneField(
        Vehicle,
        on_delete=models.CASCADE,
        related_name="electric_profile",
    )
    niveau_batterie = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    besoin_recharge = models.BooleanField(default=False)
    autonomie_estimee = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Autonomie estimée en kilomètres.",
    )
    station_preferee = models.ForeignKey(
        "parking.ChargingStation",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="preferred_by_vehicles",
    )
    en_recharge = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Profil véhicule électrique"
        verbose_name_plural = "Profils véhicules électriques"

    def __str__(self):
        return f"Profil électrique - {self.vehicle.immatriculation}"

    def clean(self):
        errors = {}

        if not self.vehicle.is_electric:
            errors["vehicle"] = "Le véhicule associé doit être électrique."

        if self.niveau_batterie < 0 or self.niveau_batterie > 100:
            errors["niveau_batterie"] = "Le niveau de batterie doit être compris entre 0 et 100."

        if self.autonomie_estimee < 0:
            errors["autonomie_estimee"] = "L'autonomie estimée doit être positive ou nulle."

        if errors:
            raise ValidationError(errors)


class PriorityVehicleProfile(models.Model):
    SERVICE_CHOICES = [
        ("ambulance", "Ambulance"),
        ("pompiers", "Pompiers"),
        ("police", "Police"),
    ]

    MISSION_STATUS_CHOICES = [
        ("attente", "En attente"),
        ("en_cours", "En cours"),
        ("terminee", "Terminée"),
        ("suspendue", "Suspendue"),
    ]

    vehicle = models.OneToOneField(
        Vehicle,
        on_delete=models.CASCADE,
        related_name="priority_profile",
    )
    service_type = models.CharField(max_length=20, choices=SERVICE_CHOICES)
    niveau_priorite = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="1 = faible, 5 = critique",
    )
    mission_statut = models.CharField(
        max_length=20,
        choices=MISSION_STATUS_CHOICES,
        default="attente",
    )
    passage_prioritaire_active = models.BooleanField(default=False)
    progression_mission = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        verbose_name = "Profil véhicule prioritaire"
        verbose_name_plural = "Profils véhicules prioritaires"

    def __str__(self):
        return f"Profil prioritaire - {self.vehicle.immatriculation}"

    def clean(self):
        errors = {}

        if not self.vehicle.is_priority:
            errors["vehicle"] = "Le véhicule associé doit être prioritaire."

        if self.progression_mission < 0 or self.progression_mission > 100:
            errors["progression_mission"] = "La progression doit être comprise entre 0 et 100."

        if errors:
            raise ValidationError(errors)


class PriorityMission(models.Model):
    STATUT_CHOICES = [
        ("planifiee", "Planifiée"),
        ("en_cours", "En cours"),
        ("terminee", "Terminée"),
        ("annulee", "Annulée"),
    ]

    priority_vehicle_profile = models.ForeignKey(
        PriorityVehicleProfile,
        on_delete=models.CASCADE,
        related_name="missions",
    )
    titre = models.CharField(max_length=150)
    origine = models.CharField(max_length=150)
    destination = models.CharField(max_length=150)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="planifiee")
    impact_circulation = models.TextField(blank=True)
    date_debut = models.DateTimeField()
    date_fin_prevue = models.DateTimeField()

    class Meta:
        ordering = ["-date_debut"]
        verbose_name = "Mission prioritaire"
        verbose_name_plural = "Missions prioritaires"

    def __str__(self):
        return f"{self.titre} - {self.priority_vehicle_profile.vehicle.immatriculation}"

    def get_absolute_url(self):
        return reverse("vehicles:prioritymission_detail", kwargs={"pk": self.pk})

    def clean(self):
        errors = {}

        if self.date_fin_prevue <= self.date_debut:
            errors["date_fin_prevue"] = "La date de fin prévue doit être postérieure à la date de début."

        if errors:
            raise ValidationError(errors)
