import pytest
from unittest.mock import Mock
from core.domain.entities import User
from core.use_cases.password_recovery import RequestPasswordResetUseCase

def test_reset_password_sends_email_if_user_exists():
    # Arrange
    mock_repo = Mock()
    mock_email = Mock()
    mock_token = Mock()
    
    user = User(id="123", email="exists@test.com", password="hash")
    mock_repo.get_by_email.return_value = user
    mock_token.generate_token.return_value = "secure-token-123"
    
    use_case = RequestPasswordResetUseCase(mock_repo, mock_email, mock_token)

    # Act
    use_case.execute("exists@test.com")

    # Assert
    mock_token.generate_token.assert_called_with(user)
    mock_email.send_reset_password_email.assert_called_with("exists@test.com", "secure-token-123")

def test_reset_password_does_nothing_if_user_not_found():
    mock_repo = Mock()
    mock_email = Mock()
    mock_token = Mock()
    
    mock_repo.get_by_email.return_value = None # Usuario no existe
    
    use_case = RequestPasswordResetUseCase(mock_repo, mock_email, mock_token)
    
    use_case.execute("ghost@test.com")
    
    # Assert: No se debe enviar email ni generar token
    mock_email.send_reset_password_email.assert_not_called()
