from django.urls import path
from .views import CustomerCreatePageView, CustomerCreateApiView

urlpatterns = [
    path("create/", CustomerCreatePageView.as_view(), name="customer_create"),
    path("api/create/", CustomerCreateApiView.as_view, name="api_create_customer"),
]
