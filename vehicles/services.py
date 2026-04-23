from .models import ElectricVehicleProfile, PriorityVehicleProfile


def sync_vehicle_profiles(vehicle, cleaned_data):
    """
    Synchronise les profils spécialisés en fonction des booléens
    is_electric et is_priority du véhicule.
    """

    if vehicle.is_electric:
        ev_profile, _ = ElectricVehicleProfile.objects.get_or_create(vehicle=vehicle)
        ev_profile.niveau_batterie = cleaned_data.get("niveau_batterie") or 0
        ev_profile.besoin_recharge = cleaned_data.get("besoin_recharge", False)
        ev_profile.autonomie_estimee = cleaned_data.get("autonomie_estimee") or 0
        ev_profile.station_preferee = cleaned_data.get("station_preferee")
        ev_profile.en_recharge = cleaned_data.get("en_recharge", False)
        ev_profile.full_clean()
        ev_profile.save()
    else:
        ElectricVehicleProfile.objects.filter(vehicle=vehicle).delete()

    if vehicle.is_priority:
        priority_profile, _ = PriorityVehicleProfile.objects.get_or_create(vehicle=vehicle)
        priority_profile.service_type = cleaned_data.get("service_type")
        priority_profile.niveau_priorite = cleaned_data.get("niveau_priorite") or 1
        priority_profile.mission_statut = cleaned_data.get("mission_statut") or "attente"
        priority_profile.passage_prioritaire_active = cleaned_data.get(
            "passage_prioritaire_active", False
        )
        priority_profile.progression_mission = cleaned_data.get("progression_mission") or 0
        priority_profile.full_clean()
        priority_profile.save()
    else:
        PriorityVehicleProfile.objects.filter(vehicle=vehicle).delete()