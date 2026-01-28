from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from uuid import UUID

from .base import BaseRequestDTO, BaseResponseDTO, ValidationMixin, ValidationError
from core.domain.value_objects import UserRole


@dataclass
class RegisterUserRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for user registration requests"""

    email: str
    password: str
    confirm_password: Optional[str] = None
    role: str = "CUSTOMER"
    profile: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        self.validate_email(self.email)
        self.validate_password(self.password)

        if self.confirm_password and self.password != self.confirm_password:
            raise ValidationError("Passwords do not match", "confirm_password")

        # Validate role
        try:
            UserRole(self.role)
        except ValueError:
            raise ValidationError("Invalid role specified", "role")


@dataclass
class UserResponseDTO(BaseResponseDTO, ValidationMixin):
    """DTO for user response data"""

    id: str
    email: str
    role: str
    is_active: bool
    created_at: Optional[str] = None
    modified_at: Optional[str] = None
    profile: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if self.id:
            self.validate_uuid(self.id, "id")
        self.validate_email(self.email)
        if not self.password:
            raise ValidationError("Password is required", "password")


@dataclass
class AdminRegisterStaffRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for admin staff registration requests"""

    email: str
    password: str
    role: str = "EMPLOYEE"
    profile: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        self.validate_email(self.email)
        self.validate_password(self.password)

        try:
            UserRole(self.role)
        except ValueError:
            raise ValidationError("Invalid role specified", "role")

        # Validate staff roles only
        staff_roles = ["ADMIN", "MANAGER", "EMPLOYEE", "TECHNICIAN", "DELIVERY"]
        if self.role not in staff_roles:
            raise ValidationError("Only staff roles are allowed", "role")


@dataclass
class UpdateUserProfileRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for updating user profile"""

    user_id: Optional[str] = None
    profile: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if self.user_id:
            self.validate_uuid(self.user_id, "user_id")


@dataclass
class UserResponseDTO(BaseResponseDTO):
    """DTO for user response data"""

    id: str
    email: str
    role: str
    is_active: bool
    created_at: Optional[str] = None
    modified_at: Optional[str] = None
    profile: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if self.id:
            self.validate_uuid(self.id, "id")
        self.validate_email(self.email)


@dataclass
class LoginResponseDTO(BaseResponseDTO):
    """DTO for login response"""

    message: str
    user: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None


@dataclass
class PasswordResetRequestDTO(BaseRequestDTO, ValidationMixin):
    """DTO for password reset requests"""

    email: str

    def validate(self) -> None:
        self.validate_email(self.email)


@dataclass
class PasswordResetConfirmDTO(BaseRequestDTO, ValidationMixin):
    """DTO for password reset confirmation"""

    uid: str
    token: str
    new_password: str

    def validate(self) -> None:
        self.validate_password(self.new_password, "new_password")
        if not self.uid:
            raise ValidationError("UID is required", "uid")
        if not self.token:
            raise ValidationError("Token is required", "token")


@dataclass
class ActivateUserDTO(BaseRequestDTO, ValidationMixin):
    """DTO for user activation"""

    uid: str
    token: str

    def validate(self) -> None:
        if not self.uid:
            raise ValidationError("UID is required", "uid")
        if not self.token:
            raise ValidationError("Token is required", "token")
