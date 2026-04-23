from django.test import TestCase
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from django.urls import reverse

from core.models import Zone
from traffic.models import Route
from vehicles.models import VehicleType, Vehicle, ElectricVehicleProfile


User = get_user_model()


class VehicleModelTests(TestCase):
    def setUp(self):
        self.zone = Zone.objects.create(
            nom="Zone Véhicule",
            description="Zone test",
            type_zone="mixte",
            actif=True,
        )
        self.route = Route.objects.create(
            nom="Route Véhicule",
            code="RV-001",
            zone=self.zone,
            longueur=Decimal("2.50"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )
        self.vehicle_type = VehicleType.objects.create(nom="Voiture", description="Type test")

    def test_vehicle_registration_is_unique(self):
        Vehicle.objects.create(
            immatriculation="AA-111-AA",
            type_vehicule=self.vehicle_type,
            etat_actuel="en_circulation",
            vitesse_moyenne=Decimal("35.00"),
            route_actuelle=self.route,
            point_depart="A",
            destination="B",
            zone_actuelle=self.zone,
            is_electric=False,
            is_priority=False,
        )

        second = Vehicle(
            immatriculation="AA-111-AA",
            type_vehicule=self.vehicle_type,
            etat_actuel="arrete",
            vitesse_moyenne=Decimal("10.00"),
            route_actuelle=self.route,
            point_depart="C",
            destination="D",
            zone_actuelle=self.zone,
            is_electric=False,
            is_priority=False,
        )

        with self.assertRaises(ValidationError):
            second.full_clean()

    def test_battery_must_be_between_0_and_100(self):
        vehicle = Vehicle.objects.create(
            immatriculation="EV-001-AA",
            type_vehicule=self.vehicle_type,
            etat_actuel="arrete",
            vitesse_moyenne=Decimal("20.00"),
            route_actuelle=self.route,
            point_depart="A",
            destination="B",
            zone_actuelle=self.zone,
            is_electric=True,
            is_priority=False,
        )

        profile = ElectricVehicleProfile(
            vehicle=vehicle,
            niveau_batterie=150,
            besoin_recharge=True,
            autonomie_estimee=80,
            en_recharge=False,
        )

        with self.assertRaises(ValidationError):
            profile.full_clean()


class VehicleViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="vehuser", password="testpass123")
        self.zone = Zone.objects.create(
            nom="Zone Vue Véhicule",
            description="Zone test",
            type_zone="mixte",
            actif=True,
        )
        self.route = Route.objects.create(
            nom="Route Vue Véhicule",
            code="RV-002",
            zone=self.zone,
            longueur=Decimal("1.80"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )
        self.vehicle_type = VehicleType.objects.create(nom="Bus", description="Bus test")
        Vehicle.objects.create(
            immatriculation="BUS-TEST-01",
            type_vehicule=self.vehicle_type,
            etat_actuel="en_circulation",
            vitesse_moyenne=Decimal("30.00"),
            route_actuelle=self.route,
            point_depart="Gare",
            destination="Centre",
            zone_actuelle=self.zone,
            is_electric=False,
            is_priority=False,
        )

    def test_vehicle_list_authenticated(self):
        self.client.login(username="vehuser", password="testpass123")
        response = self.client.get(reverse("vehicles:vehicle_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "BUS-TEST-01")