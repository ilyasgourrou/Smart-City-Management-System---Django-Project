
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("core.urls")),
    path("traffic/", include("traffic.urls")),
    path("vehicles/", include("vehicles.urls")),
    path("signals/", include("traffic_signals.urls")),
    path("incidents/", include("incidents.urls")),
    path("parking/", include("parking.urls")),
    path("dashboard/", include("dashboard.urls")),
]
