from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Incident(models.Model):
    TYPE_CHOICES = [
        ("accident", "Accident"),
        ("route_bloquee", "Route bloquée"),
        ("congestion", "Congestion"),
        ("travaux", "Travaux"),
        ("urgence", "Urgence"),
    ]

    GRAVITE_CHOICES = [
        ("faible", "Faible"),
        ("moyenne", "Moyenne"),
        ("elevee", "Élevée"),
        ("critique", "Critique"),
    ]

    STATUT_CHOICES = [
        ("actif", "Actif"),
        ("en_cours", "En cours de traitement"),
        ("resolu", "Résolu"),
    ]

    titre = models.CharField(max_length=150)
    type_incident = models.CharField(max_length=20, choices=TYPE_CHOICES)
    date_heure = models.DateTimeField()
    localisation = models.CharField(max_length=200)
    gravite = models.CharField(max_length=20, choices=GRAVITE_CHOICES)
    duree_estimee = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Durée estimée en minutes.",
    )
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="actif")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-date_heure"]
        verbose_name = "Incident"
        verbose_name_plural = "Incidents"

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse("incidents:incident_detail", kwargs={"pk": self.pk})

    @property
    def is_active(self):
        return self.statut in {"actif", "en_cours"}

    @property
    def impacted_routes_count(self):
        return self.route_impacts.count()

    @property
    def impacted_vehicles_count(self):
        return self.vehicle_impacts.count()


class IncidentRouteImpact(models.Model):
    IMPACT_CHOICES = [
        ("faible", "Faible"),
        ("moyen", "Moyen"),
        ("fort", "Fort"),
        ("critique", "Critique"),
    ]

    incident = models.ForeignKey(
        Incident,
        on_delete=models.CASCADE,
        related_name="route_impacts",
    )
    route = models.ForeignKey(
        "traffic.Route",
        on_delete=models.CASCADE,
        related_name="incident_impacts",
    )
    niveau_impact = models.CharField(max_length=20, choices=IMPACT_CHOICES, default="moyen")
    route_bloquee = models.BooleanField(default=False)
    commentaire = models.TextField(blank=True)

    class Meta:
        unique_together = ("incident", "route")
        verbose_name = "Impact incident sur route"
        verbose_name_plural = "Impacts incidents sur routes"

    def __str__(self):
        return f"{self.incident.titre} → {self.route.nom}"

    def clean(self):
        if self.route_bloquee and self.niveau_impact == "faible":
            raise ValidationError(
                {"niveau_impact": "Une route bloquée ne peut pas avoir un impact faible."}
            )


class IncidentVehicleImpact(models.Model):
    IMPACT_TYPE_CHOICES = [
        ("ralenti", "Ralenti"),
        ("reroute", "Rerouté"),
        ("immobilise", "Immobilisé"),
        ("retarde", "Retardé"),
        ("priorite_interrompue", "Priorité interrompue"),
    ]

    incident = models.ForeignKey(
        Incident,
        on_delete=models.CASCADE,
        related_name="vehicle_impacts",
    )
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.CASCADE,
        related_name="incident_impacts",
    )
    impact_type = models.CharField(max_length=30, choices=IMPACT_TYPE_CHOICES)
    commentaire = models.TextField(blank=True)

    class Meta:
        unique_together = ("incident", "vehicle")
        verbose_name = "Impact incident sur véhicule"
        verbose_name_plural = "Impacts incidents sur véhicules"

    def __str__(self):
        return f"{self.incident.titre} → {self.vehicle.immatriculation}"


