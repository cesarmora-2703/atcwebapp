import pytest
import uuid
from unittest.mock import Mock
from core.domain.entities import User
from core.use_cases.register import RegisterUserUseCase
from core.use_cases.exceptions import UserAlreadyExistsError
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher

# Fixtures para no repetir código en cada test
@pytest.fixture
def mock_repo():
    return Mock(spec=UserRepository)

@pytest.fixture
def mock_hasher():
    hasher = Mock(spec=PasswordHasher)
    hasher.hash_password.return_value = "hashed_secret" # Comportamiento simulado por defecto
    return hasher

@pytest.fixture
def use_case(mock_repo, mock_hasher):
    return RegisterUserUseCase(mock_repo, mock_hasher)

# Tests

def test_register_user_success(use_case, mock_repo, mock_hasher):
    """Prueba el flujo feliz: registro exitoso"""
    # Arrange (Preparación)
    email = "new@example.com"
    password = "secretPassword"
    mock_repo.get_by_email.return_value = None # Simulamos que el usuario NO existe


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
    assert saved_user.password == "hashed_secret" # NO la contraseña plana
    
    # 4. Verificamos el retorno
    assert result.id == expected_uuid

def test_register_user_already_exists(use_case, mock_repo):
    """Prueba que falla si el email ya está registrado"""
    # Arrange
    email = "existing@example.com"
    mock_repo.get_by_email.return_value = User(uuid.uuid4(), email, "hash")

    # Act & Assert
    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(email, "password")
    
    # Verificamos que NUNCA intentó guardar
    mock_repo.save.assert_not_called()
