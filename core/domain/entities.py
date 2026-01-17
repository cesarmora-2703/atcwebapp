from dataclasses import dataclass
import re
from uuid import UUID
from typing import Optional
from .value_objects import IdType, LocationInfo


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


@dataclass
class Customer:
    id: UUID
    id_type: IdType
    id_number: str
    location: LocationInfo
    phone_1: str
    email: str

    # Opcionales
    first_name: str = ""
    last_name: str = ""
    company_name: str = ""
    phone_2: str = ""
    website: str = ""

    @property
    def full_name(self) -> str:
        if self.company_name:
            return self.company_name
        return f"{self.first_name} {self.last_name}".strip()

    def __post_init__(self):
        self._validate()

    def _validate(self):
        if self.id_type == IdType.NIT and not self.company_name:
            raise ValueError("Clients with NIT must have a Company Name")
        if self.id_type != IdType.NIT and not (self.first_name and self.last_name):
            raise ValueError("Personal ID requires First and Last Name")
