def sync_charging_session_state(session):
    station = session.station
    vehicle = session.vehicle

    if session.statut == "active":
        station.disponible = False
        station.statut = "occupee"
    elif session.statut in {"terminee", "annulee"}:
        station.disponible = True
        station.statut = "disponible"
    else:
        if station.statut == "occupee" and session.statut == "planifiee":
            station.disponible = False
        elif station.statut != "maintenance" and station.statut != "hors_service":
            station.disponible = True
            station.statut = "disponible"

    station.full_clean()
    station.save()

    if hasattr(vehicle, "electric_profile"):
        if session.statut == "active":
            vehicle.electric_profile.en_recharge = True
        elif session.statut in {"terminee", "annulee"}:
            vehicle.electric_profile.en_recharge = False
        vehicle.electric_profile.save(update_fields=["en_recharge"])