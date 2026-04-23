from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from core.models import Zone
from .forms import IntersectionForm, RouteForm
from .models import Intersection, Route
from .services import get_rerouting_candidates_for_route


class IntersectionListView(LoginRequiredMixin, ListView):
    model = Intersection
    template_name = "traffic/intersection_list.html"
    context_object_name = "intersections"
    paginate_by = 10

    def get_queryset(self):
        queryset = Intersection.objects.select_related("zone").all()
        q = self.request.GET.get("q", "").strip()
        zone = self.request.GET.get("zone", "").strip()
        statut = self.request.GET.get("statut", "").strip()

        if q:
            queryset = queryset.filter(
                Q(nom__icontains=q) | Q(code__icontains=q)
            )

        if zone:
            queryset = queryset.filter(zone_id=zone)

        if statut:
            queryset = queryset.filter(statut=statut)

        return queryset.order_by("nom")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["zones"] = Zone.objects.filter(actif=True).order_by("nom")
        context["statut_choices"] = Intersection.STATUS_CHOICES
        context["selected_zone"] = self.request.GET.get("zone", "")
        context["selected_statut"] = self.request.GET.get("statut", "")
        context["q"] = self.request.GET.get("q", "")
        return context


class IntersectionDetailView(LoginRequiredMixin, DetailView):
    model = Intersection
    template_name = "traffic/intersection_detail.html"
    context_object_name = "intersection"

    def get_queryset(self):
        return Intersection.objects.select_related("zone").prefetch_related("routes")


class IntersectionCreateView(LoginRequiredMixin, CreateView):
    model = Intersection
    form_class = IntersectionForm
    template_name = "traffic/intersection_form.html"
    success_url = reverse_lazy("traffic:intersection_list")

    def form_valid(self, form):
        messages.success(self.request, "L'intersection a été créée avec succès.")
        return super().form_valid(form)


class IntersectionUpdateView(LoginRequiredMixin, UpdateView):
    model = Intersection
    form_class = IntersectionForm
    template_name = "traffic/intersection_form.html"

    def form_valid(self, form):
        messages.success(self.request, "L'intersection a été modifiée avec succès.")
        return super().form_valid(form)


class IntersectionDeleteView(LoginRequiredMixin, DeleteView):
    model = Intersection
    template_name = "traffic/intersection_confirm_delete.html"
    success_url = reverse_lazy("traffic:intersection_list")

    def form_valid(self, form):
        messages.success(self.request, "L'intersection a été supprimée avec succès.")
        return super().form_valid(form)


class RouteListView(LoginRequiredMixin, ListView):
    model = Route
    template_name = "traffic/route_list.html"
    context_object_name = "routes"
    paginate_by = 10

    def get_queryset(self):
        queryset = Route.objects.select_related("zone").prefetch_related("intersections")
        q = self.request.GET.get("q", "").strip()
        zone = self.request.GET.get("zone", "").strip()
        etat = self.request.GET.get("etat", "").strip()

        if q:
            queryset = queryset.filter(
                Q(nom__icontains=q)
                | Q(code__icontains=q)
                | Q(description__icontains=q)
            )

        if zone:
            queryset = queryset.filter(zone_id=zone)

        if etat:
            queryset = queryset.filter(etat=etat)

        return queryset.distinct().order_by("nom")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["zones"] = Zone.objects.filter(actif=True).order_by("nom")
        context["etat_choices"] = Route.ETAT_CHOICES
        context["selected_zone"] = self.request.GET.get("zone", "")
        context["selected_etat"] = self.request.GET.get("etat", "")
        context["q"] = self.request.GET.get("q", "")
        return context


class RouteDetailView(LoginRequiredMixin, DetailView):
    model = Route
    template_name = "traffic/route_detail.html"
    context_object_name = "route"

    def get_queryset(self):
        return (
            Route.objects.select_related("zone")
            .prefetch_related("route_intersections__intersection")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["route_intersections"] = self.object.route_intersections.select_related(
            "intersection"
        )
        context["rerouting_candidates"] = get_rerouting_candidates_for_route(self.object)[:5]
        context["related_incident_impacts"] = self.object.incident_impacts.select_related(
            "incident"
        )
        return context


class RouteCreateView(LoginRequiredMixin, CreateView):
    model = Route
    form_class = RouteForm
    template_name = "traffic/route_form.html"
    success_url = reverse_lazy("traffic:route_list")

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        form.save_intersections(self.object)
        messages.success(self.request, "La route a été créée avec succès.")
        return redirect(self.object.get_absolute_url())


class RouteUpdateView(LoginRequiredMixin, UpdateView):
    model = Route
    form_class = RouteForm
    template_name = "traffic/route_form.html"

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        form.save_intersections(self.object)
        messages.success(self.request, "La route a été modifiée avec succès.")
        return redirect(self.object.get_absolute_url())


class RouteDeleteView(LoginRequiredMixin, DeleteView):
    model = Route
    template_name = "traffic/route_confirm_delete.html"
    success_url = reverse_lazy("traffic:route_list")

    def form_valid(self, form):
        messages.success(self.request, "La route a été supprimée avec succès.")
        return super().form_valid(form)
