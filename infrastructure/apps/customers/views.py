from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
import json
import math

# Core Imports
from infrastructure.apps.customers.repository import DjangoCustomerRepository
from dataclasses import asdict
from infrastructure.config.container import Container
from django.urls import reverse_lazy
import uuid

# DTO Imports
from core.dto import (
    CreateCustomerRequestDTO,
    UpdateCustomerRequestDTO,
    CustomerResponseDTO,
    CustomerListResponseDTO,
    LocationOptionsResponseDTO,
    LocationDTO,
    ValidationError,
)
from core.dto.mappers import RequestToEntityMapper, EntityToDTOMapper


def to_uuid(cid) -> uuid.UUID:
    """Safely convert a value to UUID object, handling strings and existing UUID objects."""
    if isinstance(cid, uuid.UUID):
        return cid
    return uuid.UUID(str(cid))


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

            # Ensure user_id is present
            if "user_id" not in data:
                data["user_id"] = str(request.user.id)

            # Prepare location DTO if present
            location_data = data.get("location")
            location_dto = None
            if location_data:
                location_dto = LocationDTO(
                    address=location_data.get("address", ""),
                    city=location_data.get("city", ""),
                    department=location_data.get("department", ""),
                    neighborhood=location_data.get("neighborhood", ""),
                    locality=location_data.get("locality", ""),
                    postal_zone=location_data.get("postal_zone", ""),
                )

            # Create and validate DTO
            dto = CreateCustomerRequestDTO(
                user_id=data.get("user_id", ""),
                id_type=data.get("id_type", ""),
                id_number=data.get("id_number", ""),
                first_name=data.get("first_name", ""),
                last_name=data.get("last_name", ""),
                company_name=data.get("company_name", ""),
                customer_email=data.get("customer_email", ""),
                billing_email=data.get("billing_email", ""),
                phone_1=data.get("phone_1", ""),
                phone_2=data.get("phone_2", ""),
                website=data.get("website", ""),
                location=location_dto,
                # Fallback flat fields
                address=data.get("address", ""),
                city=data.get("city", ""),
                department=data.get("department", ""),
                neighborhood=data.get("neighborhood", ""),
                locality=data.get("locality", ""),
                postal_zone=data.get("postal_zone", ""),
                country_id=data.get("country_id"),
            )
            dto.validate()

            # Convert DTO to dict for use case
            use_case_data = RequestToEntityMapper.create_customer_dto_to_dict(dto)

            use_case = Container.create_customer_use_case()

            # Ejecutar lógica
            customer = use_case.execute(use_case_data)

            return JsonResponse(
                {
                    "message": "Cliente creado exitosamente",
                    "customer_id": str(customer.id),
                },
                status=201,
            )
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except ValidationError as e:
            return JsonResponse({"error": e.message}, status=400)
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except KeyError as e:
            return JsonResponse(
                {"error": f"Missing required field: {str(e)}"}, status=400
            )
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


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
            page = int(request.GET.get("page", 1))
            limit = int(request.GET.get("limit", 7))

            # IDOR prevention: staff see all; CUSTOMER role only sees their own customers
            user_repo = Container.user_repository()
            user_entity = user_repo.get_by_id(request.user.id)
            filter_by_user_id = None
            if user_entity and not Container.permission_service().can_manage_customers(
                user_entity
            ):
                filter_by_user_id = request.user.id

            use_case = Container.list_customers_use_case()
            customers, total_count = use_case.execute(
                page=page,
                limit=limit,
                filter_by_user_id=filter_by_user_id,
            )

            # Serialización Manual
            results = []
            for c in customers:
                c_dict = asdict(c)
                c_dict["id"] = str(c.id)
                c_dict["user_id"] = str(c.user_id)
                c_dict["id_type"] = c.id_type.value
                c_dict["city_display"] = f"{c.location.city}, {c.location.department}"
                c_dict["customer_email"] = c.customer_email
                c_dict["billing_email"] = c.billing_email
                c_dict["website"] = c.website
                c_dict["is_active"] = c.is_active
                c_dict["created_at"] = (
                    c.created_at.isoformat() if c.created_at else None
                )
                c_dict["modified_at"] = (
                    c.modified_at.isoformat() if c.modified_at else None
                )
                results.append(c_dict)

            # Construir respuesta estilo DRF
            host = request.get_host()
            scheme = request.scheme
            base_url = f"{scheme}://{host}{request.path}"

            next_page = None
            if (page * limit) < total_count:
                next_page = f"{base_url}?page={page + 1}&limit={limit}"

            prev_page = None
            if page > 1:
                prev_page = f"{base_url}?page={page - 1}&limit={limit}"

            # Calcular metadata de páginas
            total_pages = math.ceil(total_count / limit)

            return JsonResponse(
                {
                    "count": total_count,
                    "next": next_page,
                    "previous": prev_page,
                    "results": results,
                    "current_page": page,
                    "total_pages": total_pages,
                }
            )
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class CustomerDetailApiView(View):
    def get(self, request, customer_id):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        try:
            cid = to_uuid(customer_id)
            # IDOR prevention: staff can see any customer; CUSTOMER role only their own
            user_repo = Container.user_repository()
            user_entity = user_repo.get_by_id(request.user.id)
            filter_by_user_id = None
            if user_entity and not Container.permission_service().can_manage_customers(
                user_entity
            ):
                filter_by_user_id = request.user.id

            use_case = Container.get_customer_use_case()
            customer = use_case.execute(cid, filter_by_user_id=filter_by_user_id)

            c_dict = asdict(customer)
            c_dict["id"] = str(customer.id)
            c_dict["user_id"] = str(customer.user_id)
            c_dict["id_type"] = customer.id_type.value
            c_dict["city_id"] = customer.city_id
            c_dict["department_id"] = customer.department_id
            # Convert timestamps to ISO format if they exist
            c_dict["created_at"] = (
                customer.created_at.isoformat() if customer.created_at else None
            )
            c_dict["modified_at"] = (
                customer.modified_at.isoformat() if customer.modified_at else None
            )
            return JsonResponse(c_dict)
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class CustomerDetailPageView(LoginRequiredMixin, TemplateView):
    template_name = "customers/detail.html"
    login_url = reverse_lazy("page_login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["customer_id"] = self.kwargs.get("customer_id")
        return context


class CustomerEditPageView(LoginRequiredMixin, TemplateView):
    template_name = "customers/edit.html"
    login_url = reverse_lazy("page_login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["customer_id"] = self.kwargs.get("customer_id")
        return context


class CustomerUpdateApiView(View):
    def post(self, request, customer_id):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        # Usar PermissionService
        # Necesitamos convertir ORMUser (request.user) a Entity User
        user_repo = Container.user_repository()
        user_entity = user_repo.get_by_id(request.user.id)

        if not user_entity or not Container.permission_service().can_manage_customers(
            user_entity
        ):
            return JsonResponse({"error": "Forbidden: Staff only"}, status=403)

        try:
            data = json.loads(request.body)

            # Usar DTO para validación
            location_data = data.get("location")
            location_dto = None
            if location_data:
                location_dto = LocationDTO(
                    address=location_data.get("address", ""),
                    city=location_data.get("city", ""),
                    department=location_data.get("department", ""),
                    neighborhood=location_data.get("neighborhood", ""),
                    locality=location_data.get("locality", ""),
                    postal_zone=location_data.get("postal_zone", ""),
                )

            dto = UpdateCustomerRequestDTO(
                id_type=data.get("id_type"),
                id_number=data.get("id_number"),
                first_name=data.get("first_name"),
                last_name=data.get("last_name"),
                company_name=data.get("company_name"),
                customer_email=data.get("customer_email"),
                billing_email=data.get("billing_email"),
                phone_1=data.get("phone_1"),
                phone_2=data.get("phone_2"),
                website=data.get("website"),
                location=location_dto,
                # Flat fields
                address=data.get("address"),
                city=data.get("city"),
                department=data.get("department"),
                neighborhood=data.get("neighborhood"),
                locality=data.get("locality"),
                postal_zone=data.get("postal_zone"),
                country_id=data.get("country_id"),
            )
            dto.validate()

            # Mapear a dict para el use case
            use_case_data = RequestToEntityMapper.update_customer_dto_to_dict(dto)

            use_case = Container.update_customer_use_case()
            customer = use_case.execute(to_uuid(customer_id), use_case_data)

            return JsonResponse({"message": "Cliente actualizado correctamente"})
        except ValidationError as e:
            return JsonResponse({"error": e.message}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


class CustomerDeleteApiView(View):
    def post(self, request, customer_id):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        # Usar PermissionService
        user_repo = Container.user_repository()
        user_entity = user_repo.get_by_id(request.user.id)

        if not user_entity or not Container.permission_service().can_manage_customers(
            user_entity
        ):
            return JsonResponse({"error": "Forbidden: Staff only"}, status=403)

        try:
            use_case = Container.delete_customer_use_case()
            use_case.execute(to_uuid(customer_id))
            return JsonResponse({"message": "Cliente desactivado correctamente"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


# --- API OPTIONS (Dropdowns) ---
from infrastructure.apps.customers.models import Department, City, Country


class LocationOptionsApiView(View):
    def get(self, request):
        """Retorna lista jerárquica de Deptos y Ciudades para el frontend"""
        country_id = request.GET.get("country_id")
        use_case = Container.get_location_options_use_case()
        location_data = use_case.execute(country_id)

        data = {
            "countries": [
                {"id": c.id, "name": c.name} for c in location_data["countries"]
            ],
            "departments": [],
        }

        for dept in location_data["departments"]:
            cities_data = [{"id": city.id, "name": city.name} for city in dept.cities]
            data["departments"].append(
                {
                    "id": dept.id,
                    "name": dept.name,
                    "country_id": dept.country_id,
                    "cities": cities_data,
                }
            )

        return JsonResponse(data, safe=False)
