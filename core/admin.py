from django.contrib import admin
from .models import Zone


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ("nom", "type_zone", "actif", "total_routes", "total_intersections")
    list_filter = ("type_zone", "actif")
    search_fields = ("nom", "description")
    ordering = ("nom",)
