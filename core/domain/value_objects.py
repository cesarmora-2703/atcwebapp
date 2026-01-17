from enum import Enum
from dataclasses import dataclass

class IdType(str, Enum):
    CC = "CC"   # Cédula de Ciudadanía
    CE = "CE"   # Cédula de Extranjería
    PAS = "PAS" # Pasaporte
    NIT = "NIT" # Número Identificación Tributaria
    TI = "TI"   # Tarjeta de Identidad

@dataclass
class LocationInfo:
    """Value Object para agrupar datos de ubicación"""
    address: str
    city: str          # Podría ser un ID o nombre
    department: str
    country: str = "Colombia"
    postal_zone: str = ""
    neighborhood: str = "" # Barrio
    locality: str = ""     # Localidad


