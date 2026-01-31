from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List

from .base import BaseRequestDTO, BaseResponseDTO, ValidationMixin, ValidationError
from core.domain.value_objects import IdType


@dataclass
class LocationDTO(BaseRequestDTO, ValidationMixin):
    """DTO for location information"""

    address: str
    city: str
    department: str = ""
    neighborhood: str = ""
    locality: str = ""
    postal_zone: str = ""

    def validate(self) -> None:
        self.validate_required_string(self.address, "address", 255)
        self.validate_required_string(self.city, "city", 100)


@dataclass
class CreateCustomerRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for customer creation requests"""

    user_id: str
    id_type: str
    id_number: str
    first_name: str = ""
    last_name: str = ""
    company_name: str = ""
    customer_email: str = ""
    billing_email: str = ""
    phone_1: str = ""
    phone_2: str = ""
    website: str = ""
    location: Optional[LocationDTO] = None
    # Flat location fields for backward compatibility
    address: str = ""
    city: str = ""
    department: str = ""
    neighborhood: str = ""
    locality: str = ""
    postal_zone: str = ""
    country_id: Optional[str] = None

    def validate(self) -> None:
        self.validate_uuid(self.user_id, "user_id")

        # Validate ID type
        try:
            IdType(self.id_type)
        except ValueError:
            raise ValidationError("Invalid ID type", "id_type")

        self.validate_required_string(self.id_number, "id_number", 50)
        self.validate_required_string(self.phone_1, "phone_1", 20)

        # Validate emails
        if self.customer_email:
            self.validate_email(self.customer_email, "customer_email")
        if self.billing_email:
            self.validate_email(self.billing_email, "billing_email")

        # Validate location (either nested or flat)
        if self.location:
            self.location.validate()
        elif self.address or self.city:
            # Use flat fields if location object not provided
            self.validate_required_string(self.address, "address", 255)
            self.validate_required_string(self.city, "city", 100)


@dataclass
class UpdateCustomerRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for customer update requests"""

    id_type: Optional[str] = None
    id_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    customer_email: Optional[str] = None
    billing_email: Optional[str] = None
    phone_1: Optional[str] = None
    phone_2: Optional[str] = None
    website: Optional[str] = None
    location: Optional[LocationDTO] = None
    is_active: Optional[bool] = None
    # Flat location fields
    address: Optional[str] = None
    city: Optional[str] = None
    department: Optional[str] = None
    neighborhood: Optional[str] = None
    locality: Optional[str] = None
    postal_zone: Optional[str] = None
    country_id: Optional[str] = None

    def validate(self) -> None:
        if self.id_type:
            try:
                IdType(self.id_type)
            except ValueError:
                raise ValidationError("Invalid ID type", "id_type")

        if self.id_number:
            self.validate_optional_string(self.id_number, "id_number", 50)

        if self.phone_1:
            self.validate_optional_string(self.phone_1, "phone_1", 20)

        if self.customer_email:
            self.validate_email(self.customer_email, "customer_email")

        if self.billing_email:
            self.validate_email(self.billing_email, "billing_email")

        if self.location:
            self.location.validate()

        # Validate flat fields
        if self.address:
            self.validate_optional_string(self.address, "address", 255)
        if self.city:
            self.validate_optional_string(self.city, "city", 100)


@dataclass
class CustomerResponseDTO(BaseResponseDTO):
    """DTO for customer response data"""

    id: str
    user_id: str
    id_type: str
    id_number: str
    first_name: str
    last_name: str
    company_name: str
    customer_email: str
    billing_email: str
    phone_1: str
    phone_2: str
    website: str
    city_display: Optional[str] = None
    is_active: bool = True
    created_at: Optional[str] = None
    modified_at: Optional[str] = None
    city_id: Optional[int] = None
    department_id: Optional[int] = None
    country_id: Optional[str] = None

    def validate(self) -> None:
        self.validate_uuid(self.id, "id")
        self.validate_uuid(self.user_id, "user_id")


@dataclass
class CustomerListResponseDTO(BaseResponseDTO):
    """DTO for customer list response"""

    customers: List[CustomerResponseDTO] = field(default_factory=list)

    def validate(self) -> None:
        for customer in self.customers:
            customer.validate()


@dataclass
class LocationOptionsResponseDTO(BaseResponseDTO):
    """DTO for location options response"""

    id: int
    name: str
    cities: List[Dict[str, Any]] = field(default_factory=list)

    def validate(self) -> None:
        self.validate_required_string(self.name, "name", 100)
        for city in self.cities:
            if not isinstance(city, dict):
                raise ValidationError("City must be a dictionary")
            if "id" not in city or "name" not in city:
                raise ValidationError("City must have id and name")
