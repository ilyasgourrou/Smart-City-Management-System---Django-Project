from django.contrib import admin
from .models import Intersection, Route, RouteIntersection


class RouteIntersectionInline(admin.TabularInline):
    model = RouteIntersection
    extra = 1


@admin.register(Intersection)
class IntersectionAdmin(admin.ModelAdmin):
    list_display = ("nom", "code", "zone", "statut", "latitude", "longitude")
    list_filter = ("zone", "statut")
    search_fields = ("nom", "code")
    ordering = ("nom",)


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "code",
        "zone",
        "longueur",
        "limitation_vitesse",
        "sens_circulation",
        "nombre_voies",
        "etat",
        "active_incidents_count",
    )
    list_filter = ("zone", "etat", "sens_circulation")
    search_fields = ("nom", "code", "description")
    ordering = ("nom",)
    inlines = [RouteIntersectionInline]


@admin.register(RouteIntersection)
class RouteIntersectionAdmin(admin.ModelAdmin):
    list_display = ("route", "intersection", "ordre", "type_connexion")
    list_filter = ("type_connexion", "route__zone")
    search_fields = ("route__nom", "route__code", "intersection__nom", "intersection__code")
    ordering = ("route", "ordre")
