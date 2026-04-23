from django.contrib import admin
from .models import TrafficLight, TrafficLightStateHistory


class TrafficLightStateHistoryInline(admin.TabularInline):
    model = TrafficLightStateHistory
    extra = 0
    readonly_fields = ("ancien_etat", "nouvel_etat", "date_changement", "commentaire")
    can_delete = False


@admin.register(TrafficLight)
class TrafficLightAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "intersection",
        "etat_actuel",
        "duree_cycle",
        "mode_fonctionnement",
        "actif",
        "impact_fluidite",
    )
    list_filter = ("etat_actuel", "mode_fonctionnement", "actif", "intersection__zone")
    search_fields = ("code", "intersection__nom", "intersection__code")
    ordering = ("code",)
    inlines = [TrafficLightStateHistoryInline]


@admin.register(TrafficLightStateHistory)
class TrafficLightStateHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "traffic_light",
        "ancien_etat",
        "nouvel_etat",
        "date_changement",
    )
    list_filter = ("ancien_etat", "nouvel_etat", "traffic_light__intersection__zone")
    search_fields = ("traffic_light__code", "commentaire")
    ordering = ("-date_changement",)
