import pytest
from unittest.mock import Mock
from datetime import datetime, timedelta, timezone
from core.domain.entities import User
from core.use_cases.login import LoginUserUseCase
from core.use_cases.exceptions import InvalidCredentialsError
from core.domain.value_objects import UserRole, UserProfile
import uuid


@pytest.fixture
def mock_repo():
    repo = Mock()
    repo.list_all = Mock(return_value=[])
    return repo


@pytest.fixture
def mock_hasher():
    return Mock()


@pytest.fixture
def mock_token_service():
    service = Mock()
    service.generate_tokens.return_value = {
        "access": "mock_access_token",
        "refresh": "mock_refresh_token",
    }
    return service


@pytest.fixture
def use_case(mock_repo, mock_hasher, mock_token_service):
    return LoginUserUseCase(mock_repo, mock_hasher, mock_token_service)


class TestLoginSuccess:
    def test_login_success(self, use_case, mock_repo, mock_hasher, mock_token_service):
        user = User(
            id=uuid.uuid4(),
            email="test@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = True

        result = use_case.execute("test@test.com", "password123")

        assert "user" in result
        assert "tokens" in result
        assert result["user"] == user
        mock_hasher.verify_password.assert_called_with(
            "password123", "hashedpassword123"
        )
        mock_token_service.generate_tokens.assert_called_once_with(user)

    def test_login_success_resets_failed_attempts(
        self, use_case, mock_repo, mock_hasher
    ):
        user = User(
            id=uuid.uuid4(),
            email="test@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
            failed_login_attempts=3,
            last_failed_login=datetime.now(timezone.utc),
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = True

        use_case.execute("test@test.com", "password123")

        assert user.failed_login_attempts == 0
        assert user.last_failed_login is None
        assert user.locked_until is None
        mock_repo.save.assert_called_once_with(user)


class TestLoginFailure:
    def test_login_wrong_password(self, use_case, mock_repo, mock_hasher):
        user = User(
            id=uuid.uuid4(),
            email="test@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = False

        with pytest.raises(InvalidCredentialsError):
            use_case.execute("test@test.com", "wrong_pass")

        assert user.failed_login_attempts == 1
        mock_repo.save.assert_called_once_with(user)

    def test_login_user_not_found(self, use_case, mock_repo, mock_hasher):
        mock_repo.get_by_email.return_value = None

        with pytest.raises(InvalidCredentialsError):
            use_case.execute("ghost@test.com", "123")

        mock_hasher.verify_password.assert_not_called()
        mock_repo.save.assert_not_called()

    def test_login_inactive_account(self, use_case, mock_repo, mock_hasher):
        user = User(
            id=uuid.uuid4(),
            email="inactive@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=False,
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = True

        with pytest.raises(InvalidCredentialsError, match="not activated"):
            use_case.execute("inactive@test.com", "password123")


class TestAccountLockout:
    def test_login_fails_when_account_locked(self, use_case, mock_repo):
        locked_until = datetime.now(timezone.utc) + timedelta(minutes=10)
        user = User(
            id=uuid.uuid4(),
            email="locked@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
            locked_until=locked_until,
            failed_login_attempts=5,
        )
        mock_repo.get_by_email.return_value = user

        with pytest.raises(InvalidCredentialsError, match="locked"):
            use_case.execute("locked@test.com", "password123")

    def test_account_locks_after_five_failed_attempts(
        self, use_case, mock_repo, mock_hasher
    ):
        user = User(
            id=uuid.uuid4(),
            email="test@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
            failed_login_attempts=4,
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = False

        with pytest.raises(InvalidCredentialsError):
            use_case.execute("test@test.com", "wrong_pass")

        assert user.failed_login_attempts == 5
        assert user.locked_until is not None
        assert user.locked_until > datetime.now(timezone.utc)

    def test_successful_login_after_lock_expires(
        self, use_case, mock_repo, mock_hasher, mock_token_service
    ):
        expired_lock = datetime.now(timezone.utc) - timedelta(minutes=1)
        user = User(
            id=uuid.uuid4(),
            email="test@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
            is_active=True,
            locked_until=expired_lock,
            failed_login_attempts=5,
        )
        mock_repo.get_by_email.return_value = user
        mock_hasher.verify_password.return_value = True

        result = use_case.execute("test@test.com", "password123")

        assert result["user"] == user
        assert user.failed_login_attempts == 0
