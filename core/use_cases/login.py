from core.domain.entities import User
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher
from core.use_cases.exceptions import InvalidCredentialsError

class LoginUserUseCase:
    def __init__(self, user_repo: UserRepository, hasher: PasswordHasher):
        self.user_repo = user_repo
        self.hasher = hasher

    def execute(self, email: str, password: str) -> User:
        user = self.user_repo.get_by_email(email)
        
        if not user:
            raise InvalidCredentialsError("Invalid credentials")
            
        if not self.hasher.verify_password(password, user.password):
            raise InvalidCredentialsError("Invalid credentials")
            
        return user