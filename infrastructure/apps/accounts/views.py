from django.shortcuts import render

# Create your views here.
import json
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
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
from rest_framework_simplejwt.tokens import RefreshToken
from django.middleware.csrf import get_token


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

            # 1. Instanciar dependencias
            repo = DjangoUserRepository()
            hasher = DjangoPasswordHasher()
            use_case = LoginUserUseCase(repo, hasher)
            # Ejecutar lógica pura
            user_entity = use_case.execute(data.get("email"), data.get("password"))

            # 2. Generación de Tokens (Infraestructura - SimpleJWT)
            # Necesitamos el usuario ORM para SimpleJWT
            orm_user = ORMUser.objects.get(id=user_entity.id)
            refresh = RefreshToken.for_user(orm_user)
            
            # 3. Respuesta con Cookies HttpOnly
            response = JsonResponse({
                "message": "Login successful", 
                "user": user_entity.email
                # NO enviamos los tokens en el cuerpo del JSON
            })
            
            # Cookie de Access Token
            response.set_cookie(
                key='access_token',
                value=str(refresh.access_token),
                httponly=True,  # <--- Seguridad Crítica
                secure=False,   # True en Producción (HTTPS)
                samesite='Lax',
                max_age=15 * 60 # 15 minutos
            )
            
            # Cookie de Refresh Token
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,  # <--- Seguridad Crítica
                secure=False,   # True en Producción
                samesite='Lax',
                max_age=24 * 60 * 60 # 1 día
            )
            
            return response
            
        except InvalidCredentialsError:
            return JsonResponse({"error": "Invalid credentials"}, status=401)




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
