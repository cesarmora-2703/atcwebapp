from rest_framework_simplejwt.authentication import JWTAuthentication
from django.utils.functional import SimpleLazyObject
from django.contrib.auth.models import AnonymousUser


class JWTAuthCookieMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Intentamos obtener la cookie 'access_token'
        access_token = request.COOKIES.get("access_token")

        # Si existe y NO hay ya un header de autorización
        if access_token:
            # 1. Inyectamos el token en el header para DRF
            if "HTTP_AUTHORIZATION" not in request.META:
                request.META["HTTP_AUTHORIZATION"] = f"Bearer {access_token}"

            # 2. Autenticamos para Vistas Django (TemplateViews, LoginRequiredMixin)
            # Solo si el usuario actual es Anonymous (no entró por sesión normal)
            if not hasattr(request, "user") or request.user.is_anonymous:
                try:
                    auth = JWTAuthentication()
                    # auth.authenticate verifica la firma y expiración
                    result = auth.authenticate(request)
                    if result is not None:
                        user, token = result
                        request.user = user
                except Exception:
                    # Si el token es inválido o expiró, dejamos que siga como Anonymous
                    pass

        response = self.get_response(request)
        return response
