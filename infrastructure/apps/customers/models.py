from django.db import models
import uuid


# --- Modelos Auxiliares Geográficos ---
class Country(models.Model):
    id = models.CharField(
        primary_key=True, max_length=5, help_text="ISO Country Code (e.g. CO, ES)"
    )
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Department(models.Model):
    country = models.ForeignKey(
        Country, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=100)
    # Ejemplo: 'Antioquia', 'Cundinamarca'

    def __str__(self):
        return f"{self.name} ({self.country.id})"


class City(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    # Ejemplo: 'Medellín', 'Bogotá D.C.'

    def __str__(self):
        return f"{self.name} ({self.department.name})"


# --- Modelo Principal ---
class ORMCustomer(models.Model):
    ID_TYPE_CHOICES = [
        ("CC", "Cédula de Ciudadanía"),
        ("CE", "Cédula de Extranjería"),
        ("PAS", "Pasaporte"),
        ("NIT", "NIT"),
        ("TI", "Tarjeta de Identidad"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Nuevo: Relación con User
    user = models.ForeignKey(
        "accounts.ORMUser",
        on_delete=models.CASCADE,
        related_name="customers",
        help_text="User account associated with this customer",
    )

    # Identificación
    id_type = models.CharField(max_length=5, choices=ID_TYPE_CHOICES)
    id_number = models.CharField(
        max_length=50, unique=True
    )  # Unique para evitar duplicados

    # Datos Personales / Empresa
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    company_name = models.CharField(max_length=200, blank=True)

    # Contacto
    customer_email = models.EmailField(help_text="Customer contact email")
    billing_email = models.EmailField(
        blank=True, help_text="Billing email (if different from customer email)"
    )
    phone_1 = models.CharField(max_length=20, help_text="Indicativo +57")
    phone_2 = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)

    # Ubicación (Address Flattened para simplicidad en consulta, o relaciones FK)
    # Usaremos FK para ciudad/depto para consistencia, texto para lo demás
    city = models.ForeignKey(City, on_delete=models.PROTECT)
    address = models.CharField(max_length=255)
    neighborhood = models.CharField(max_length=100, blank=True)  # Barrio
    locality = models.CharField(max_length=100, blank=True)  # Localidad
    postal_zone = models.CharField(max_length=20, blank=True)
    country = models.ForeignKey(Country, on_delete=models.PROTECT)

    # Estado y Auditoría
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "customers"
