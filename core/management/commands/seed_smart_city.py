from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import Zone
from incidents.models import Incident, IncidentRouteImpact, IncidentVehicleImpact
from parking.models import Parking, ChargingStation, ChargingSession
from parking.services import sync_charging_session_state
from traffic.models import Intersection, Route, RouteIntersection
from traffic_signals.models import TrafficLight, TrafficLightStateHistory
from vehicles.models import (
    VehicleType,
    Vehicle,
    ElectricVehicleProfile,
    PriorityVehicleProfile,
    PriorityMission,
)


class Command(BaseCommand):
    help = "Charge un jeu de données de démonstration complet pour le projet Smart City."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Initialisation des données Smart City..."))

        now = timezone.now()

        # ==========================================================
        # Zones
        # ==========================================================
        centre, _ = Zone.objects.get_or_create(
            nom="Centre-Ville",
            defaults={
                "description": "Zone urbaine dense avec trafic élevé.",
                "type_zone": "commerciale",
                "actif": True,
            },
        )

        nord, _ = Zone.objects.get_or_create(
            nom="Quartier Nord",
            defaults={
                "description": "Zone résidentielle et administrative.",
                "type_zone": "residentielle",
                "actif": True,
            },
        )

        sud, _ = Zone.objects.get_or_create(
            nom="Zone Sud",
            defaults={
                "description": "Zone mixte avec accès logistique et parkings.",
                "type_zone": "mixte",
                "actif": True,
            },
        )

        # ==========================================================
        # Intersections
        # ==========================================================
        i1, _ = Intersection.objects.get_or_create(
            code="INT-CV-01",
            defaults={
                "nom": "Carrefour République",
                "zone": centre,
                "latitude": 48.8566,
                "longitude": 2.3522,
                "statut": "actif",
            },
        )

        i2, _ = Intersection.objects.get_or_create(
            code="INT-CV-02",
            defaults={
                "nom": "Croisement Opéra",
                "zone": centre,
                "latitude": 48.8572,
                "longitude": 2.3508,
                "statut": "actif",
            },
        )

        i3, _ = Intersection.objects.get_or_create(
            code="INT-ND-01",
            defaults={
                "nom": "Rond-point Préfecture",
                "zone": nord,
                "latitude": 48.8610,
                "longitude": 2.3460,
                "statut": "actif",
            },
        )

        i4, _ = Intersection.objects.get_or_create(
            code="INT-SD-01",
            defaults={
                "nom": "Jonction Logistique Sud",
                "zone": sud,
                "latitude": 48.8505,
                "longitude": 2.3605,
                "statut": "actif",
            },
        )

        # ==========================================================
        # Routes
        # ==========================================================
        r1, _ = Route.objects.get_or_create(
            code="R-CV-AXE1",
            defaults={
                "nom": "Avenue Centrale",
                "zone": centre,
                "longueur": Decimal("3.50"),
                "limitation_vitesse": 50,
                "sens_circulation": "double_sens",
                "nombre_voies": 2,
                "etat": "fluide",
                "description": "Axe principal du centre-ville.",
            },
        )

        r2, _ = Route.objects.get_or_create(
            code="R-CV-AXE2",
            defaults={
                "nom": "Boulevard République",
                "zone": centre,
                "longueur": Decimal("2.20"),
                "limitation_vitesse": 50,
                "sens_circulation": "double_sens",
                "nombre_voies": 3,
                "etat": "ralentie",
                "description": "Boulevard urbain dense.",
            },
        )

        r3, _ = Route.objects.get_or_create(
            code="R-ND-AXE1",
            defaults={
                "nom": "Route Administrative Nord",
                "zone": nord,
                "longueur": Decimal("4.10"),
                "limitation_vitesse": 60,
                "sens_circulation": "double_sens",
                "nombre_voies": 2,
                "etat": "fluide",
                "description": "Route desservant les bâtiments administratifs.",
            },
        )

        r4, _ = Route.objects.get_or_create(
            code="R-SD-AXE1",
            defaults={
                "nom": "Voie Logistique Sud",
                "zone": sud,
                "longueur": Decimal("5.80"),
                "limitation_vitesse": 70,
                "sens_circulation": "sens_unique",
                "nombre_voies": 2,
                "etat": "travaux",
                "description": "Voie stratégique pour poids lourds et logistique.",
            },
        )

        r5, _ = Route.objects.get_or_create(
            code="R-SD-AXE2",
            defaults={
                "nom": "Rue des Parkings",
                "zone": sud,
                "longueur": Decimal("1.80"),
                "limitation_vitesse": 30,
                "sens_circulation": "double_sens",
                "nombre_voies": 1,
                "etat": "fluide",
                "description": "Route d’accès aux parkings intelligents.",
            },
        )

        # ==========================================================
        # Liaisons Route / Intersection
        # ==========================================================
        route_intersections = [
            (r1, i1, 1, "depart"),
            (r1, i2, 2, "passage"),
            (r2, i1, 1, "passage"),
            (r2, i3, 2, "arrivee"),
            (r3, i3, 1, "depart"),
            (r4, i4, 1, "depart"),
            (r5, i4, 1, "passage"),
            (r5, i2, 2, "arrivee"),
        ]

        for route, intersection, ordre, type_connexion in route_intersections:
            RouteIntersection.objects.get_or_create(
                route=route,
                intersection=intersection,
                defaults={
                    "ordre": ordre,
                    "type_connexion": type_connexion,
                },
            )

        # ==========================================================
        # Types de véhicules
        # ==========================================================
        voiture, _ = VehicleType.objects.get_or_create(
            nom="Voiture",
            defaults={"description": "Véhicule léger standard."},
        )
        bus, _ = VehicleType.objects.get_or_create(
            nom="Bus",
            defaults={"description": "Transport collectif urbain."},
        )
        camion, _ = VehicleType.objects.get_or_create(
            nom="Camion",
            defaults={"description": "Transport de marchandises."},
        )
        moto, _ = VehicleType.objects.get_or_create(
            nom="Moto",
            defaults={"description": "Deux-roues motorisé."},
        )
        ambulance_type, _ = VehicleType.objects.get_or_create(
            nom="Ambulance",
            defaults={"description": "Véhicule prioritaire médical."},
        )
        police_type, _ = VehicleType.objects.get_or_create(
            nom="Police",
            defaults={"description": "Véhicule prioritaire de police."},
        )

        # ==========================================================
        # Parkings
        # ==========================================================
        p1, _ = Parking.objects.get_or_create(
            nom="Parking République",
            defaults={
                "zone": centre,
                "capacite": 120,
                "places_occupees": 95,
                "tarif_horaire": Decimal("2.50"),
                "actif": True,
                "latitude": 48.8562,
                "longitude": 2.3515,
            },
        )

        p2, _ = Parking.objects.get_or_create(
            nom="Parking Préfecture Nord",
            defaults={
                "zone": nord,
                "capacite": 80,
                "places_occupees": 40,
                "tarif_horaire": Decimal("1.80"),
                "actif": True,
                "latitude": 48.8615,
                "longitude": 2.3450,
            },
        )

        p3, _ = Parking.objects.get_or_create(
            nom="Parking Sud Mobilité",
            defaults={
                "zone": sud,
                "capacite": 150,
                "places_occupees": 150,
                "tarif_horaire": Decimal("1.50"),
                "actif": True,
                "latitude": 48.8508,
                "longitude": 2.3600,
            },
        )

        # ==========================================================
        # Bornes de recharge
        # ==========================================================
        cs1, _ = ChargingStation.objects.get_or_create(
            code="CS-REP-01",
            defaults={
                "parking": p1,
                "puissance": Decimal("22.00"),
                "disponible": True,
                "statut": "disponible",
            },
        )

        cs2, _ = ChargingStation.objects.get_or_create(
            code="CS-REP-02",
            defaults={
                "parking": p1,
                "puissance": Decimal("50.00"),
                "disponible": False,
                "statut": "occupee",
            },
        )

        cs3, _ = ChargingStation.objects.get_or_create(
            code="CS-NORD-01",
            defaults={
                "parking": p2,
                "puissance": Decimal("11.00"),
                "disponible": True,
                "statut": "disponible",
            },
        )

        cs4, _ = ChargingStation.objects.get_or_create(
            code="CS-SUD-01",
            defaults={
                "parking": p3,
                "puissance": Decimal("75.00"),
                "disponible": False,
                "statut": "maintenance",
            },
        )

        # ==========================================================
        # Véhicules
        # ==========================================================
        v1, _ = Vehicle.objects.get_or_create(
            immatriculation="AA-101-SC",
            defaults={
                "type_vehicule": voiture,
                "etat_actuel": "en_circulation",
                "vitesse_moyenne": Decimal("42.50"),
                "route_actuelle": r1,
                "point_depart": "Centre Commercial",
                "destination": "Hôtel de Ville",
                "zone_actuelle": centre,
                "is_electric": False,
                "is_priority": False,
            },
        )

        v2, _ = Vehicle.objects.get_or_create(
            immatriculation="EV-202-SC",
            defaults={
                "type_vehicule": voiture,
                "etat_actuel": "arrete",
                "vitesse_moyenne": Decimal("28.00"),
                "route_actuelle": r5,
                "point_depart": "Parking Sud Mobilité",
                "destination": "Centre-Ville",
                "zone_actuelle": sud,
                "is_electric": True,
                "is_priority": False,
            },
        )

        v3, _ = Vehicle.objects.get_or_create(
            immatriculation="BUS-303-SC",
            defaults={
                "type_vehicule": bus,
                "etat_actuel": "en_circulation",
                "vitesse_moyenne": Decimal("31.00"),
                "route_actuelle": r2,
                "point_depart": "Gare Nord",
                "destination": "Centre-Ville",
                "zone_actuelle": centre,
                "is_electric": False,
                "is_priority": False,
            },
        )

        v4, _ = Vehicle.objects.get_or_create(
            immatriculation="TRK-404-SC",
            defaults={
                "type_vehicule": camion,
                "etat_actuel": "ralenti",
                "vitesse_moyenne": Decimal("22.00"),
                "route_actuelle": r4,
                "point_depart": "Dépôt Sud",
                "destination": "Zone Logistique",
                "zone_actuelle": sud,
                "is_electric": False,
                "is_priority": False,
            },
        )

        v5, _ = Vehicle.objects.get_or_create(
            immatriculation="AMB-501-SC",
            defaults={
                "type_vehicule": ambulance_type,
                "etat_actuel": "en_circulation",
                "vitesse_moyenne": Decimal("65.00"),
                "route_actuelle": r2,
                "point_depart": "Hôpital Central",
                "destination": "Carrefour République",
                "zone_actuelle": centre,
                "is_electric": False,
                "is_priority": True,
            },
        )

        v6, _ = Vehicle.objects.get_or_create(
            immatriculation="POL-601-SC",
            defaults={
                "type_vehicule": police_type,
                "etat_actuel": "en_circulation",
                "vitesse_moyenne": Decimal("58.00"),
                "route_actuelle": r3,
                "point_depart": "Commissariat Nord",
                "destination": "Centre-Ville",
                "zone_actuelle": nord,
                "is_electric": False,
                "is_priority": True,
            },
        )

        # ==========================================================
        # Profils EV
        # ==========================================================
        ElectricVehicleProfile.objects.get_or_create(
            vehicle=v2,
            defaults={
                "niveau_batterie": 38,
                "besoin_recharge": True,
                "autonomie_estimee": 95,
                "station_preferee": cs1,
                "en_recharge": False,
            },
        )

        # ==========================================================
        # Profils prioritaires
        # ==========================================================
        pp1, _ = PriorityVehicleProfile.objects.get_or_create(
            vehicle=v5,
            defaults={
                "service_type": "ambulance",
                "niveau_priorite": 5,
                "mission_statut": "en_route",
                "passage_prioritaire_active": True,
                "progression_mission": 65,
            },
        )

        pp2, _ = PriorityVehicleProfile.objects.get_or_create(
            vehicle=v6,
            defaults={
                "service_type": "police",
                "niveau_priorite": 4,
                "mission_statut": "en_route",
                "passage_prioritaire_active": True,
                "progression_mission": 40,
            },
        )

        # ==========================================================
        # Feux de circulation
        # ==========================================================
        tl1, _ = TrafficLight.objects.get_or_create(
            code="TL-CV-01",
            defaults={
                "intersection": i1,
                "etat_actuel": "vert",
                "duree_cycle": 90,
                "mode_fonctionnement": "adaptatif",
                "actif": True,
            },
        )

        tl2, _ = TrafficLight.objects.get_or_create(
            code="TL-CV-02",
            defaults={
                "intersection": i2,
                "etat_actuel": "rouge",
                "duree_cycle": 75,
                "mode_fonctionnement": "fixe",
                "actif": True,
            },
        )

        tl3, _ = TrafficLight.objects.get_or_create(
            code="TL-ND-01",
            defaults={
                "intersection": i3,
                "etat_actuel": "orange",
                "duree_cycle": 60,
                "mode_fonctionnement": "adaptatif",
                "actif": True,
            },
        )

        TrafficLightStateHistory.objects.get_or_create(
            traffic_light=tl1,
            ancien_etat="rouge",
            nouvel_etat="vert",
            defaults={
                "date_changement": now - timedelta(minutes=25),
                "commentaire": "Priorité accordée à l’axe principal.",
            },
        )

        TrafficLightStateHistory.objects.get_or_create(
            traffic_light=tl2,
            ancien_etat="vert",
            nouvel_etat="rouge",
            defaults={
                "date_changement": now - timedelta(minutes=10),
                "commentaire": "Cycle normal centre-ville.",
            },
        )

        # ==========================================================
        # Incidents
        # ==========================================================
        inc1, _ = Incident.objects.get_or_create(
            titre="Accident Boulevard République",
            defaults={
                "type_incident": "accident",
                "date_heure": now - timedelta(hours=1),
                "localisation": "Boulevard République",
                "gravite": "elevee",
                "duree_estimee": 90,
                "statut": "actif",
                "description": "Collision entre deux véhicules, circulation fortement ralentie.",
            },
        )

        inc2, _ = Incident.objects.get_or_create(
            titre="Travaux Voie Logistique Sud",
            defaults={
                "type_incident": "travaux",
                "date_heure": now - timedelta(hours=3),
                "localisation": "Voie Logistique Sud",
                "gravite": "moyenne",
                "duree_estimee": 240,
                "statut": "en_cours",
                "description": "Travaux de réfection de chaussée sur une portion logistique.",
            },
        )

        IncidentRouteImpact.objects.get_or_create(
            incident=inc1,
            route=r2,
            defaults={
                "niveau_impact": "eleve",
                "route_bloquee": False,
                "commentaire": "Trafic dense avec intervention des secours.",
            },
        )

        IncidentRouteImpact.objects.get_or_create(
            incident=inc2,
            route=r4,
            defaults={
                "niveau_impact": "moyen",
                "route_bloquee": True,
                "commentaire": "Déviation temporaire conseillée.",
            },
        )

        IncidentVehicleImpact.objects.get_or_create(
            incident=inc1,
            vehicle=v3,
            defaults={
                "impact_type": "retard",
                "commentaire": "Retard de ligne bus centre-ville.",
            },
        )

        IncidentVehicleImpact.objects.get_or_create(
            incident=inc2,
            vehicle=v4,
            defaults={
                "impact_type": "reroutage",
                "commentaire": "Camion redirigé vers axe secondaire.",
            },
        )

        IncidentVehicleImpact.objects.get_or_create(
            incident=inc1,
            vehicle=v5,
            defaults={
                "impact_type": "priorite",
                "commentaire": "Passage prioritaire accordé au véhicule médical.",
            },
        )

        # ==========================================================
        # Sessions de recharge
        # ==========================================================
        session1, _ = ChargingSession.objects.get_or_create(
            station=cs2,
            vehicle=v2,
            defaults={
                "heure_debut": now - timedelta(minutes=20),
                "heure_fin_prevue": now + timedelta(minutes=50),
                "duree_estimee": 70,
                "statut": "active",
            },
        )
        sync_charging_session_state(session1)

        # ==========================================================
        # Missions prioritaires
        # ==========================================================
        PriorityMission.objects.get_or_create(
            priority_vehicle_profile=pp1,
            titre="Intervention médicale centre-ville",
            defaults={
                "origine": "Hôpital Central",
                "destination": "Boulevard République",
                "statut": "en_cours",
                "impact_circulation": "Passage prioritaire demandé sur les intersections du centre.",
                "date_debut": now - timedelta(minutes=35),
                "date_fin_prevue": now + timedelta(minutes=20),
            },
        )

        PriorityMission.objects.get_or_create(
            priority_vehicle_profile=pp2,
            titre="Sécurisation zone nord",
            defaults={
                "origine": "Commissariat Nord",
                "destination": "Préfecture",
                "statut": "en_cours",
                "impact_circulation": "Priorité de passage activée sur le secteur nord.",
                "date_debut": now - timedelta(minutes=15),
                "date_fin_prevue": now + timedelta(minutes=45),
            },
        )

        self.stdout.write(self.style.SUCCESS("Jeu de données Smart City chargé avec succès."))