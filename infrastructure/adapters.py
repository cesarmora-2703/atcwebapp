from django.core.mail import send_mail
import os
from uuid import UUID
from django.contrib.auth.tokens import default_token_generator
from infrastructure.apps.accounts.models import ORMUser
from django.contrib.auth.hashers import make_password, check_password
from core.domain.entities import User
from core.domain.value_objects import UserRole, UserProfile
from core.interfaces.repositories import UserRepository
from core.interfaces.services import (
    PasswordHasher,
    EmailService,
    TokenGenerator,
    TokenService,
)
from core.interfaces.permissions import PermissionService
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes


class DjangoUserRepository(UserRepository):
    def get_by_email(self, email: str) -> User | None:
        try:
            user_orm = ORMUser.objects.get(email=email)
            return self._to_entity(user_orm)
        except ORMUser.DoesNotExist:
            return None

    def get_by_id(self, user_id: UUID) -> User | None:
        try:
            user_orm = ORMUser.objects.get(id=user_id)
            return self._to_entity(user_orm)
        except ORMUser.DoesNotExist:
            return None

    def save(self, user: User) -> User:
        # Serialize UserProfile to dict for JSONField
        profile_dict = {
            "position": user.profile.position,
            "language": user.profile.language,
            "timezone": user.profile.timezone,
            "notifications_enabled": user.profile.notifications_enabled,
            "rh_grupo": user.profile.rh_grupo,
            "rh_tipo": user.profile.rh_tipo,
            "phone": user.profile.phone,
            "contact_person": user.profile.contact_person,
            "phone_contact": user.profile.phone_contact,
            "email_contact": user.profile.email_contact,
        }

        user_orm, created = ORMUser.objects.update_or_create(
            id=user.id,
            defaults={
                "email": user.email,
                "password": user.password,
                "role": user.role.value,
                "profile_data": profile_dict,
                "is_active": user.is_active,
                "created_at": user.created_at,
                "modified_at": user.modified_at,
                "deleted_at": user.deleted_at,
                "failed_login_attempts": user.failed_login_attempts,
                "last_failed_login": user.last_failed_login,
                "locked_until": user.locked_until,
            },
        )
        return self._to_entity(user_orm)

    def _to_entity(self, user_orm: ORMUser) -> User:
        """Helper to map ORM -> Entity"""
        # Deserialize profile from JSONField
        profile_data = user_orm.profile_data or {}
        profile = UserProfile(
            position=profile_data.get("position", ""),
            language=profile_data.get("language", "es-CO"),
            timezone=profile_data.get("timezone", "America/Bogota"),
            notifications_enabled=profile_data.get("notifications_enabled", True),
            rh_grupo=profile_data.get("rh_grupo", "A+"),
            rh_tipo=profile_data.get("rh_tipo", "positivo"),
            phone=profile_data.get("phone", ""),
            contact_person=profile_data.get("contact_person", ""),
            phone_contact=profile_data.get("phone_contact", ""),
            email_contact=profile_data.get("email_contact"),
        )

        return User(
            id=user_orm.id,
            email=user_orm.email,
            password=user_orm.password,
            role=UserRole(user_orm.role),
            profile=profile,
            is_active=user_orm.is_active,
            failed_login_attempts=user_orm.failed_login_attempts,
            last_failed_login=user_orm.last_failed_login,
            locked_until=user_orm.locked_until,
            created_at=user_orm.created_at,
            modified_at=user_orm.modified_at,
            deleted_at=user_orm.deleted_at,
        )


class DjangoPasswordHasher(PasswordHasher):
    def hash_password(self, password: str) -> str:
        return make_password(password)

    def verify_password(self, password: str, hashed_password: str) -> bool:
        return check_password(password, hashed_password)


class DjangoEmailService(EmailService):
    def send_reset_password_email(self, user_email: str, token: str):
        from django.contrib.auth import get_user_model

        ORMUser = get_user_model()
        try:
            orm_user = ORMUser.objects.get(email=user_email)
            uid = urlsafe_base64_encode(force_bytes(orm_user.pk))
            frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
            reset_link = f"{frontend_url}/reset-password?uid={uid}&token={token}"
            from_email = os.getenv("FROM_EMAIL", "noreply@miapp.com")
            send_mail(
                subject="Password Reset Request",
                message=f"Click here to reset: {reset_link}",
                from_email=from_email,
                recipient_list=[user_email],
                fail_silently=False,
            )
        except ORMUser.DoesNotExist:
            pass  # Silently ignore

    def send_activation_email(self, user_email: str, token: str):
        from django.contrib.auth import get_user_model

        ORMUser = get_user_model()
        try:
            orm_user = ORMUser.objects.get(email=user_email)
            uid = urlsafe_base64_encode(force_bytes(orm_user.pk))
            frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
            activation_link = f"{frontend_url}/activate?uid={uid}&token={token}"
            from_email = os.getenv("FROM_EMAIL", "noreply@miapp.com")
            send_mail(
                subject="Account Activation",
                message=f"Click here to activate your account: {activation_link}",
                from_email=from_email,
                recipient_list=[user_email],
                fail_silently=False,
            )
        except ORMUser.DoesNotExist:
            pass  # Silently ignore


class DjangoTokenGenerator(TokenGenerator):
    def generate_token(self, user: User) -> str:
        # Django necesita el modelo ORM para generar el token correctamente
        # ya que usa el timestamp de last_login y password hash
        try:
            orm_user = ORMUser.objects.get(id=user.id)
            return default_token_generator.make_token(orm_user)
        except ORMUser.DoesNotExist:
            return ""  # Fallback seguro

    def check_token(self, user: User, token: str) -> bool:
        try:
            orm_user = ORMUser.objects.get(id=user.id)
            return default_token_generator.check_token(orm_user, token)
        except ORMUser.DoesNotExist:
            return False


class SimpleJWTTokenService(TokenService):
    def generate_tokens(self, user: User) -> dict:
        """Genera tokens usando SimpleJWT"""
        from rest_framework_simplejwt.tokens import RefreshToken

        # SimpleJWT espera un objeto simular a Django Model, o al menos con id/pk
        # Sin embargo, si pasamos la entidad User, RefreshToken.for_user(user) podría fallar
        # si espera atributos específicos de Django user.
        # Lo más seguro es obtener el ORMUser o crear un wrapper.
        # Aquí, por simplicidad y dado que estamos en capa de infraestructura (adapters),
        # podemos acoplarnos un poco al ORM para satisfacer a la librería externa.

        try:
            # Opción A: Obtener el ORMUser real
            orm_user = ORMUser.objects.get(id=user.id)
            refresh = RefreshToken.for_user(orm_user)
        except ORMUser.DoesNotExist:
            # Fallback (no debería ocurrir si el usuario viene de un caso de uso válido)
            raise ValueError(
                f"User with id {user.id} not found in DB for token generation"
            )

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }


class DjangoPermissionService(PermissionService):
    def can_manage_customers(self, user: User) -> bool:
        # Staff roles check
        allowed_roles = [
            UserRole.ADMIN,
            UserRole.MANAGER,
            UserRole.EMPLOYEE,
            UserRole.TECHNICIAN,
        ]
        return user.role in allowed_roles
