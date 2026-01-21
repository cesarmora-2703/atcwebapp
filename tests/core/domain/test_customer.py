import pytest
import uuid
from core.domain.entities import Customer
from core.domain.value_objects import IdType, LocationInfo


def test_create_customer_success():
    loc = LocationInfo(address="Calle 123", city="Bogota", department="Cundinamarca")
    customer = Customer(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        id_type=IdType.CC,
        id_number="123456789",
        first_name="Juan",
        last_name="Perez",
        customer_email="juan@empresa.com",
        billing_email="juan@empresa.com",
        location=loc,
        phone_1="+573001234567",
    )

    assert customer.full_name == "Juan Perez"
    assert customer.location.country == "Colombia"


def test_customer_validation_error():
    """Ejemplo: Regla de negocio, NIT requiere nombre de empresa"""
    # Esta lógica la implementaremos en la entidad
    with pytest.raises(ValueError):
        Customer(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            id_type=IdType.NIT,
            id_number="900123456",
            first_name="",  # NIT no tiene nombre persona obligatoriamente
            company_name="",  # Pero SI requiere nombre empresa (Debe fallar)
            customer_email="juan@empresa.com",
            billing_email="juan@empresa.com",
            location=LocationInfo("Cra 1", "Med", "Ant"),
            phone_1="123",
        )
