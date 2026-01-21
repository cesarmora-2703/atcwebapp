from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
import json

# Core Imports
from infrastructure.apps.customers.repository import DjangoCustomerRepository
from dataclasses import asdict
from infrastructure.config.container import Container
from django.urls import reverse_lazy


# Create your views here.
class CustomerCreatePageView(LoginRequiredMixin, TemplateView):
    """Renderiza el HTML protegido. Si no hay login, redirige."""

    template_name = "customers/create.html"
    login_url = reverse_lazy("page_login")


class CustomerCreateApiView(View):
    """Endpoint que recibe el POST del formulario"""

    def post(self, request):
        # 1. Seguridad: Verificar autenticación manualmente o usar Mixin
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        try:
            data = json.loads(request.body)

            # Nuevo: Asegurar que user_id esté presente
            # Si no viene en el request, usar el usuario autenticado
            if "user_id" not in data:
                data["user_id"] = str(request.user.id)

            use_case = Container.create_customer_use_case()

            # Ejecutar lógica
            customer = use_case.execute(data)

            return JsonResponse(
                {
                    "message": "Cliente creado exitosamente",
                    "customer_id": str(customer.id),
                },
                status=201,
            )
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except KeyError as e:
            return JsonResponse(
                {"error": f"Missing required field: {str(e)}"}, status=400
            )
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


# --- VISTA HTML (UI) ---
class CustomerListPageView(LoginRequiredMixin, TemplateView):
    template_name = "customers/list.html"
    login_url = reverse_lazy("page_login")


# --- VISTA API (JSON) ---
class CustomerListApiView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        try:
            use_case = Container.list_customers_use_case()
            customers = use_case.execute()

            # Serialización Manual (Entidad -> Dict -> JSON)
            # No usamos DRF Serializers para no acoplar, usamos Python nativo.
            data = []
            for c in customers:
                c_dict = asdict(c)
                # Ajustes para datos que no son serializables por defecto (Enum, UUID)
                c_dict["id"] = str(c.id)
                c_dict["user_id"] = str(c.user_id)  # Nuevo: incluir user_id
                c_dict["id_type"] = c.id_type.value
                # Aplanamos location para facilitar mostrarlo en tabla
                c_dict["city_display"] = f"{c.location.city}, {c.location.department}"
                # Asegurar que los emails estén presentes con los nombres correctos
                c_dict["customer_email"] = c.customer_email
                c_dict["billing_email"] = c.billing_email
                data.append(c_dict)

            return JsonResponse(data, safe=False)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


# --- API OPTIONS (Dropdowns) ---
from infrastructure.apps.customers.models import Department, City


class LocationOptionsApiView(View):
    def get(self, request):
        """Retorna lista jerárquica de Deptos y Ciudades para el frontend"""
        # Estructura: [ { id, name, cities: [ {id, name}, ... ] }, ... ]

        departments = (
            Department.objects.prefetch_related("city_set").all().order_by("name")
        )

        data = []
        for dept in departments:
            cities_data = [
                {"id": city.id, "name": city.name}
                for city in dept.city_set.all().order_by("name")
            ]
            data.append({"id": dept.id, "name": dept.name, "cities": cities_data})

        return JsonResponse(data, safe=False)
