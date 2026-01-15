from abc import ABC, abstractmethod

class PasswordHasher(ABC):
    @abstractmethod
    def hash_password(self, password: str) -> str:
        """Hashes a plain text password."""
        pass

    @abstractmethod
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verifies a plain text password against a hashed password."""
        pass
