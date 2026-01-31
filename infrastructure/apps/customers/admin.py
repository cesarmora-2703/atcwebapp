from django.contrib import admin
from infrastructure.apps.customers.models import ORMCustomer, Department, City, Country


# --- Custom Admin for Country ---
@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)
    ordering = ("name",)


# --- Custom Admin for Department ---
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)
    ordering = ("name",)


# --- Custom Admin for City ---
@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "department")
    list_filter = ("department",)
    search_fields = ("name", "department__name")
    ordering = ("department__name", "name")


# --- Custom Admin for Customer ---
@admin.register(ORMCustomer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "id_number",
        "id_type",
        "get_full_name",
        "customer_email",
        "phone_1",
        "city",
    )
    list_filter = ("id_type", "city__department")
    search_fields = (
        "id_number",
        "first_name",
        "last_name",
        "company_name",
        "customer_email",
    )
    readonly_fields = ("id",)

    fieldsets = (
        ("Identification", {"fields": ("id", "id_type", "id_number")}),
        (
            "Personal Information",
            {"fields": ("first_name", "last_name", "company_name")},
        ),
        ("Contact", {"fields": ("customer_email", "phone_1", "phone_2", "website")}),
        (
            "Location",
            {
                "fields": (
                    "country",
                    "city",
                    "address",
                    "neighborhood",
                    "locality",
                    "postal_zone",
                )
            },
        ),
    )

    def get_full_name(self, obj):
        """Display full name or company name"""
        if obj.company_name:
            return obj.company_name
        return f"{obj.first_name} {obj.last_name}".strip() or "N/A"

    get_full_name.short_description = "Name"
