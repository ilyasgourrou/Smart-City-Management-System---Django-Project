from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Intersection(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("maintenance", "Maintenance"),
        ("inactive", "Inactive"),
    ]

    nom = models.CharField(max_length=120)
    code = models.CharField(max_length=50, unique=True)
    zone = models.ForeignKey(
        "core.Zone",
        on_delete=models.CASCADE,
        related_name="intersections",
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")

    class Meta:
        ordering = ["nom"]
        verbose_name = "Intersection"
        verbose_name_plural = "Intersections"

    def __str__(self):
        return f"{self.nom} ({self.code})"

    def get_absolute_url(self):
        return reverse("traffic:intersection_detail", kwargs={"pk": self.pk})


class Route(models.Model):
    SENS_CHOICES = [
        ("double", "Double sens"),
        ("aller", "Sens unique aller"),
        ("retour", "Sens unique retour"),
    ]

    ETAT_CHOICES = [
        ("fluide", "Fluide"),
        ("ralentie", "Ralentie"),
        ("perturbee", "Perturbée"),
        ("bloquee", "Bloquée"),
        ("travaux", "Travaux"),
    ]

    nom = models.CharField(max_length=120)
    code = models.CharField(max_length=50, unique=True)
    zone = models.ForeignKey(
        "core.Zone",
        on_delete=models.CASCADE,
        related_name="routes",
    )
    longueur = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Longueur en kilomètres.",
    )
    limitation_vitesse = models.PositiveIntegerField(help_text="Limitation en km/h.")
    sens_circulation = models.CharField(
        max_length=20,
        choices=SENS_CHOICES,
        default="double",
    )
    nombre_voies = models.PositiveIntegerField()
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default="fluide")
    description = models.TextField(blank=True)
    intersections = models.ManyToManyField(
        Intersection,
        through="RouteIntersection",
        related_name="routes",
        blank=True,
    )

    class Meta:
        ordering = ["nom"]
        verbose_name = "Route"
        verbose_name_plural = "Routes"

    def __str__(self):
        return f"{self.nom} ({self.code})"

    def get_absolute_url(self):
        return reverse("traffic:route_detail", kwargs={"pk": self.pk})

    def clean(self):
        errors = {}

        if self.limitation_vitesse <= 0:
            errors["limitation_vitesse"] = "La limitation de vitesse doit être supérieure à 0."

        if self.nombre_voies <= 0:
            errors["nombre_voies"] = "Le nombre de voies doit être supérieur à 0."

        if self.longueur <= 0:
            errors["longueur"] = "La longueur doit être supérieure à 0."

        if errors:
            raise ValidationError(errors)

    @property
    def is_perturbed(self):
        if self.etat in {"perturbee", "bloquee", "travaux"}:
            return True

        return self.incident_impacts.filter(
            incident__statut__in=["actif", "en_cours"]
        ).exists()

    @property
    def active_incidents_count(self):
        return self.incident_impacts.filter(
            incident__statut__in=["actif", "en_cours"]
        ).count()


class RouteIntersection(models.Model):
    TYPE_CONNEXION_CHOICES = [
        ("directe", "Directe"),
        ("principale", "Principale"),
        ("secondaire", "Secondaire"),
    ]

    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name="route_intersections",
    )
    intersection = models.ForeignKey(
        Intersection,
        on_delete=models.CASCADE,
        related_name="route_intersections",
    )
    ordre = models.PositiveIntegerField(default=1)
    type_connexion = models.CharField(
        max_length=20,
        choices=TYPE_CONNEXION_CHOICES,
        default="directe",
    )

    class Meta:
        ordering = ["ordre"]
        unique_together = ("route", "intersection")
        verbose_name = "Connexion route-intersection"
        verbose_name_plural = "Connexions route-intersection"

    def __str__(self):
        return f"{self.route.nom} → {self.intersection.nom} (ordre {self.ordre})"

    def clean(self):
        if self.ordre <= 0:
            raise ValidationError({"ordre": "L'ordre doit être supérieur à 0."})
