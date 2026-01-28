from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from abc import ABC, abstractmethod
import re
from uuid import UUID


class ValidationError(Exception):
    """Custom validation exception for DTOs"""

    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(message)


@dataclass
class BaseDTO(ABC):
    """Base class for all DTOs with validation capabilities"""

    def validate(self) -> None:
        """Validate the DTO. Raises ValidationError if invalid."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Convert DTO to dictionary."""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, UUID):
                result[key] = str(value)
            elif hasattr(value, "to_dict"):
                result[key] = value.to_dict()
            else:
                result[key] = value
        return result


@dataclass
class BaseRequestDTO(BaseDTO):
    """Base class for request DTOs"""

    def validate(self) -> None:
        """Override to add specific validation logic"""
        super().validate()


@dataclass
class BaseResponseDTO(BaseDTO):
    """Base class for response DTOs"""

    def validate(self) -> None:
        """Override to add specific validation logic"""
        super().validate()


# Validation utilities
class ValidationMixin:
    """Common validation methods for DTOs"""

    @staticmethod
    def validate_email(email: str, field_name: str = "email") -> None:
        if not email or not isinstance(email, str):
            raise ValidationError(
                f"{field_name} is required and must be a string", field_name
            )
        if len(email) > 254:
            raise ValidationError(
                f"{field_name} is too long (max 254 characters)", field_name
            )
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            raise ValidationError(f"Invalid {field_name} format", field_name)

    @staticmethod
    def validate_password(password: str, field_name: str = "password") -> None:
        if not password or not isinstance(password, str):
            raise ValidationError(
                f"{field_name} is required and must be a string", field_name
            )
        if len(password) < 12:
            raise ValidationError(
                f"{field_name} must be at least 12 characters", field_name
            )
        if len(password) > 128:
            raise ValidationError(
                f"{field_name} is too long (max 128 characters)", field_name
            )

    @staticmethod
    def validate_required_string(
        value: str, field_name: str, max_length: int = 255
    ) -> None:
        if not value or not isinstance(value, str):
            raise ValidationError(
                f"{field_name} is required and must be a string", field_name
            )
        if len(value.strip()) == 0:
            raise ValidationError(f"{field_name} cannot be empty", field_name)
        if len(value) > max_length:
            raise ValidationError(
                f"{field_name} is too long (max {max_length} characters)", field_name
            )

    @staticmethod
    def validate_optional_string(
        value: Optional[str], field_name: str, max_length: int = 255
    ) -> None:
        if value is not None:
            if not isinstance(value, str):
                raise ValidationError(f"{field_name} must be a string", field_name)
            if len(value) > max_length:
                raise ValidationError(
                    f"{field_name} is too long (max {max_length} characters)",
                    field_name,
                )

    @staticmethod
    def validate_uuid(uuid_str: str, field_name: str) -> None:
        try:
            UUID(str(uuid_str))
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be a valid UUID", field_name)
