from django.contrib import admin
from .models import (
    ElectricVehicleProfile,
    PriorityMission,
    PriorityVehicleProfile,
    Vehicle,
    VehicleType,
)


class ElectricVehicleProfileInline(admin.StackedInline):
    model = ElectricVehicleProfile
    extra = 0


class PriorityVehicleProfileInline(admin.StackedInline):
    model = PriorityVehicleProfile
    extra = 0


@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ("nom", "description")
    search_fields = ("nom", "description")
    ordering = ("nom",)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "immatriculation",
        "type_vehicule",
        "etat_actuel",
        "route_actuelle",
        "zone_actuelle",
        "is_electric",
        "is_priority",
        "date_creation",
    )
    list_filter = ("type_vehicule", "etat_actuel", "is_electric", "is_priority", "zone_actuelle")
    search_fields = ("immatriculation", "point_depart", "destination")
    ordering = ("immatriculation",)
    inlines = [ElectricVehicleProfileInline, PriorityVehicleProfileInline]


@admin.register(ElectricVehicleProfile)
class ElectricVehicleProfileAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "niveau_batterie",
        "besoin_recharge",
        "autonomie_estimee",
        "station_preferee",
        "en_recharge",
    )
    list_filter = ("besoin_recharge", "en_recharge")
    search_fields = ("vehicle__immatriculation",)


@admin.register(PriorityVehicleProfile)
class PriorityVehicleProfileAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "service_type",
        "niveau_priorite",
        "mission_statut",
        "passage_prioritaire_active",
        "progression_mission",
    )
    list_filter = ("service_type", "mission_statut", "passage_prioritaire_active")
    search_fields = ("vehicle__immatriculation",)


@admin.register(PriorityMission)
class PriorityMissionAdmin(admin.ModelAdmin):
    list_display = (
        "titre",
        "priority_vehicle_profile",
        "statut",
        "origine",
        "destination",
        "date_debut",
        "date_fin_prevue",
    )
    list_filter = ("statut",)
    search_fields = (
        "titre",
        "origine",
        "destination",
        "priority_vehicle_profile__vehicle__immatriculation",
    )
    ordering = ("-date_debut",)
