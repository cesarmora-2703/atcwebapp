from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
import json

# Core Imports
from core.use_cases.customers import CreateCustomerUseCase
from infrastructure.apps.customers.repository import DjangoCustomerRepository


# Create your views here.
class CustomerCreatePageView(LoginRequiredMixin, TemplateView):
    """Renderiza el HTML protegido. Si no hay login, redirige."""

    template_name = "customers/create.html"
    # login_url = "/login/"


class CustomerCreateApiView(View):
    """Endpoint que recibe el POST del formulario"""

    def post(self, request):
        # 1. Seguridad: Verificar autenticación manualmente o usar Mixin
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        try:
            data = json.loads(request.body)

            repo = DjangoCustomerRepository()
            use_case = CreateCustomerUseCase(repo)

            # Ejecutar lógica
            use_case.execute(data)

            return JsonResponse({"message": "Cliente creado exitosamente"}, status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
