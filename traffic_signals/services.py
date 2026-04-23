from .models import TrafficLightStateHistory


def register_traffic_light_change(traffic_light, ancien_etat, nouvel_etat, commentaire=""):
    if ancien_etat != nouvel_etat:
        TrafficLightStateHistory.objects.create(
            traffic_light=traffic_light,
            ancien_etat=ancien_etat,
            nouvel_etat=nouvel_etat,
            commentaire=commentaire or "",
        )