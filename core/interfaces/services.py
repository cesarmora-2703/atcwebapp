from abc import ABC, abstractmethod
from core.domain.entities import User


class PasswordHasher(ABC):
    @abstractmethod
    def hash_password(self, password: str) -> str:
        """Hashes a plain text password."""
        pass

    @abstractmethod
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verifies a plain text password against a hashed password."""
        pass


# --- Nuevas Interfaces ---
class EmailService(ABC):
    @abstractmethod
    def send_reset_password_email(self, user_email: str, token: str):
        pass

    @abstractmethod
    def send_activation_email(self, user_email: str, token: str):
        pass


class TokenGenerator(ABC):
    @abstractmethod
    def generate_token(self, user: User) -> str:
        """Genera un token seguro para recuperación de contraseña"""
        pass

    @abstractmethod
    def check_token(self, user: User, token: str) -> bool:
        """Verifica si un token es válido para un usuario"""
        pass


class TokenService(ABC):
    @abstractmethod
    def generate_tokens(self, user: User) -> dict:
        """Genera access y refresh token para una entidad de dominio User"""
        pass
