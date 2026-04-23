from django.urls import path
from .views import (
    IntersectionCreateView,
    IntersectionDeleteView,
    IntersectionDetailView,
    IntersectionListView,
    IntersectionUpdateView,
    RouteCreateView,
    RouteDeleteView,
    RouteDetailView,
    RouteListView,
    RouteUpdateView,
)

app_name = "traffic"

urlpatterns = [
    path("intersections/", IntersectionListView.as_view(), name="intersection_list"),
    path("intersections/add/", IntersectionCreateView.as_view(), name="intersection_add"),
    path("intersections/<int:pk>/", IntersectionDetailView.as_view(), name="intersection_detail"),
    path("intersections/<int:pk>/edit/", IntersectionUpdateView.as_view(), name="intersection_edit"),
    path("intersections/<int:pk>/delete/", IntersectionDeleteView.as_view(), name="intersection_delete"),

    path("routes/", RouteListView.as_view(), name="route_list"),
    path("routes/add/", RouteCreateView.as_view(), name="route_add"),
    path("routes/<int:pk>/", RouteDetailView.as_view(), name="route_detail"),
    path("routes/<int:pk>/edit/", RouteUpdateView.as_view(), name="route_edit"),
    path("routes/<int:pk>/delete/", RouteDeleteView.as_view(), name="route_delete"),
]