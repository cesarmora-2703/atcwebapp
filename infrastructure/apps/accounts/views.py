from django.shortcuts import render

# Create your views here.
import json
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

# Imports de Clean Architecture
from core.use_cases.register import RegisterUserUseCase
from core.use_cases.exceptions import UserAlreadyExistsError
from infrastructure.adapters import DjangoUserRepository, DjangoPasswordHasher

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
