from django.contrib import admin
from .models import Incident, IncidentRouteImpact, IncidentVehicleImpact


class IncidentRouteImpactInline(admin.TabularInline):
    model = IncidentRouteImpact
    extra = 1


class IncidentVehicleImpactInline(admin.TabularInline):
    model = IncidentVehicleImpact
    extra = 1


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        "titre",
        "type_incident",
        "date_heure",
        "localisation",
        "gravite",
        "duree_estimee",
        "statut",
        "impacted_routes_count",
        "impacted_vehicles_count",
    )
    list_filter = ("type_incident", "gravite", "statut")
    search_fields = ("titre", "localisation", "description")
    ordering = ("-date_heure",)
    inlines = [IncidentRouteImpactInline, IncidentVehicleImpactInline]


@admin.register(IncidentRouteImpact)
class IncidentRouteImpactAdmin(admin.ModelAdmin):
    list_display = ("incident", "route", "niveau_impact", "route_bloquee")
    list_filter = ("niveau_impact", "route_bloquee", "route__zone")
    search_fields = ("incident__titre", "route__nom", "route__code")
    ordering = ("incident", "route")


@admin.register(IncidentVehicleImpact)
class IncidentVehicleImpactAdmin(admin.ModelAdmin):
    list_display = ("incident", "vehicle", "impact_type")
    list_filter = ("impact_type",)
    search_fields = ("incident__titre", "vehicle__immatriculation")
    ordering = ("incident", "vehicle")
