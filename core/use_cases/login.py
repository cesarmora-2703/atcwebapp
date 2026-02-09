from core.domain.entities import User
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher, TokenService
from core.use_cases.exceptions import InvalidCredentialsError
from datetime import datetime, timedelta, timezone


class LoginUserUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        hasher: PasswordHasher,
        token_service: TokenService,
    ):
        self.user_repo = user_repo
        self.hasher = hasher
        self.token_service = token_service

    def execute(self, email: str, password: str) -> dict:
        user = self.user_repo.get_by_email(email)

        if not user:
            raise InvalidCredentialsError("Invalid credentials")

        # Check if account is locked
        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise InvalidCredentialsError(
                "Account locked due to too many failed attempts"
            )

        if not self.hasher.verify_password(password, user.password):
            # Increment failed attempts
            user.failed_login_attempts += 1
            user.last_failed_login = datetime.now(timezone.utc)
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.now(timezone.utc) + timedelta(
                    minutes=15
                )  # Lock for 15 min
            self.user_repo.save(user)
            raise InvalidCredentialsError("Invalid credentials")

        if not user.is_active:
            raise InvalidCredentialsError("Account not activated")

        # Successful login, reset attempts
        if user.failed_login_attempts > 0:
            user.failed_login_attempts = 0
            user.last_failed_login = None
            user.locked_until = None
            self.user_repo.save(user)

        # Generate tokens
        tokens = self.token_service.generate_tokens(user)

        return {"user": user, "tokens": tokens}
