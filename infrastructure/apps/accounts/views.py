from django.shortcuts import render
from django.views.generic import TemplateView
import json
import uuid
import logging
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django_ratelimit.decorators import ratelimit
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from .models import BlacklistedToken

from django.contrib.auth import login, logout
from infrastructure.apps.accounts.models import ORMUser

# Imports de Clean Architecture
from core.use_cases.exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
    UnauthorizedRoleError,
)
from core.domain.value_objects import UserRole
from core.dto import (
    RegisterUserRequestDTO,
    LoginUserRequestDTO,
    UserResponseDTO,
    AdminRegisterStaffRequestDTO,
    UpdateUserProfileRequestDTO,
    PasswordResetRequestDTO,
    PasswordResetConfirmDTO,
    ActivateUserDTO,
    LoginResponseDTO,
    ValidationError,
)

# Adapters
from infrastructure.config.container import Container

from django.middleware.csrf import get_token


# --- HELPER PARA SETEAR COOKIES ---
def set_jwt_cookies(response, access_token, refresh_token):
    """Inyecta tokens en cookies seguras"""
    # SECURITY FIX: Use secure cookies in production
    is_production = not settings.DEBUG

    # Cookie de Acceso (Corta duración)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=is_production,  # SECURITY FIX: True in production, False in development
        samesite="Lax",
        max_age=settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds(),
    )

    # Cookie de Refresco (Larga duración)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=is_production,  # SECURITY FIX: True in production, False in development
        samesite="Lax",
        max_age=settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds(),
    )
    return response


@method_decorator(
    csrf_exempt, name="dispatch"
)  # Desactivar CSRF solo para prueba rápida API
@method_decorator(ratelimit(key="ip", rate="5/m", method="POST"), name="dispatch")
class RegisterUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            # Create and validate DTO
            dto = RegisterUserRequestDTO(
                email=data.get("email", ""),
                password=data.get("password", ""),
                confirm_password=data.get("confirmPassword"),
                role=data.get("role", "CUSTOMER"),
                profile=data.get("profile", {}),
            )
            dto.validate()

            # Convert DTO role string to enum
            role = UserRole(dto.role)

            # 1. Composición de Dependencias (Container)
            use_case = Container.register_user_use_case()

            # 2. Ejecución de la Lógica de Negocio
            user = use_case.execute(
                email=dto.email,
                password=dto.password,
                role=role,
                profile_data=dto.profile,
            )

            # 3. Respuesta (siempre genérica por seguridad)
            return JsonResponse(
                {"message": "Registration request received"},
                status=201,
            )

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except ValidationError as e:
            return JsonResponse({"error": e.message}, status=400)
        except UserAlreadyExistsError:
            # Silenciar para evitar enumeración de cuentas
            return JsonResponse(
                {"message": "Registration request received"},
                status=200,
            )
        except UnauthorizedRoleError as e:
            return JsonResponse({"error": str(e)}, status=403)
        except ValueError as e:  # Captura errores de validación de la Entidad
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            return JsonResponse({"error": "Internal Server Error"}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
class AdminRegisterStaffView(View):
    """Admin-only endpoint for registering staff members"""

    def post(self, request):
        # 1. Verificar autenticación (Ya hecha por JWTAuthCookieMiddleware)
        if not request.user.is_authenticated:
            return JsonResponse(
                {"error": "Authentication required. Please login."},
                status=401,
            )

        # 2. Verificar que el usuario autenticado sea admin o manager
        if not (request.user.is_staff or request.user.role in ["ADMIN", "MANAGER"]):
            return JsonResponse(
                {
                    "error": "Admin or Manager privileges required to register staff members."
                },
                status=403,
            )

        # Procesar registro de staff
        try:
            data = json.loads(request.body)
            email = data.get("email")
            password = data.get("password")
            role_str = data.get("role", "EMPLOYEE")

            # Validar que el rol sea de staff
            try:
                role = UserRole(role_str)
            except ValueError:
                return JsonResponse({"error": "Invalid role specified."}, status=400)

            # Solo permitir roles de staff
            staff_roles = [
                UserRole.ADMIN,
                UserRole.MANAGER,
                UserRole.EMPLOYEE,
                UserRole.TECHNICIAN,
                UserRole.DELIVERY,
            ]
            if role not in staff_roles:
                return JsonResponse(
                    {
                        "error": "Only staff roles can be registered through this endpoint."
                    },
                    status=400,
                )

            profile_data = data.get("profile", {})

            # Ejecutar use case con allow_staff_roles=True
            use_case = Container.register_user_use_case()
            user = use_case.execute(
                email=email,
                password=password,
                role=role,
                profile_data=profile_data,
                allow_staff_roles=True,
            )

            return JsonResponse(
                {
                    "id": str(user.id),
                    "email": user.email,
                    "role": user.role.value,
                    "message": "Staff member created successfully",
                },
                status=201,
            )

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except UserAlreadyExistsError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            return JsonResponse({"error": "Internal Server Error"}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="5/m", method="POST"), name="dispatch")
class LoginUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            # Create and validate DTO
            dto = LoginUserRequestDTO(
                email=data.get("email", ""), password=data.get("password", "")
            )
            dto.validate()

            # Lógica Pura
            use_case = Container.login_user_use_case()
            result = use_case.execute(dto.email, dto.password)

            # result = {"user": entity, "tokens": dict}
            user_entity = result["user"]
            tokens = result["tokens"]

            response = JsonResponse(
                {"message": "Login successful", "user": user_entity.email}
            )
            return set_jwt_cookies(response, tokens["access"], tokens["refresh"])

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except ValidationError as e:
            return JsonResponse({"error": e.message}, status=400)
        except InvalidCredentialsError as e:
            return JsonResponse({"error": str(e)}, status=401)
        except Exception as e:
            # Error inesperado (como el de datetimes) debe ser 500
            return JsonResponse({"error": "Internal Server Error"}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="10/m", method="POST"), name="dispatch")
class RefreshTokenView(View):
    """Rota el token usando la cookie httpOnly 'refresh_token'"""

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if not refresh_token:
            return JsonResponse({"error": "No refresh token provided"}, status=401)

        try:
            # SECURITY FIX: Check if token is blacklisted before rotation
            if BlacklistedToken.objects.filter(token=refresh_token).exists():
                security_logger = logging.getLogger("security")
                security_logger.warning(
                    f"Attempt to use blacklisted refresh token",
                    extra={"ip": request.META.get("REMOTE_ADDR")},
                )
                return JsonResponse({"error": "Token has been revoked"}, status=401)

            # Verificar y decodificar el token viejo
            refresh = RefreshToken(refresh_token)

            # blacklistear el token usado (Rotación)
            try:
                refresh.blacklist()
                # Also add to our custom blacklist for extra security
                BlacklistedToken.objects.get_or_create(token=refresh_token)
            except AttributeError:
                pass

            # Generar nuevos tokens. Necesitamos el user_id del payload
            user_id = refresh.payload["user_id"]
            user = ORMUser.objects.get(id=user_id)

            # Generar par nuevo (acoplado a simplejwt por ahora en esta vista)
            new_refresh = RefreshToken.for_user(user)

            response = JsonResponse({"message": "Token refreshed"})
            return set_jwt_cookies(
                response, str(new_refresh.access_token), str(new_refresh)
            )

        except (TokenError, InvalidToken, ORMUser.DoesNotExist) as e:
            return JsonResponse({"error": "Invalid refresh token"}, status=401)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="20/m", method="POST"), name="dispatch")
class LogoutUserView(View):
    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token ya inválido o expirado

        # Blacklist access token if present
        access_token = request.COOKIES.get("access_token")
        if access_token:
            BlacklistedToken.objects.get_or_create(token=access_token)

        # Clear Django session if present (for admin logout)
        logout(request)

        response = JsonResponse({"message": "Logout successful"})
        # Borrar cookies
        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")
        return response


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="3/h", method="POST"), name="dispatch")
class RequestPasswordResetView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)

            # 1. Instanciar dependencias
            use_case = Container.request_password_reset_use_case()

            # 2. Ejecutar
            use_case.execute(data.get("email"))

            # Siempre responder 200 OK por seguridad
            return JsonResponse(
                {"message": "If the email exists, a reset link has been sent."}
            )

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="5/m", method="POST"), name="dispatch")
class ResetPasswordConfirmView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            uidb64 = data.get("uid")
            token = data.get("token")
            new_password = data.get("new_password")

            if not all([uidb64, token, new_password]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            # 1. Instanciar dependencias
            use_case = Container.reset_password_confirm_use_case()

            # 2. Ejecutar
            success = use_case.execute(uidb64, token, new_password)

            if success:
                return JsonResponse({"message": "Password reset successfully"})
            else:
                return JsonResponse({"error": "Invalid token or user"}, status=400)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="10/m", method="POST"), name="dispatch")
class ActivateUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            uidb64 = data.get("uid")
            token = data.get("token")

            if not all([uidb64, token]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            # 1. Instanciar dependencias
            use_case = Container.activate_user_use_case()

            # 2. Ejecutar
            success = use_case.execute(uidb64, token)

            if success:
                return JsonResponse({"message": "Account activated successfully"})
            else:
                return JsonResponse({"error": "Invalid token or user"}, status=400)

        except Exception as e:
            return JsonResponse({"error": "Internal Error"}, status=500)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ratelimit(key="ip", rate="30/m", method="POST"), name="dispatch")
class UpdateUserProfileApiView(View):
    def post(self, request):
        # 1. Auth check
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Unauthorized"}, status=401)

        try:
            data = json.loads(request.body)

            # SECURITY FIX: IDOR Prevention - Validate target user ownership
            target_id_str = data.get("user_id", str(request.user.id))
            target_uuid = uuid.UUID(target_id_str)

            # SECURITY FIX: Only allow self-update OR staff/admin updates
            is_self_update = str(request.user.id) == str(target_uuid)
            is_staff = request.user.is_staff or request.user.role in [
                "ADMIN",
                "MANAGER",
            ]

            if not is_self_update and not is_staff:
                # Log security event
                import logging

                security_logger = logging.getLogger("security")
                security_logger.warning(
                    f"IDOR attempt: User {request.user.id} tried to update profile of user {target_uuid}",
                    extra={
                        "user_id": str(request.user.id),
                        "target_id": str(target_uuid),
                    },
                )
                return JsonResponse(
                    {"error": "Forbidden: You can only update your own profile"},
                    status=403,
                )

            # User Entity conversion
            user_repo = Container.user_repository()
            actor_entity = user_repo.get_by_id(request.user.id)

            use_case = Container.update_user_use_case()
            updated_user = use_case.execute(actor_entity, target_uuid, data)

            return JsonResponse({"message": "Profile updated successfully"})

        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=403)
        except Exception as e:
            # SECURITY FIX: Don't expose internal errors
            import logging

            logger = logging.getLogger(__name__)
            logger.error(f"Error updating profile: {str(e)}", exc_info=True)
            return JsonResponse({"error": "Internal server error"}, status=500)


# --- VISTAS DE UI (HTML) ---
class LoginPageView(TemplateView):
    template_name = "accounts/login.html"


class RegisterPageView(TemplateView):
    template_name = "accounts/register.html"


class AdminRegisterStaffPageView(TemplateView):
    """Admin page for registering staff members"""

    template_name = "accounts/register_staff.html"


class ForgotPasswordPageView(TemplateView):
    template_name = "accounts/forgot-password.html"


class ResetPasswordConfirmPageView(TemplateView):
    template_name = "accounts/reset-password-confirm.html"


class DashboardView(TemplateView):
    template_name = "dashboard.html"


class LogoutPageView(TemplateView):
    template_name = "accounts/logout.html"


class HomePageView(TemplateView):
    template_name = "home.html"


from django.contrib.auth.mixins import LoginRequiredMixin


class ProfileEditPageView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/profile_edit.html"
    login_url = "/login/"  # Adjust if needed

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pass user data. request.user is available in template,
        # but we might want the full domain entity or specific profile dict structure.
        # Django template can access request.user.profile_data directly if needed.
        return context
