from dataclasses import dataclass
import re
from uuid import UUID


@dataclass
class User:
    id: UUID
    email: str
    password: str

    def __post_init__(self):
        self._validate_email()
        self._validate_password()

    def _validate_email(self):
        # Regla de negocio pura: el email debe terner un formato válido
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.email):
            raise ValueError("Invalid email format")

    def _validate_password(self):
        if not self.password or len(self.password.strip()) == 0:
            raise ValueError("Password cannot be empty")
