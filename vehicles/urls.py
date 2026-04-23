from django.urls import path
from .views import (
    OngoingPriorityMissionListView,
    PriorityMissionCreateView,
    PriorityMissionDeleteView,
    PriorityMissionDetailView,
    PriorityMissionListView,
    PriorityMissionUpdateView,
    VehicleCreateView,
    VehicleDeleteView,
    VehicleDetailView,
    VehicleListView,
    VehicleTypeCreateView,
    VehicleTypeDeleteView,
    VehicleTypeDetailView,
    VehicleTypeListView,
    VehicleTypeUpdateView,
    VehicleUpdateView,
)

app_name = "vehicles"

urlpatterns = [
    path("types/", VehicleTypeListView.as_view(), name="vehicletype_list"),
    path("types/add/", VehicleTypeCreateView.as_view(), name="vehicletype_add"),
    path("types/<int:pk>/", VehicleTypeDetailView.as_view(), name="vehicletype_detail"),
    path("types/<int:pk>/edit/", VehicleTypeUpdateView.as_view(), name="vehicletype_edit"),
    path("types/<int:pk>/delete/", VehicleTypeDeleteView.as_view(), name="vehicletype_delete"),

    path("", VehicleListView.as_view(), name="vehicle_list"),
    path("add/", VehicleCreateView.as_view(), name="vehicle_add"),
    path("<int:pk>/", VehicleDetailView.as_view(), name="vehicle_detail"),
    path("<int:pk>/edit/", VehicleUpdateView.as_view(), name="vehicle_edit"),
    path("<int:pk>/delete/", VehicleDeleteView.as_view(), name="vehicle_delete"),

    path("missions/", PriorityMissionListView.as_view(), name="prioritymission_list"),
    path("missions/en-cours/", OngoingPriorityMissionListView.as_view(), name="prioritymission_ongoing"),
    path("missions/add/", PriorityMissionCreateView.as_view(), name="prioritymission_add"),
    path("missions/<int:pk>/", PriorityMissionDetailView.as_view(), name="prioritymission_detail"),
    path("missions/<int:pk>/edit/", PriorityMissionUpdateView.as_view(), name="prioritymission_edit"),
    path("missions/<int:pk>/delete/", PriorityMissionDeleteView.as_view(), name="prioritymission_delete"),
]