import pytest
import json
from django.test import Client
from infrastructure.apps.accounts.models import ORMUser
from django.contrib.auth.hashers import make_password


@pytest.mark.django_db
def test_api_register_user_success():
    """Prueba de integración: HTTP -> Vista -> Caso de Uso -> DB"""
    client = Client()
    data = {"email": "integration@test.com", "password": "securepassword123"}

    response = client.post(
        "/api/register/", data=json.dumps(data), content_type="application/json"
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Registration request received"

    # Verificar que realmente se guardó en la DB real de Django
    assert ORMUser.objects.count() == 1
    user_db = ORMUser.objects.first()
    assert user_db.email == "integration@test.com"
    assert user_db.password != "secure123"  # Debe estar hasheada


@pytest.mark.django_db
def test_api_register_duplicate_email():
    client = Client()
    # Crear usuario previo directamente en ORM
    ORMUser.objects.create(
        email="dup@test.com", password=make_password("somepassword123")
    )

    data = {"email": "dup@test.com", "password": "newpassword123"}
    response = client.post(
        "/api/register/", data=json.dumps(data), content_type="application/json"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Registration request received"
