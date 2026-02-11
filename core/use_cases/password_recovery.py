from core.interfaces.repositories import UserRepository
from core.interfaces.services import EmailService, TokenGenerator
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from uuid import UUID

ORMUser = get_user_model()


class RequestPasswordResetUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        email_service: EmailService,
        token_generator: TokenGenerator,
    ):
        self.user_repo = user_repo
        self.email_service = email_service
        self.token_generator = token_generator

    def execute(self, email: str):
        user = self.user_repo.get_by_email(email)
        if user:
            token = self.token_generator.generate_token(user)
            self.email_service.send_reset_password_email(user.email, token)
        # Si no existe, retornamos silenciosamente por seguridad


class ResetPasswordConfirmUseCase:
    def __init__(self, user_repo: UserRepository, token_generator: TokenGenerator):
        self.user_repo = user_repo
        self.token_generator = token_generator

    def execute(self, uidb64: str, token: str, new_password: str):
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            # SECURITY FIX: Support both UUID and integer primary keys
            try:
                # Try UUID first (current model uses UUID)
                user_pk = UUID(uid)
            except ValueError:
                # Fallback to integer for backward compatibility
                user_pk = int(uid)

            orm_user = ORMUser.objects.get(pk=user_pk)
            user = self.user_repo.get_by_id(user_pk)
            if user and self.token_generator.check_token(user, token):
                orm_user.set_password(new_password)
                orm_user.save()
                return True
        except (ValueError, ORMUser.DoesNotExist):
            pass
        return False


class ActivateUserUseCase:
    def __init__(self, user_repo: UserRepository, token_generator: TokenGenerator):
        self.user_repo = user_repo
        self.token_generator = token_generator

    def execute(self, uidb64: str, token: str):
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            # SECURITY FIX: Support both UUID and integer primary keys
            try:
                # Try UUID first (current model uses UUID)
                user_pk = UUID(uid)
            except ValueError:
                # Fallback to integer for backward compatibility
                user_pk = int(uid)

            orm_user = ORMUser.objects.get(pk=user_pk)
            user = self.user_repo.get_by_id(user_pk)
            if (
                user
                and self.token_generator.check_token(user, token)
                and not user.is_active
            ):
                orm_user.is_active = True
                orm_user.save()
                return True
        except (ValueError, ORMUser.DoesNotExist):
            pass
        return False
