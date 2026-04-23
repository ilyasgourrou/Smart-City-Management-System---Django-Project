from django.db.models import Count, F, Q, Sum

from incidents.models import Incident
from parking.models import ChargingSession, ChargingStation, Parking
from traffic.models import Route
from traffic_signals.models import TrafficLight
from vehicles.models import PriorityMission, Vehicle


def get_dashboard_data():
    total_vehicles = Vehicle.objects.count()

    vehicles_by_type = (
        Vehicle.objects.values("type_vehicule__nom")
        .annotate(total=Count("id"))
        .order_by("-total", "type_vehicule__nom")
    )

    active_incidents = Incident.objects.filter(statut__in=["actif", "en_cours"]).count()

    routes_perturbed = (
        Route.objects.filter(
            Q(etat__in=["perturbee", "bloquee", "travaux"])
            | Q(incident_impacts__incident__statut__in=["actif", "en_cours"])
        )
        .distinct()
        .count()
    )

    lights_by_state = (
        TrafficLight.objects.values("etat_actuel")
        .annotate(total=Count("id"))
        .order_by("etat_actuel")
    )

    saturated_parkings = Parking.objects.filter(places_occupees__gte=F("capacite")).count()

    available_places_agg = Parking.objects.annotate(
        available_places=F("capacite") - F("places_occupees")
    ).aggregate(total=Sum("available_places"))
    total_available_places = available_places_agg["total"] or 0

    available_stations = ChargingStation.objects.filter(
        disponible=True,
        statut="disponible",
    ).count()

    ev_charging = ChargingSession.objects.filter(statut="active").count()

    ongoing_priority_missions = PriorityMission.objects.filter(statut="en_cours").count()

    latest_incidents = Incident.objects.order_by("-date_heure")[:5]
    latest_routes = Route.objects.select_related("zone").order_by("nom")[:5]
    latest_sessions = ChargingSession.objects.select_related(
        "vehicle", "station", "station__parking"
    ).order_by("-heure_debut")[:5]

    return {
        "stats": {
            "total_vehicles": total_vehicles,
            "active_incidents": active_incidents,
            "routes_perturbed": routes_perturbed,
            "saturated_parkings": saturated_parkings,
            "total_available_places": total_available_places,
            "available_stations": available_stations,
            "ev_charging": ev_charging,
            "ongoing_priority_missions": ongoing_priority_missions,
        },
        "vehicles_by_type": vehicles_by_type,
        "lights_by_state": lights_by_state,
        "latest_incidents": latest_incidents,
        "latest_routes": latest_routes,
        "latest_sessions": latest_sessions,
    }