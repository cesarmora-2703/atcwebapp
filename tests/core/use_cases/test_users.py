import pytest
from unittest.mock import Mock
from core.domain.entities import User
from core.domain.value_objects import UserRole, UserProfile
from core.use_cases.users import UpdateUserUseCase
from core.interfaces.repositories import UserRepository
from core.interfaces.permissions import PermissionService
import uuid


@pytest.fixture
def mock_user_repo():
    return Mock(spec=UserRepository)


@pytest.fixture
def mock_permission_service():
    service = Mock(spec=PermissionService)
    service.can_manage_customers.return_value = False
    return service


@pytest.fixture
def use_case(mock_user_repo, mock_permission_service):
    return UpdateUserUseCase(mock_user_repo, mock_permission_service)


class TestUpdateUserProfile:
    def test_update_own_profile_success(self, use_case, mock_user_repo):
        user_id = uuid.uuid4()
        actor = User(
            id=user_id,
            email="user@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        target_user = User(
            id=user_id,
            email="user@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        target_user = User(
            id=user_id,
            email="user@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        mock_user_repo.get_by_id.return_value = target_user
        mock_user_repo.save.return_value = target_user

        data = {"profile": {"phone": "555-1234", "position": "Developer"}}
        result = use_case.execute(actor, user_id, data)

        assert result.profile.phone == "555-1234"
        assert result.profile.position == "Developer"
        mock_user_repo.save.assert_called_once()

    def test_update_other_user_unauthorized(
        self, use_case, mock_user_repo, mock_permission_service
    ):
        actor_id = uuid.uuid4()
        target_id = uuid.uuid4()

        actor = User(
            id=actor_id,
            email="actor@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        target_user = User(
            id=target_id,
            email="target@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        mock_user_repo.get_by_id.return_value = target_user
        mock_permission_service.can_manage_customers.return_value = False

        with pytest.raises(ValueError, match="Unauthorized"):
            use_case.execute(actor, target_id, {"profile": {}})

    def test_staff_can_update_any_profile(
        self, use_case, mock_user_repo, mock_permission_service
    ):
        actor_id = uuid.uuid4()
        target_id = uuid.uuid4()

        actor = User(
            id=actor_id,
            email="admin@test.com",
            password="hashedpassword123",
            role=UserRole.ADMIN,
            profile=UserProfile(),
        )
        target_user = User(
            id=target_id,
            email="target@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        mock_user_repo.get_by_id.return_value = target_user
        mock_user_repo.save.return_value = target_user
        mock_permission_service.can_manage_customers.return_value = True

        data = {"profile": {"position": "Updated"}, "is_active": False}
        result = use_case.execute(actor, target_id, data)

        assert result.profile.position == "Updated"
        assert result.is_active is False

    def test_customer_cannot_change_role(self, use_case, mock_user_repo):
        user_id = uuid.uuid4()
        user = User(
            id=user_id,
            email="user@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        mock_user_repo.get_by_id.return_value = user
        mock_user_repo.save.return_value = user

        data = {"role": "ADMIN", "profile": {"position": "Hacker"}}
        result = use_case.execute(user, user_id, data)

        assert result.role == UserRole.CUSTOMER
        assert result.profile.position == "Hacker"

    def test_update_user_not_found(self, use_case, mock_user_repo):
        actor = User(
            id=uuid.uuid4(),
            email="actor@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        target_id = uuid.uuid4()
        mock_user_repo.get_by_id.return_value = None

        with pytest.raises(ValueError, match="not found"):
            use_case.execute(actor, target_id, {"profile": {}})

    def test_update_email_unique_validation(self, use_case, mock_user_repo):
        user_id = uuid.uuid4()
        user = User(
            id=user_id,
            email="old@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        existing_user = User(
            id=uuid.uuid4(),
            email="new@test.com",
            password="hashedpassword123",
            role=UserRole.CUSTOMER,
            profile=UserProfile(),
        )
        mock_user_repo.get_by_id.return_value = user
        mock_user_repo.get_by_email.return_value = existing_user

        with pytest.raises(ValueError, match="already in use"):
            use_case.execute(user, user_id, {"email": "new@test.com"})
