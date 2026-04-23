from traffic.models import Route
from .models import IncidentRouteImpact, IncidentVehicleImpact


def sync_incident_impacts(incident, cleaned_data):
    selected_routes = cleaned_data.get("routes_impactees")
    selected_vehicles = cleaned_data.get("vehicules_impactes")
    niveau_impact = cleaned_data.get("niveau_impact_global") or "moyen"
    route_bloquee = cleaned_data.get("route_bloquee_global", False)
    impact_vehicle_type = cleaned_data.get("impact_vehicle_type") or "retarde"

    current_route_ids = set(incident.route_impacts.values_list("route_id", flat=True))
    new_route_ids = set(route.pk for route in selected_routes)

    incident.route_impacts.exclude(route_id__in=new_route_ids).delete()

    for route in selected_routes:
        impact, _ = IncidentRouteImpact.objects.get_or_create(
            incident=incident,
            route=route,
        )
        impact.niveau_impact = niveau_impact
        impact.route_bloquee = route_bloquee
        impact.commentaire = f"Impact {niveau_impact} généré via le formulaire incident."
        impact.full_clean()
        impact.save()

        if incident.statut in {"actif", "en_cours"}:
            route.etat = "bloquee" if route_bloquee else "perturbee"
            route.save(update_fields=["etat"])

    for removed_route_id in current_route_ids - new_route_ids:
        route = Route.objects.filter(pk=removed_route_id).first()
        if route:
            other_active_impacts = route.incident_impacts.exclude(incident=incident).filter(
                incident__statut__in=["actif", "en_cours"]
            )
            if not other_active_impacts.exists() and route.etat in {"perturbee", "bloquee"}:
                route.etat = "fluide"
                route.save(update_fields=["etat"])

    current_vehicle_ids = set(incident.vehicle_impacts.values_list("vehicle_id", flat=True))
    new_vehicle_ids = set(vehicle.pk for vehicle in selected_vehicles)

    incident.vehicle_impacts.exclude(vehicle_id__in=new_vehicle_ids).delete()

    for vehicle in selected_vehicles:
        impact, _ = IncidentVehicleImpact.objects.get_or_create(
            incident=incident,
            vehicle=vehicle,
        )
        impact.impact_type = impact_vehicle_type
        impact.commentaire = f"Impact {impact_vehicle_type} généré via le formulaire incident."
        impact.full_clean()
        impact.save()


def get_rerouting_suggestions_for_incident(incident):
    suggestions = {}

    active_route_impacts = incident.route_impacts.select_related("route", "route__zone")
    impacted_route_ids = active_route_impacts.values_list("route_id", flat=True)

    for impact in active_route_impacts:
        route = impact.route
        alternatives = (
            Route.objects.filter(zone=route.zone)
            .exclude(pk__in=impacted_route_ids)
            .exclude(etat__in=["bloquee", "travaux"])
            .distinct()
            .order_by("nom")[:5]
        )
        suggestions[route.pk] = {
            "route": route,
            "alternatives": alternatives,
        }

    return suggestions