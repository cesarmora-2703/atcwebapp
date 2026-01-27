import pytest
from infrastructure.config.container import Container
from core.domain.entities import User
from core.domain.value_objects import UserRole
import uuid
from infrastructure.apps.accounts.models import ORMUser


@pytest.mark.django_db
class TestProfileUpdate:
    def test_user_can_update_own_profile(self):
        # 1. Setup User
        repo = Container.user_repository()
        # Create a user manually via RegisterUseCase or Repo
        register_uc = Container.register_user_use_case()
        user = register_uc.execute(
            email="profile_tester@example.com",
            password="StrongPass123!",
            role=UserRole.CUSTOMER,
        )

        # 2. Update Data
        new_data = {"profile": {"phone": "555-1234", "position": "Developer"}}

        # 3. Execute Update Use Case
        update_uc = Container.update_user_use_case()
        updated_user = update_uc.execute(user, user.id, new_data)

        # 4. Verify
        assert updated_user.profile.phone == "555-1234"
        assert updated_user.profile.position == "Developer"

        # 5. Verify Persistence
        fetched_user = repo.get_by_id(user.id)
        assert fetched_user.profile.phone == "555-1234"

    def test_user_cannot_update_role_if_not_staff(self):
        # 1. Setup User
        register_uc = Container.register_user_use_case()
        user = register_uc.execute(
            email="hacker@example.com",
            password="StrongPass123!",
            role=UserRole.CUSTOMER,
        )

        # 2. Try to update role via Use Case (simulating what View would pass)
        # However, our Use Case logic mostly restricts via permission check if it was checking target!=actor
        # But for self-update, let's see logic:
        # if can_manage_users: allow sensitive.
        # Customer cannot manage users. So sensitive fields should be ignored or fail?
        # My implementation:
        #   if can_manage_users: check "is_active", "role".
        #   else: those blocks are skipped.
        # So it should silently ignore role change request from customer.

        new_data = {"role": "ADMIN", "profile": {"position": "Hacker"}}

        update_uc = Container.update_user_use_case()
        updated_user = update_uc.execute(user, user.id, new_data)

        # 3. Verify Role did NOT change
        assert updated_user.role == UserRole.CUSTOMER
        # But profile DID change
        assert updated_user.profile.position == "Hacker"
