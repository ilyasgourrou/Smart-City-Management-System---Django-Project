from django.urls import path
from .views import (
    AvailableParkingListView,
    ChargingSessionCreateView,
    ChargingSessionDeleteView,
    ChargingSessionDetailView,
    ChargingSessionListView,
    ChargingSessionUpdateView,
    ChargingStationCreateView,
    ChargingStationDeleteView,
    ChargingStationDetailView,
    ChargingStationListView,
    ChargingStationUpdateView,
    ChargingVehiclesListView,
    ParkingCreateView,
    ParkingDeleteView,
    ParkingDetailView,
    ParkingListView,
    ParkingUpdateView,
    SaturatedParkingListView,
)

app_name = "parking"

urlpatterns = [
    path("", ParkingListView.as_view(), name="parking_list"),
    path("satures/", SaturatedParkingListView.as_view(), name="saturated_parkings"),
    path("disponibles/", AvailableParkingListView.as_view(), name="available_parkings"),
    path("add/", ParkingCreateView.as_view(), name="parking_add"),
    path("<int:pk>/", ParkingDetailView.as_view(), name="parking_detail"),
    path("<int:pk>/edit/", ParkingUpdateView.as_view(), name="parking_edit"),
    path("<int:pk>/delete/", ParkingDeleteView.as_view(), name="parking_delete"),

    path("stations/", ChargingStationListView.as_view(), name="chargingstation_list"),
    path("stations/add/", ChargingStationCreateView.as_view(), name="chargingstation_add"),
    path("stations/<int:pk>/", ChargingStationDetailView.as_view(), name="chargingstation_detail"),
    path("stations/<int:pk>/edit/", ChargingStationUpdateView.as_view(), name="chargingstation_edit"),
    path("stations/<int:pk>/delete/", ChargingStationDeleteView.as_view(), name="chargingstation_delete"),

    path("sessions/", ChargingSessionListView.as_view(), name="chargingsession_list"),
    path("sessions/en-recharge/", ChargingVehiclesListView.as_view(), name="charging_vehicles"),
    path("sessions/add/", ChargingSessionCreateView.as_view(), name="chargingsession_add"),
    path("sessions/<int:pk>/", ChargingSessionDetailView.as_view(), name="chargingsession_detail"),
    path("sessions/<int:pk>/edit/", ChargingSessionUpdateView.as_view(), name="chargingsession_edit"),
    path("sessions/<int:pk>/delete/", ChargingSessionDeleteView.as_view(), name="chargingsession_delete"),
]