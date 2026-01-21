# tests/core/domain/test_user.py
import pytest
import uuid
from core.domain.entities import User
from core.domain.value_objects import UserRole, UserProfile


def test_create_user_success():
    """
    Prueba de que se puede crear un usuario válido.
    """
    user_id = uuid.uuid4()
    email = "test@example.com"
    password = "securePassword123"
    role = UserRole.CUSTOMER
    profile = UserProfile()

    user = User(id=user_id, email=email, password=password, role=role, profile=profile)

    assert user.id == user_id
    assert user.email == email
    assert user.password == password
    assert user.role == role


def test_user_email_validation():
    """
    Prueba de validación de dirección de correo electrónico.
    Validar reglas de negocio (formato email)
    """
    with pytest.raises(ValueError, match="Invalid email format"):
        User(
            id=uuid.uuid4(),
            email="invalid-email",
            password="securePassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )


def test_user_password_validation():
    """
    test_user_password_validation: la contraseña no puede estar vacia
    """
    with pytest.raises(ValueError, match="Password cannot be empty"):
        User(
            id=uuid.uuid4(),
            email="test@example.com",
            password="",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
