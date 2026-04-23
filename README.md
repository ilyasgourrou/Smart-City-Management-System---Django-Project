# APPLICATION WEB SMART CITY AVEC DJANGO

## Description

Ce projet est une application web développée avec le framework Django pour la gestion d’une ville intelligente.

Elle permet de gérer plusieurs modules comme :

- les zones urbaines
- les routes
- les intersections
- les véhicules
- les véhicules électriques
- les véhicules prioritaires
- les feux de circulation
- les incidents routiers
- les parkings intelligents
- les bornes de recharge
- les sessions de recharge
- les missions prioritaires
- un tableau de bord global

---

## Applications du projet

Le projet contient les applications suivantes :

* **core** : gestion des pages globales et des zones
* **accounts** : authentification (login / logout)
* **traffic** : gestion des routes et intersections
* **vehicles** : gestion des véhicules, véhicules électriques et missions prioritaires
* **traffic_signals** : gestion des feux de circulation
* **incidents** : gestion des incidents routiers
* **parking** : gestion des parkings, bornes de recharge et sessions de recharge
* **dashboard** : tableau de bord global

---

## Fonctionnalités principales

* gestion des zones urbaines
* gestion des intersections
* gestion des routes
* gestion des types de véhicules
* gestion des véhicules
* gestion des véhicules électriques
* gestion des véhicules prioritaires
* gestion des feux de circulation
* gestion des incidents routiers
* gestion des parkings intelligents
* gestion des bornes de recharge
* gestion des sessions de recharge
* gestion des missions prioritaires
* tableau de bord global avec statistiques
* recherche, filtres et pagination
* authentification avec Django
* interface d’administration Django

---

## Stack technique

* Python 3
* Django
* HTML5
* CSS3
* Bootstrap 5
* SQLite

---

## Structure du projet

```text
smartcity_project/
│
├── manage.py
├── requirements.txt
├── README.md
│
├── smartcity_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   ├── services.py
│   ├── tests.py
│   └── management/
│       └── commands/
│           └── seed_smartcity.py
│
├── accounts/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── traffic/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── vehicles/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── traffic_signals/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── incidents/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── parking/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── dashboard/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── services.py
│   ├── urls.py
│   ├── views.py
│   └── tests.py
│
├── templates/
│   ├── base.html
│   ├── includes/
│   │   ├── messages.html
│   │   ├── pagination.html
│   │   ├── dashboard_cards.html
│   │   └── status_badge.html
│   │
│   ├── registration/
│   │   └── login.html
│   │
│   ├── core/
│   ├── traffic/
│   ├── vehicles/
│   ├── traffic_signals/
│   ├── incidents/
│   ├── parking/
│   └── dashboard/
│
└── static/
    └── css/
        └── style.css
```

---

## Installation

### 1. Cloner le projet

```bash
git clone <URL_DU_DEPOT>
cd smartcity_project
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

### 3. Activer l’environnement virtuel

Sous Windows :

```bash
venv\Scripts\activate
```

Sous Linux / macOS :

```bash
source venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

---

## Base de données

### 1. Créer les migrations

```bash
python manage.py makemigrations
```

### 2. Appliquer les migrations

```bash
python manage.py migrate
```

### 3. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

### 4. Charger les données de démonstration

Si tu utilises la commande personnalisée :

```bash
python manage.py seed_smartcity
```

Si tu utilises un fichier JSON :

```bash
python manage.py loaddata fixtures/smart_city_data.json
```

---

## Lancer le serveur

```bash
python manage.py runserver
```

Puis ouvrir dans le navigateur :

```text
http://127.0.0.1:8000/
```

Accès à l’administration Django :

```text
http://127.0.0.1:8000/admin/
```

---

## Commandes utiles

### Lancer les tests

```bash
python manage.py test
```

### Exporter les données en JSON

```bash
python manage.py dumpdata core traffic vehicles traffic_signals incidents parking dashboard --indent 2 > fixtures/smart_city_data.json
```

### Recharger les données JSON

```bash
python manage.py loaddata fixtures/smart_city_data.json
```

---

## Organisation des dossiers

* **smartcity_project/** : configuration principale du projet Django
* **core/** : pages globales, zones et commande de seed
* **accounts/** : authentification
* **traffic/** : routes et intersections
* **vehicles/** : véhicules et missions prioritaires
* **traffic_signals/** : feux de circulation
* **incidents/** : incidents et impacts
* **parking/** : parkings, bornes et sessions de recharge
* **dashboard/** : statistiques et tableau de bord
* **templates/** : fichiers HTML
* **static/** : fichiers CSS
* **db.sqlite3** : base de données SQLite locale

---

## Modèles principaux

Le projet contient notamment les modèles suivants :

* Zone
* Intersection
* Route
* RouteIntersection
* VehicleType
* Vehicle
* ElectricVehicleProfile
* PriorityVehicleProfile
* TrafficLight
* TrafficLightStateHistory
* Incident
* IncidentRouteImpact
* IncidentVehicleImpact
* Parking
* ChargingStation
* ChargingSession
* PriorityMission

---

## Relations utilisées

Le projet démontre l’utilisation de :

* **ForeignKey**
* **OneToOneField**
* relations multiples via tables intermédiaires

Exemples :

* Route -> Zone
* Intersection -> Zone
* Vehicle -> VehicleType
* Vehicle -> Route
* TrafficLight -> Intersection
* Vehicle -> ElectricVehicleProfile
* Vehicle -> PriorityVehicleProfile
* Incident -> Route via IncidentRouteImpact
* Incident -> Vehicle via IncidentVehicleImpact
* Route -> Intersection via RouteIntersection

---



## Auteur

ILYAS GOURROU
