import pytest
import uuid
from unittest.mock import Mock
from core.domain.entities import User
from core.use_cases.register import RegisterUserUseCase
from core.use_cases.exceptions import UserAlreadyExistsError, UnauthorizedRoleError
from core.domain.value_objects import UserRole
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher, EmailService, TokenGenerator


# Fixtures para no repetir código en cada test
@pytest.fixture
def mock_repo():
    return Mock(spec=UserRepository)


@pytest.fixture
def mock_hasher():
    hasher = Mock(spec=PasswordHasher)
    hasher.hash_password.return_value = (
        "hashed_secret"  # Comportamiento simulado por defecto
    )
    return hasher


@pytest.fixture
def mock_email_service():
    return Mock(spec=EmailService)


@pytest.fixture
def mock_token_generator():
    return Mock(spec=TokenGenerator)


@pytest.fixture
def use_case(mock_repo, mock_hasher, mock_email_service, mock_token_generator):
    return RegisterUserUseCase(
        mock_repo, mock_hasher, mock_email_service, mock_token_generator
    )


# Tests


def test_register_user_success(use_case, mock_repo, mock_hasher):
    """Prueba el flujo feliz: registro exitoso"""
    # Arrange (Preparación)
    email = "new@example.com"
    password = "secretPassword"
    mock_repo.get_by_email.return_value = None  # Simulamos que el usuario NO existe

    # Simulamos que al guardar, el repo devuelve el usuario con un ID real
    expected_uuid = uuid.uuid4()

    def save_side_effect(user):
        user.id = expected_uuid
        return user

    mock_repo.save.side_effect = save_side_effect

    # Act (Ejecución)
    result = use_case.execute(email, password)

    # Assert (Verificación)
    # 1. Verificamos que se llamó al repo para buscar el email
    mock_repo.get_by_email.assert_called_with(email)

    # 2. Verificamos que se hasheó la contraseña
    mock_hasher.hash_password.assert_called_with(password)

    # 3. Verificamos que se guardó el usuario con la contraseña HASHEADA
    mock_repo.save.assert_called()
    saved_user = mock_repo.save.call_args[0][0]
    assert saved_user.email == email
    assert saved_user.password == "hashed_secret"  # NO la contraseña plana

    # 4. Verificamos el retorno
    assert result.id == expected_uuid


def test_register_user_already_exists(use_case, mock_repo):
    """Prueba que falla si el email ya está registrado"""
    # Arrange
    email = "existing@example.com"
    from core.domain.value_objects import UserProfile

    mock_repo.get_by_email.return_value = User(
        id=uuid.uuid4(),
        email=email,
        password="hashedpassword123",
        role=UserRole.CUSTOMER,
        profile=UserProfile(),
    )

    # Act & Assert
    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(email, "password")

    # Verificamos que NUNCA intentó guardar
    mock_repo.save.assert_not_called()


def test_register_user_staff_role_without_permission(use_case, mock_repo):
    """Prueba que falla si se intenta registrar un rol de staff sin permiso"""
    # Arrange
    email = "staff@example.com"
    password = "secretPassword"
    mock_repo.get_by_email.return_value = None

    # Act & Assert - Intentar registrar como EMPLOYEE sin allow_staff_roles
    with pytest.raises(UnauthorizedRoleError):
        use_case.execute(
            email, password, role=UserRole.EMPLOYEE, allow_staff_roles=False
        )

    # Verificamos que NUNCA intentó guardar
    mock_repo.save.assert_not_called()


def test_register_user_staff_role_with_permission(use_case, mock_repo, mock_hasher):
    """Prueba que permite registrar un rol de staff con permiso"""
    # Arrange
    email = "admin@example.com"
    password = "secretPassword"
    mock_repo.get_by_email.return_value = None

    expected_uuid = uuid.uuid4()

    def save_side_effect(user):
        user.id = expected_uuid
        return user

    mock_repo.save.side_effect = save_side_effect

    # Act - Registrar como ADMIN con allow_staff_roles=True
    result = use_case.execute(
        email, password, role=UserRole.ADMIN, allow_staff_roles=True
    )

    # Assert
    mock_repo.save.assert_called()
    saved_user = mock_repo.save.call_args[0][0]
    assert saved_user.email == email
    assert saved_user.role == UserRole.ADMIN
    assert result.id == expected_uuid


def test_register_customer_role_always_allowed(use_case, mock_repo, mock_hasher):
    """Prueba que el rol CUSTOMER siempre está permitido"""
    # Arrange
    email = "customer@example.com"
    password = "secretPassword"
    mock_repo.get_by_email.return_value = None

    expected_uuid = uuid.uuid4()

    def save_side_effect(user):
        user.id = expected_uuid
        return user

    mock_repo.save.side_effect = save_side_effect

    # Act - Registrar como CUSTOMER sin allow_staff_roles
    result = use_case.execute(
        email, password, role=UserRole.CUSTOMER, allow_staff_roles=False
    )

    # Assert
    mock_repo.save.assert_called()
    saved_user = mock_repo.save.call_args[0][0]
    assert saved_user.email == email
    assert saved_user.role == UserRole.CUSTOMER
    assert result.id == expected_uuid
