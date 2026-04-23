from django.urls import path
from .views import (
    ActiveTrafficLightListView,
    TrafficLightCreateView,
    TrafficLightDeleteView,
    TrafficLightDetailView,
    TrafficLightListView,
    TrafficLightUpdateView,
)

app_name = "traffic_signals"

urlpatterns = [
    path("", TrafficLightListView.as_view(), name="trafficlight_list"),
    path("actifs/", ActiveTrafficLightListView.as_view(), name="active_lights"),
    path("add/", TrafficLightCreateView.as_view(), name="trafficlight_add"),
    path("<int:pk>/", TrafficLightDetailView.as_view(), name="trafficlight_detail"),
    path("<int:pk>/edit/", TrafficLightUpdateView.as_view(), name="trafficlight_edit"),
    path("<int:pk>/delete/", TrafficLightDeleteView.as_view(), name="trafficlight_delete"),
]