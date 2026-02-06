from django.shortcuts import render
from django.views.generic import TemplateView, ListView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from infrastructure.apps.customers.models import Country, Department, City


# Create your views here.
class ConfigurationView(LoginRequiredMixin, TemplateView):
    template_name = "configuration/index.html"
    login_url = reverse_lazy("page_login")


class LocalizationView(LoginRequiredMixin, TemplateView):
    template_name = "configuration/localization.html"
    login_url = reverse_lazy("page_login")


class CountryListView(LoginRequiredMixin, ListView):
    model = Country
    template_name = "configuration/country_list.html"
    context_object_name = "object_list"

    def get_queryset(self):
        return Country.objects.all().order_by("name")


class CountryCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Country
    fields = ["id", "name"]
    template_name = "configuration/country_form.html"
    success_url = reverse_lazy("configuration:country_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class CountryUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Country
    fields = ["name"]
    template_name = "configuration/country_form.html"
    success_url = reverse_lazy("configuration:country_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = "configuration/department_list.html"
    context_object_name = "object_list"

    def get_queryset(self):
        qs = (
            Department.objects.select_related("country")
            .all()
            .order_by("country__name", "name")
        )
        country_id = self.request.GET.get("country_id")
        if country_id:
            qs = qs.filter(country_id=country_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["countries"] = Country.objects.all().order_by("name")
        context["selected_country_id"] = self.request.GET.get("country_id", "")
        return context


class DepartmentCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Department
    fields = ["country", "name"]
    template_name = "configuration/department_form.html"
    success_url = reverse_lazy("configuration:department_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class DepartmentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Department
    fields = ["country", "name"]
    template_name = "configuration/department_form.html"
    success_url = reverse_lazy("configuration:department_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class CityListView(LoginRequiredMixin, ListView):
    model = City
    template_name = "configuration/city_list.html"
    context_object_name = "object_list"

    def get_queryset(self):
        qs = (
            City.objects.select_related("department", "department__country")
            .all()
            .order_by("department__country__name", "department__name", "name")
        )
        country_id = self.request.GET.get("country_id")
        if country_id:
            qs = qs.filter(department__country_id=country_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["countries"] = Country.objects.all().order_by("name")
        context["selected_country_id"] = self.request.GET.get("country_id", "")
        return context


class CityCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = City
    fields = ["department", "name"]
    template_name = "configuration/city_form.html"
    success_url = reverse_lazy("configuration:city_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class CityUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = City
    fields = ["department", "name"]
    template_name = "configuration/city_form.html"
    success_url = reverse_lazy("configuration:city_list")

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser
