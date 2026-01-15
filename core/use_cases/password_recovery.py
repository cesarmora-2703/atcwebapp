from core.interfaces.repositories import UserRepository
from core.interfaces.services import EmailService, TokenGenerator

class RequestPasswordResetUseCase:
    def __init__(self, user_repo: UserRepository, email_service: EmailService, token_generator: TokenGenerator):
        self.user_repo = user_repo
        self.email_service = email_service
        self.token_generator = token_generator

    def execute(self, email: str):
        user = self.user_repo.get_by_email(email)
        if user:
            token = self.token_generator.generate_token(user)
            self.email_service.send_reset_password_email(user.email, token)
        # Si no existe, retornamos silenciosamente por seguridad
