from django.urls import path
from .views import (
    AboutView,
    HomeView,
    ZoneCreateView,
    ZoneDeleteView,
    ZoneDetailView,
    ZoneListView,
    ZoneUpdateView,
)

app_name = "core"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("about/", AboutView.as_view(), name="about"),
    path("zones/", ZoneListView.as_view(), name="zone_list"),
    path("zones/add/", ZoneCreateView.as_view(), name="zone_add"),
    path("zones/<int:pk>/", ZoneDetailView.as_view(), name="zone_detail"),
    path("zones/<int:pk>/edit/", ZoneUpdateView.as_view(), name="zone_edit"),
    path("zones/<int:pk>/delete/", ZoneDeleteView.as_view(), name="zone_delete"),
]