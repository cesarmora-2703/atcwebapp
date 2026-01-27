from django.db import models
from django.contrib.auth.models import (
    BaseUserManager,
    AbstractBaseUser,
    PermissionsMixin,
)
from django.contrib.auth.hashers import make_password
import uuid


# Create your models here.
class ORMUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "ADMIN")  # Superusers are admins

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class ORMUser(AbstractBaseUser, PermissionsMixin):
    # Roles disponibles
    ROLE_CHOICES = [
        ("MANAGER", "Manager"),
        ("ADMIN", "Admin"),
        ("EMPLOYEE", "Employee"),
        ("TECHNICIAN", "Technician"),
        ("CUSTOMER", "Customer"),
        ("DELIVERY", "Delivery"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    last_failed_login = models.DateTimeField(null=True, blank=True)
    locked_until = models.DateTimeField(null=True, blank=True)

    # Nuevo: Role
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="CUSTOMER")

    # Nuevo: Profile data (stored as JSON)
    profile_data = models.JSONField(
        default=dict, blank=True, help_text="User profile preferences"
    )

    # Django admin fields
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    # Nuevo: Audit fields
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    modified_at = models.DateTimeField(auto_now=True, null=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = ORMUserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users"
        # Custom permission that allows a manager to create staff users
        permissions = [
            ("can_register_staff", "Can register staff members via admin"),
        ]

    def __str__(self):
        return self.email

    @property
    def profile(self):
        """
        Devuelve profile_data.
        Django templates permiten acceso con punto para dicts (profile.language).
        """
        return self.profile_data


class BlacklistedToken(models.Model):
    token = models.CharField(max_length=500, unique=True)
    blacklisted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "blacklisted_tokens"

    def __str__(self):
        return f"Blacklisted token: {self.token[:20]}..."
