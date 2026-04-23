from django.test import TestCase

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError

from django.utils import timezone

from core.models import Zone
from parking.models import Parking, ChargingStation, ChargingSession
from traffic.models import Route
from vehicles.models import VehicleType, Vehicle


class ParkingModelTests(TestCase):
    def setUp(self):
        self.zone = Zone.objects.create(
            nom="Zone Parking",
            description="Zone test",
            type_zone="mixte",
            actif=True,
        )

    def test_occupied_places_cannot_exceed_capacity(self):
        parking = Parking(
            nom="Parking Invalide",
            zone=self.zone,
            capacite=50,
            places_occupees=55,
            tarif_horaire=Decimal("2.00"),
            actif=True,
            latitude=48.85,
            longitude=2.35,
        )
        with self.assertRaises(ValidationError):
            parking.full_clean()

    def test_available_places_property(self):
        parking = Parking.objects.create(
            nom="Parking Test",
            zone=self.zone,
            capacite=100,
            places_occupees=60,
            tarif_horaire=Decimal("2.00"),
            actif=True,
            latitude=48.85,
            longitude=2.35,
        )
        self.assertEqual(parking.places_disponibles, 40)


class ChargingSessionTests(TestCase):
    def setUp(self):
        self.zone = Zone.objects.create(
            nom="Zone Recharge",
            description="Zone",
            type_zone="mixte",
            actif=True,
        )
        self.route = Route.objects.create(
            nom="Route Recharge",
            code="RR-001",
            zone=self.zone,
            longueur=Decimal("1.50"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )
        self.parking = Parking.objects.create(
            nom="Parking Recharge",
            zone=self.zone,
            capacite=60,
            places_occupees=20,
            tarif_horaire=Decimal("2.20"),
            actif=True,
            latitude=48.85,
            longitude=2.35,
        )
        self.station = ChargingStation.objects.create(
            parking=self.parking,
            code="CS-T-01",
            puissance=Decimal("22.00"),
            disponible=True,
            statut="disponible",
        )
        self.vehicle_type = VehicleType.objects.create(nom="Voiture", description="Type")
        self.vehicle = Vehicle.objects.create(
            immatriculation="EV-TEST-01",
            type_vehicule=self.vehicle_type,
            etat_actuel="arrete",
            vitesse_moyenne=Decimal("15.00"),
            route_actuelle=self.route,
            point_depart="A",
            destination="B",
            zone_actuelle=self.zone,
            is_electric=True,
            is_priority=False,
        )

    def test_session_end_must_be_after_start(self):
        start = timezone.now()
        end = start - timedelta(minutes=10)

        session = ChargingSession(
            station=self.station,
            vehicle=self.vehicle,
            heure_debut=start,
            heure_fin_prevue=end,
            duree_estimee=30,
            statut="planifiee",
        )

        with self.assertRaises(ValidationError):
            session.full_clean()