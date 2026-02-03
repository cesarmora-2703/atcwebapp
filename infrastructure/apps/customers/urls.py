from django.urls import path
from .views import (
    CustomerCreatePageView,
    CustomerCreateApiView,
    CustomerListPageView,
    CustomerListApiView,
    LocationOptionsApiView,
    CustomerEditPageView,
    CustomerUpdateApiView,
    CustomerDeleteApiView,
    CustomerDetailApiView,
    CustomerDetailPageView,
)


urlpatterns = [
    # UI
    path("create/", CustomerCreatePageView.as_view(), name="customer_create_page"),
    path("list/", CustomerListPageView.as_view(), name="customer_list_page"),
    path(
        "edit/<uuid:customer_id>/",
        CustomerEditPageView.as_view(),
        name="customer_edit_page",
    ),
    path(
        "detail/<uuid:customer_id>/",
        CustomerDetailPageView.as_view(),
        name="customer_detail_page",
    ),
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
        "api/customers/detail/<uuid:customer_id>/",
        CustomerDetailApiView.as_view(),
        name="customer_detail_api",
    ),
    path(
        "api/customers/update/<uuid:customer_id>/",
        CustomerUpdateApiView.as_view(),
        name="customer_update_api",
    ),
    path(
        "api/customers/delete/<uuid:customer_id>/",
        CustomerDeleteApiView.as_view(),
        name="customer_delete_api",
    ),
    path(
        "api/customers/locations/",
        LocationOptionsApiView.as_view(),
        name="api_locations",
    ),
]
