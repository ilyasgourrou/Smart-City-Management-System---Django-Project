from django.db import models


from django.urls import reverse


class Zone(models.Model):
    TYPE_CHOICES = [
        ("residential", "Résidentielle"),
        ("business", "Commerciale"),
        ("industrial", "Industrielle"),
        ("mixed", "Mixte"),
        ("public", "Publique"),
    ]

    nom = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    type_zone = models.CharField(max_length=20, choices=TYPE_CHOICES, default="mixed")
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Zone"
        verbose_name_plural = "Zones"

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("core:zone_detail", kwargs={"pk": self.pk})

    @property
    def total_routes(self):
        return self.routes.count()

    @property
    def total_intersections(self):
        return self.intersections.count()

    @property
    def total_parkings(self):
        return self.parkings.count()
