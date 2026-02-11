from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional


# --- ROLES Y PERMISOS ---
class UserRole(str, Enum):
    MANAGER = "MANAGER"  # Acceso total
    ADMIN = "ADMIN"  # Administra el laboratorio (tu cliente B2B)
    EMPLOYEE = "EMPLOYEE"  # Empleado que procesa trabajos
    TECHNICIAN = "TECHNICIAN"  # Tecnico
    CUSTOMER = "CUSTOMER"  # El Cliente
    DELIVERY = "DELIVERY"


# --- PERFIL DE USUARIO (Preferencias) ---
@dataclass(frozen=True)
class UserProfile:
    """
    Datos que NO son de negocio, sino de preferencia personal del usuario.
    Si cambias esto, no afecta facturación ni envíos.
    """

    position: Optional[str] = ""
    language: str = "es-CO"
    timezone: str = "America/Bogota"
    notifications_enabled: bool = True
    rh_grupo: Optional[str] = "A+"
    rh_tipo: Optional[str] = "positivo"
    phone: Optional[str] = ""
    contact_person: Optional[str] = ""
    phone_contact: Optional[str] = ""
    email_contact: Optional[str] = None


class IdType(str, Enum):
    CC = "CC"  # Cédula de Ciudadanía
    CE = "CE"  # Cédula de Extranjería
    PAS = "PAS"  # Pasaporte
    NIT = "NIT"  # Número Identificación Tributaria
    TI = "TI"  # Tarjeta de Identidad


@dataclass(frozen=True)  # Recomendación: Value Objects deberían ser inmutables
class LocationInfo:
    """Value Object para agrupar datos de ubicación"""

    address: str
    city: str  # Podría ser un ID o nombre
    department: str
    country: str = "Colombia"  # Default country
    postal_zone: str = ""
    neighborhood: str = ""  # Barrio
    locality: str = ""  # Localidad


@dataclass(frozen=True)
class CityInfo:
    id: int
    name: str


@dataclass(frozen=True)
class CountryInfo:
    id: str  # Código del país (e.g., 'CO', 'ES')
    name: str
    departments: List["DepartmentInfo"] = field(default_factory=list)


@dataclass(frozen=True)
class DepartmentInfo:
    id: int
    name: str
    country_id: Optional[str] = None
    cities: List[CityInfo] = field(default_factory=list)
