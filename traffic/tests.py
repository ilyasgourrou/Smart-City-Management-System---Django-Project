from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.models import Zone
from traffic.models import Route


User = get_user_model()


class RouteModelTests(TestCase):
    def setUp(self):
        self.zone = Zone.objects.create(
            nom="Zone Test",
            description="Zone de test",
            type_zone="mixte",
            actif=True,
        )

    def test_route_speed_must_be_positive(self):
        route = Route(
            nom="Route invalide",
            code="RT-001",
            zone=self.zone,
            longueur=Decimal("1.50"),
            limitation_vitesse=0,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )
        with self.assertRaises(ValidationError):
            route.full_clean()

    def test_route_lane_count_must_be_positive(self):
        route = Route(
            nom="Route voies invalides",
            code="RT-002",
            zone=self.zone,
            longueur=Decimal("1.50"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=0,
            etat="fluide",
        )
        with self.assertRaises(ValidationError):
            route.full_clean()


class RouteViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="testpass123")
        self.zone = Zone.objects.create(
            nom="Zone Test 2",
            description="Zone",
            type_zone="commerciale",
            actif=True,
        )
        Route.objects.create(
            nom="Route Test",
            code="RT-100",
            zone=self.zone,
            longueur=Decimal("2.00"),
            limitation_vitesse=50,
            sens_circulation="double_sens",
            nombre_voies=2,
            etat="fluide",
        )

    def test_route_list_requires_login(self):
        response = self.client.get(reverse("traffic:route_list"))
        self.assertNotEqual(response.status_code, 200)

    def test_route_list_authenticated(self):
        self.client.login(username="tester", password="testpass123")
        response = self.client.get(reverse("traffic:route_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Route Test")