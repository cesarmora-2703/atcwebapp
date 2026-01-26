import pytest
from infrastructure.config.container import Container
from core.domain.entities import User
from core.domain.value_objects import UserRole, UserProfile
import uuid
from infrastructure.apps.accounts.models import ORMUser


@pytest.mark.django_db
class TestAuthFlow:
    def test_login_use_case_returns_tokens(self):
        # 1. Setup: Create user using RegisterUseCase (or Container repo to stay consistent)
        register_uc = Container.register_user_use_case()
        user_email = "testauth@example.com"
        user_pass = "SecurePass123!"

        # Ensure user doesn't exist
        if ORMUser.objects.filter(email=user_email).exists():
            ORMUser.objects.get(email=user_email).delete()

        user = register_uc.execute(
            email=user_email, password=user_pass, role=UserRole.CUSTOMER
        )

        # Ensure user is active (RegisterUseCase might set it to True or False depending on previous edits)
        # We need it active for login
        if not user.is_active:
            # Manually activate for this test if needed
            orm_user = ORMUser.objects.get(id=user.id)
            orm_user.is_active = True
            orm_user.save()

        # 2. Execute Login Use Case
        login_uc = Container.login_user_use_case()
        result = login_uc.execute(user_email, user_pass)

        # 3. Verify
        assert "user" in result
        assert "tokens" in result
        assert isinstance(result["user"], User)
        assert "access" in result["tokens"]
        assert "refresh" in result["tokens"]
        assert len(result["tokens"]["access"]) > 0
