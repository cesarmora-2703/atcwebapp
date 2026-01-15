from django.contrib.auth.hashers import make_password, check_password
from core.domain.entities import User
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher
from infrastructure.apps.accounts.models import ORMUser

class DjangoUserRepository(UserRepository):
    def get_by_email(self, email: str) -> User | None:
        try:
            user_orm = ORMUser.objects.get(email=email)
            return User(id=user_orm.id, email=user_orm.email, password=user_orm.password)
        except ORMUser.DoesNotExist:
            return None

    def save(self, user: User) -> User:
        user_orm, created = ORMUser.objects.update_or_create(
            id=user.id,
            defaults={
                'email': user.email,
                'password': user.password
            }
        )
        return User(id=user_orm.id, email=user_orm.email, password=user_orm.password)

class DjangoPasswordHasher(PasswordHasher):
    def hash_password(self, password: str) -> str:
        return make_password(password)

    def verify_password(self, password: str, hashed_password: str) -> bool:
        return check_password(password, hashed_password)