from django.contrib import admin

from .models import ChargingSession, ChargingStation, Parking


class ChargingStationInline(admin.TabularInline):
    model = ChargingStation
    extra = 1


@admin.register(Parking)
class ParkingAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "zone",
        "capacite",
        "places_occupees",
        "places_disponibles",
        "taux_occupation",
        "tarif_horaire",
        "actif",
    )
    list_filter = ("zone", "actif")
    search_fields = ("nom", "zone__nom")
    ordering = ("nom",)
    inlines = [ChargingStationInline]


@admin.register(ChargingStation)
class ChargingStationAdmin(admin.ModelAdmin):
    list_display = ("code", "parking", "puissance", "disponible", "statut")
    list_filter = ("statut", "disponible", "parking__zone")
    search_fields = ("code", "parking__nom")
    ordering = ("code",)


@admin.register(ChargingSession)
class ChargingSessionAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "station",
        "heure_debut",
        "heure_fin_prevue",
        "duree_estimee",
        "statut",
    )
    list_filter = ("statut", "station__parking__zone")
    search_fields = ("vehicle__immatriculation", "station__code")
    ordering = ("-heure_debut",)
