from .models import Route


def get_rerouting_candidates_for_route(route):
    """
    Propose un reroutage simplifié :
    routes de la même zone, différentes de la route courante,
    et non bloquées.
    """
    return (
        Route.objects.filter(zone=route.zone)
        .exclude(pk=route.pk)
        .exclude(etat__in=["bloquee", "travaux"])
        .exclude(
            incident_impacts__incident__statut__in=["actif", "en_cours"],
            incident_impacts__route_bloquee=True,
        )
        .distinct()
        .order_by("nom")
    )