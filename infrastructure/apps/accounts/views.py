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
    DjangoTokenGenerator
)

@method_decorator(csrf_exempt, name='dispatch') # Desactivar CSRF solo para prueba rápida API
class RegisterUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')

            # 1. Composición de Dependencias (Inyección Manual)
            # En proyectos grandes, esto se hace con un contenedor de DI
            repo = DjangoUserRepository()
            hasher = DjangoPasswordHasher()
            use_case = RegisterUserUseCase(user_repo=repo, hasher=hasher)

            # 2. Ejecución de la Lógica de Negocio
            user = use_case.execute(email=email, password=password)

            # 3. Respuesta
            return JsonResponse({
                "id": str(user.id),
                "email": user.email,
                "message": "User created successfully"
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
        except UserAlreadyExistsError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except ValueError as e: # Captura errores de validación de la Entidad
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            return JsonResponse({"error": "Internal Server Error"}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class LoginUserView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            # 1. Instanciar dependencias
            repo = DjangoUserRepository()
            hasher = DjangoPasswordHasher()
            use_case = LoginUserUseCase(repo, hasher)
            
            # 2. Ejecutar lógica pura
            user_entity = use_case.execute(data.get('email'), data.get('password'))
            
            # 3. Efecto secundario en Infraestructura: Crear sesión de Django
            # Necesitamos el objeto ORM para la función login() de Django
            orm_user = ORMUser.objects.get(id=user_entity.id)
            # Truco: Django requiere un atributo 'backend' si se loguea manualmente sin authenticate()
            # O podemos usar authenticate() si tuviéramos un Backend personalizado.
            # Para simplificar con Clean Arch, logueamos directo:
            orm_user.backend = 'django.contrib.auth.backends.ModelBackend' 
            login(request, orm_user)
            
            return JsonResponse({"message": "Login successful", "user_id": str(user_entity.id)})
            
        except InvalidCredentialsError:
            return JsonResponse({"error": "Invalid credentials"}, status=401)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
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
            use_case.execute(data.get('email'))
            
            # Siempre responder 200 OK por seguridad
            return JsonResponse({"message": "If the email exists, a reset link has been sent."})
            
        except Exception as e:
            return JsonResponse({"error": "Internal Error"}, status=500)