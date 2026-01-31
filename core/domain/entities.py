from enum import Enum
from dataclasses import dataclass, field
import re
from uuid import UUID
from datetime import datetime
from typing import Optional
from .value_objects import IdType, LocationInfo, UserRole, UserProfile


@dataclass
class User:
    id: UUID
    email: str
    password: str
    role: UserRole
    profile: UserProfile

    # Metadatos de auditoría básica
    is_active: bool = True
    created_at: Optional[datetime] = None
    modified_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    failed_login_attempts: int = 0
    last_failed_login: Optional[datetime] = None
    locked_until: Optional[datetime] = None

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
        if len(self.password) < 12:
            raise ValueError("Password must be at least 12 characters")
        # Additional checks can be added, but Django validators handle complexity

    # --- Lógica de Dominio sobre Roles ---
    def is_staff_member(self) -> bool:
        """Determina si el usuario pertenece al staff interno"""
        return self.role in [
            UserRole.ADMIN,
            UserRole.MANAGER,
            UserRole.EMPLOYEE,
            UserRole.TECHNICIAN,
        ]

    def can_manage_catalog(self) -> bool:
        """Ejemplo de permiso basado en rol"""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER]


@dataclass
class Customer:
    id: UUID
    # VINCULACIÓN: El Customer pertenece a un User (para login)
    user_id: UUID

    id_type: IdType
    id_number: str
    location: LocationInfo
    phone_1: str
    customer_email: str
    # El email podría ser redundante si ya está en User,
    # pero a veces el email de facturación es distinto al de login.
    billing_email: str

    # IDs de infraestructura (opcionales para el dominio, útiles para el mapeo)
    city_id: Optional[int] = None
    department_id: Optional[int] = None
    country_id: Optional[str] = None

    # Opcionales
    first_name: str = ""
    last_name: str = ""
    company_name: str = ""
    phone_2: str = ""
    website: str = ""

    # Auditoría y Estado
    is_active: bool = True
    created_at: Optional[datetime] = None
    modified_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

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
