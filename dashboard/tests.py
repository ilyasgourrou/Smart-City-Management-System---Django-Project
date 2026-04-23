from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core.models import Zone
from traffic.models import Route
from vehicles.models import VehicleType, Vehicle


User = get_user_model()


class DashboardViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="dashuser", password="testpass123")
        zone = Zone.objects.create(
            nom="Zone Dashboard",
            description="Zone test",
            type_zone="mixte",
            actif=True,
        )
        route = Route.objects.create(
            nom="Route Dashboard",
            code="RD-001",
            zone=zone,
            longueur=Decimal("2.00"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )
        vtype = VehicleType.objects.create(nom="Voiture", description="Type")
        Vehicle.objects.create(
            immatriculation="DASH-001",
            type_vehicule=vtype,
            etat_actuel="en_circulation",
            vitesse_moyenne=Decimal("33.00"),
            route_actuelle=route,
            point_depart="A",
            destination="B",
            zone_actuelle=zone,
            is_electric=False,
            is_priority=False,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard:home"))
        self.assertNotEqual(response.status_code, 200)

    def test_dashboard_authenticated(self):
        self.client.login(username="dashuser", password="testpass123")
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total véhicules")
