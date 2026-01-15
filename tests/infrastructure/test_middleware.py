import pytest
from django.test import RequestFactory, Client
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import RefreshToken
from infrastructure.apps.accounts.models import ORMUser
from infrastructure.middleware import JWTAuthCookieMiddleware

@pytest.mark.django_db
def test_middleware_extracts_token_from_cookie():
    # 1. Crear usuario y token real
    user = ORMUser.objects.create_user(email="middleware@test.com", password="pass")
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)

    # 2. Simular petición con Cookie (sin Header Authorization)
    factory = RequestFactory()
    request = factory.get('/api/protected/')
    request.COOKIES['access_token'] = access_token
    
    # 3. Ejecutar Middleware
    middleware = JWTAuthCookieMiddleware(lambda r: None)
    middleware(request)

    # 4. Verificar que el header fue inyectado
    assert 'HTTP_AUTHORIZATION' in request.META
    assert request.META['HTTP_AUTHORIZATION'] == f'Bearer {access_token}'