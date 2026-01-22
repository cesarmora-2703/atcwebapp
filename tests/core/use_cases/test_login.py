import pytest
from unittest.mock import Mock
from core.domain.entities import User
from core.use_cases.login import LoginUserUseCase
from core.use_cases.exceptions import InvalidCredentialsError


from core.domain.value_objects import UserRole, UserProfile
import uuid


@pytest.fixture
def mock_repo():
    return Mock()


@pytest.fixture
def mock_hasher():
    return Mock()


def test_login_success(mock_repo, mock_hasher):
    # Arrange
    user = User(
        id=uuid.uuid4(),
        email="test@test.com",
        password="hashedpassword123",
        role=UserRole.CUSTOMER,
        profile=UserProfile(),
    )
    mock_repo.get_by_email.return_value = user
    mock_hasher.verify_password.return_value = True

    use_case = LoginUserUseCase(mock_repo, mock_hasher)

    # Act
    result = use_case.execute("test@test.com", "password123")

    # Assert
    assert result == user
    mock_hasher.verify_password.assert_called_with("password123", "hashedpassword123")


def test_login_wrong_password(mock_repo, mock_hasher):
    user = User(
        id=uuid.uuid4(),
        email="test@test.com",
        password="hashedpassword123",
        role=UserRole.CUSTOMER,
        profile=UserProfile(),
    )
    mock_repo.get_by_email.return_value = user
    mock_hasher.verify_password.return_value = False  # Password incorrecto

    use_case = LoginUserUseCase(mock_repo, mock_hasher)

    with pytest.raises(InvalidCredentialsError):
        use_case.execute("test@test.com", "wrong_pass")


def test_login_user_not_found(mock_repo, mock_hasher):
    mock_repo.get_by_email.return_value = None
    use_case = LoginUserUseCase(mock_repo, mock_hasher)

    with pytest.raises(InvalidCredentialsError):
        use_case.execute("ghost@test.com", "123")
