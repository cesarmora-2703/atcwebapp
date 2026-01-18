from django.urls import path
from .views import (
    CustomerCreatePageView,
    CustomerCreateApiView,
    CustomerListPageView,
    CustomerListApiView,
    LocationOptionsApiView,
)


urlpatterns = [
    # UI
    path("create/", CustomerCreatePageView.as_view(), name="customer_create_page"),
    path(
        "list/", CustomerListPageView.as_view(), name="customer_list_page"
    ),  # <--- Nueva ruta
    # API
    path(
        "api/customers/create/",
        CustomerCreateApiView.as_view(),
        name="api_create_customer",
    ),
    path(
        "api/customers/list/",
        CustomerListApiView.as_view(),
        name="customer_list_api",
    ),
    path(
        "api/customers/locations/",
        LocationOptionsApiView.as_view(),
        name="api_locations",
    ),
]
