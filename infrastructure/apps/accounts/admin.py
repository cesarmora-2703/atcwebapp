from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import ORMUser
from core.domain.value_objects import UserRole


# Register your models here.
@admin.register(ORMUser)
class ORMUserAdmin(DjangoUserAdmin):
    """Custom admin for our clean‑arch user model."""

    # ------------------------------------------------------------------
    # Columns shown on the list view
    # ------------------------------------------------------------------
    list_display = ("email", "role", "is_staff", "is_active", "created_at")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("email",)
    # ------------------------------------------------------------------
    # Fields shown on the edit/add form
    # ------------------------------------------------------------------
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "role",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (_("Important dates"), {"fields": ("last_login",)}),
        (_("Profile"), {"fields": ("profile_data",)}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "role",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )

    # ------------------------------------------------------------------
    # Make the role field a dropdown that uses the enum values
    # ------------------------------------------------------------------
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "role":
            # Convert enum to (value, label) tuples
            kwargs["choices"] = [(role.value, role.name.title()) for role in UserRole]
        return super().formfield_for_choice_field(db_field, request, **kwargs)

    # ------------------------------------------------------------------
    # Optional: automatically set is_staff for any non‑customer role
    # ------------------------------------------------------------------
    def save_model(self, request, obj, form, change):
        if obj.role != UserRole.CUSTOMER.value:
            obj.is_staff = True  # staff can log into admin
        else:
            obj.is_staff = False
        super().save_model(request, obj, form, change)
