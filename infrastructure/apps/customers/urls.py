from django.urls import path
from .views import (
    CustomerCreatePageView,
    CustomerCreateApiView,
    CustomerListPageView,  # <--- Nuevas vistas
    CustomerListApiView,
)


urlpatterns = [
    # UI
    path("create/", CustomerCreatePageView.as_view(), name="customer_create"),
    path(
        "list/", CustomerListPageView.as_view(), name="customer_list_page"
    ),  # <--- Nueva ruta
    # API
    path("api/create/", CustomerCreateApiView.as_view, name="api_create_customer"),
    path(
        "api/list/", CustomerListApiView.as_view(), name="customer_list_api"
    ),  # <--- Nueva ruta
]
