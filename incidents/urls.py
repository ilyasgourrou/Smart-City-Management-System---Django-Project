from django.urls import path
from .views import (
    ActiveIncidentListView,
    DisruptedRoutesListView,
    ImpactedVehiclesListView,
    IncidentCreateView,
    IncidentDeleteView,
    IncidentDetailView,
    IncidentListView,
    IncidentUpdateView,
)

app_name = "incidents"

urlpatterns = [
    path("", IncidentListView.as_view(), name="incident_list"),
    path("actifs/", ActiveIncidentListView.as_view(), name="active_incidents"),
    path("routes-perturbees/", DisruptedRoutesListView.as_view(), name="disrupted_routes"),
    path("vehicules-impactes/", ImpactedVehiclesListView.as_view(), name="impacted_vehicles"),
    path("add/", IncidentCreateView.as_view(), name="incident_add"),
    path("<int:pk>/", IncidentDetailView.as_view(), name="incident_detail"),
    path("<int:pk>/edit/", IncidentUpdateView.as_view(), name="incident_edit"),
    path("<int:pk>/delete/", IncidentDeleteView.as_view(), name="incident_delete"),
]