from django.urls import path
from . import views

app_name = "configuration"

urlpatterns = [
    path("", views.ConfigurationView.as_view(), name="index"),
    path("localization/", views.LocalizationView.as_view(), name="localization_index"),
    path(
        "localization/countries/", views.CountryListView.as_view(), name="country_list"
    ),
    path(
        "localization/countries/create/",
        views.CountryCreateView.as_view(),
        name="country_create",
    ),
    path(
        "localization/countries/<pk>/update/",
        views.CountryUpdateView.as_view(),
        name="country_update",
    ),
    path(
        "localization/departments/",
        views.DepartmentListView.as_view(),
        name="department_list",
    ),
    path(
        "localization/departments/create/",
        views.DepartmentCreateView.as_view(),
        name="department_create",
    ),
    path(
        "localization/departments/<pk>/update/",
        views.DepartmentUpdateView.as_view(),
        name="department_update",
    ),
    path(
        "localization/cities/",
        views.CityListView.as_view(),
        name="city_list",
    ),
    path(
        "localization/cities/create/",
        views.CityCreateView.as_view(),
        name="city_create",
    ),
    path(
        "localization/cities/<pk>/update/",
        views.CityUpdateView.as_view(),
        name="city_update",
    ),
]
