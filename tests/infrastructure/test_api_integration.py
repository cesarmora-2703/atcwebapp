import pytest
import json
from django.test import Client
from infrastructure.apps.accounts.models import ORMUser


@pytest.mark.django_db
def test_api_register_user_success():
    """Prueba de integración: HTTP -> Vista -> Caso de Uso -> DB"""
    client = Client()
    data = {"email": "integration@test.com", "password": "secure123"}
    
    response = client.post(
        "/api/register/", 
        data=json.dumps(data), 
        content_type="application/json"
    )

    assert response.status_code == 201
    assert response.json()["email"] == "integration@test.com"
    
    # Verificar que realmente se guardó en la DB real de Django
    assert ORMUser.objects.count() == 1
    user_db = ORMUser.objects.first()
    assert user_db.email == "integration@test.com"
    assert user_db.password != "secure123" # Debe estar hasheada


@pytest.mark.django_db
def test_api_register_duplicate_email():
    client = Client()
    # Crear usuario previo directamente en ORM
    ORMUser.objects.create(email="dup@test.com", password="hash")

    data = {"email": "dup@test.com", "password": "newpass"}
    response = client.post(
        "/api/register/", 
        data=json.dumps(data), 
        content_type="application/json"
    )

    assert response.status_code == 400
    assert "already exists" in response.json()["error"]
