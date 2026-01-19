from django.shortcuts import render
from django.views.generic import TemplateView
import json
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

from django.contrib.auth import login
from infrastructure.apps.accounts.models import ORMUser

# Imports de Clean Architecture
from core.use_cases.register import RegisterUserUseCase
from core.use_cases.login import LoginUserUseCase
from core.use_cases.password_recovery import RequestPasswordResetUseCase
from core.use_cases.exceptions import UserAlreadyExistsError, InvalidCredentialsError

# Adapters
from infrastructure.adapters import (
    DjangoUserRepository,
    DjangoPasswordHasher,
    DjangoEmailService,
    DjangoTokenGenerator,
)

from django.middleware.csrf import get_token


# --- HELPER PARA SETEAR COOKIES ---
def set_jwt_cookies(response, user):
    """Genera tokens y los inyecta en cookies seguras"""
    refresh = RefreshToken.for_user(user)

    # Cookie de Acceso (Corta duración)
    response.set_cookie(
        key="access_token",
        value=str(refresh.access_token),
        httponly=True,
        secure=False,  # CAMBIAR A True EN PRODUCCIÓN (HTTPS)
        samesite="Lax",
        max_age=settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds(),
    )

    # Cookie de Refresco (Larga duración)
    response.set_cookie(
        key="refresh_token",
        value=str(refresh),
        httponly=True,
        secure=False,  # CAMBIAR A True EN PRODUCCIÓN (HTTPS)
        samesite="Lax",
        max_age=settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds(),
    )
    return response


@method_decorator(
    csrf_exempt, name="dispatch"
)  # Desactivar CSRF solo para prueba rápida API
class RegisterUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get("email")
            password = data.get("password")

            # 1. Composición de Dependencias (Inyección Manual)
            # En proyectos grandes, esto se hace con un contenedor de DI
            repo = DjangoUserRepository()
            hasher = DjangoPasswordHasher()
            use_case = RegisterUserUseCase(user_repo=repo, hasher=hasher)

            # 2. Ejecución de la Lógica de Negocio
            user = use_case.execute(email=email, password=password)

            # 3. Respuesta
            return JsonResponse(
                {
                    "id": str(user.id),
                    "email": user.email,
                    "message": "User created successfully",
                },
                status=201,
            )

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except UserAlreadyExistsError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except ValueError as e:  # Captura errores de validación de la Entidad
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            return JsonResponse({"error": "Internal Server Error"}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
class LoginUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            # Lógica Pura
            repo = DjangoUserRepository()
            hasher = DjangoPasswordHasher()
            use_case = LoginUserUseCase(repo, hasher)
            user_entity = use_case.execute(data.get("email"), data.get("password"))

            # Infraestructura: Obtener usuario ORM para JWT
            orm_user = ORMUser.objects.get(id=user_entity.id)

            response = JsonResponse(
                {"message": "Login successful", "user": user_entity.email}
            )
            return set_jwt_cookies(response, orm_user)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=401)


@method_decorator(csrf_exempt, name="dispatch")
class RefreshTokenView(View):
    """Rota el token usando la cookie httpOnly 'refresh_token'"""

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if not refresh_token:
            return JsonResponse({"error": "No refresh token provided"}, status=401)

        try:
            # Verificar y decodificar el token viejo
            refresh = RefreshToken(refresh_token)

            # blacklistear el token usado (Rotación)
            # Nota: Esto requiere 'rest_framework_simplejwt.token_blacklist' en INSTALLED_APPS
            try:
                refresh.blacklist()
            except AttributeError:
                pass  # Si no está configurada la blacklist, ignoramos

            # Generar nuevos tokens. Necesitamos el user_id del payload
            user_id = refresh.payload["user_id"]
            user = ORMUser.objects.get(id=user_id)

            response = JsonResponse({"message": "Token refreshed"})
            return set_jwt_cookies(response, user)

        except (TokenError, InvalidToken, ORMUser.DoesNotExist) as e:
            return JsonResponse({"error": "Invalid refresh token"}, status=401)


@method_decorator(csrf_exempt, name="dispatch")
class LogoutUserView(View):
    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token ya inválido o expirado

        response = JsonResponse({"message": "Logout successful"})
        # Borrar cookies
        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")
        return response


@method_decorator(csrf_exempt, name="dispatch")
class RequestPasswordResetView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            # 1. Instanciar dependencias
            repo = DjangoUserRepository()
            email_service = DjangoEmailService()
            token_gen = DjangoTokenGenerator()

            use_case = RequestPasswordResetUseCase(repo, email_service, token_gen)

            # 2. Ejecutar
            use_case.execute(data.get("email"))

            # Siempre responder 200 OK por seguridad
            return JsonResponse(
                {"message": "If the email exists, a reset link has been sent."}
            )

        except Exception as e:
            return JsonResponse({"error": "Internal Error"}, status=500)


# ... (Tus vistas de API LoginUserView, etc. siguen arriba intactas) ...


# --- VISTAS DE UI (HTML) ---
class LoginPageView(TemplateView):
    template_name = "accounts/login.html"


class RegisterPageView(TemplateView):
    template_name = "accounts/register.html"


class ForgotPasswordPageView(TemplateView):
    template_name = "accounts/forgot-password.html"


class DashboardView(TemplateView):
    template_name = "dashboard.html"


class LogoutPageView(TemplateView):
    template_name = "accounts/logout.html"


class HomePageView(TemplateView):
    template_name = "home.html"
