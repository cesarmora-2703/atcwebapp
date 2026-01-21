from django.contrib import admin
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import ORMUser
from core.domain.value_objects import UserRole
from django.urls import path
from django.template.response import TemplateResponse
from .views import AdminRegisterStaffView


# Register your models here.
@admin.register(ORMUser)
class ORMUserAdmin(DjangoUserAdmin):
    """Custom admin for our clean‑arch user model."""

    # 1. Fix the ordering error
    ordering = ("email",)
    # 2. Fix the username error
    username_field = "email"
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
        """if obj.role != UserRole.CUSTOMER.value:
            obj.is_staff = True  # staff can log into admin
        else:
            obj.is_staff = False
        super().save_model(request, obj, form, change)"""

        super().save_model(request, obj, form, change)
        # Clear existing groups
        obj.groups.clear()
        # Assign based on role
        role_to_group = {
            UserRole.ADMIN.value: "Admins",
            UserRole.MANAGER.value: "Managers",
            UserRole.EMPLOYEE.value: "Employees",
            # Staff roles that don’t need a special group can stay empty
        }
        group_name = role_to_group.get(obj.role)
        if group_name:
            group = Group.objects.get(name=group_name)
            obj.groups.add(group)


class CustomAdminSite(admin.AdminSite):
    site_header = "CleanApp Administration"
    site_title = "CleanApp Admin"
    index_title = "Welcome to the CleanApp admin"

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "staff-register/",
                self.admin_view(self.staff_register),
                name="staff_register",
            ),
        ]
        return custom + urls

    def staff_register(self, request):
        """Render the staff‑registration page inside the admin layout."""
        if request.method == "POST":
            # Re‑use the existing API view logic
            return AdminRegisterStaffView.as_view()(request)
        # GET → render the HTML form
        return TemplateResponse(request, "accounts/register_staff.html", {})


# Register the custom site instance
custom_admin_site = CustomAdminSite(name="custom_admin")
custom_admin_site.register(ORMUser, ORMUserAdmin)
