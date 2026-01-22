import pytest
from unittest.mock import Mock
from core.domain.entities import User
from core.use_cases.password_recovery import RequestPasswordResetUseCase

from core.domain.value_objects import UserRole, UserProfile
import uuid


def test_reset_password_sends_email_if_user_exists():
    # Arrange
    mock_repo = Mock()
    mock_email = Mock()
    mock_tokens = Mock()  # Renamed from mock_token

    user = User(
        id=uuid.uuid4(),
        email="reset@test.com",
        password="hashedpassword123",
        role=UserRole.CUSTOMER,
        profile=UserProfile(),
    )
    mock_repo.get_by_email.return_value = user
    mock_tokens.generate_token.return_value = "token-123"  # Renamed and value changed

    use_case = RequestPasswordResetUseCase(
        mock_repo, mock_email, mock_tokens
    )  # Renamed

    # Act
    use_case.execute("reset@test.com")  # Email changed

    # Assert
    mock_tokens.generate_token.assert_called_with(user)  # Renamed
    mock_email.send_reset_password_email.assert_called_once_with(  # Changed to assert_called_once_with and arguments updated
        "reset@test.com", "token-123"
    )


def test_reset_password_does_nothing_if_user_not_found():
    mock_repo = Mock()
    mock_email = Mock()
    mock_token = Mock()

    mock_repo.get_by_email.return_value = None  # Usuario no existe

    use_case = RequestPasswordResetUseCase(mock_repo, mock_email, mock_token)

    use_case.execute("ghost@test.com")

    # Assert: No se debe enviar email ni generar token
    mock_email.send_reset_password_email.assert_not_called()
