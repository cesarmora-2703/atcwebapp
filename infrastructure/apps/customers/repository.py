from core.domain.entities import Customer
from core.domain.value_objects import IdType, LocationInfo
from core.interfaces.repositories import CustomerRepository
from infrastructure.apps.customers.models import ORMCustomer, City


class DjangoCustomerRepository(CustomerRepository):
    def save(self, customer: Customer) -> Customer:
        # Buscar la instancia de Ciudad (infra detail)
        # Asumimos que la ciudad viene por ID o Nombre exacto.
        # Para simplificar este ejemplo, buscamos por nombre, pero en prod usaríamos ID.
        city_orm = City.objects.filter(name=customer.location.city).first()
        if not city_orm:
            # Fallback o Error si la ciudad no existe en DB maestra
            raise ValueError(f"City {customer.location.city} not found in DB")

        orm_obj, created = ORMCustomer.objects.update_or_create(
            id=customer.id,
            defaults={
                "id_type": customer.id_type.value,
                "id_number": customer.id_number,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "company_name": customer.company_name,
                "email": customer.email,
                "phone_1": customer.phone_1,
                "phone_2": customer.phone_2,
                "website": customer.website,
                "address": customer.location.address,
                "city": city_orm,
                "neighborhood": customer.location.neighborhood,
                "locality": customer.location.locality,
                "postal_zone": customer.location.postal_zone,
            },
        )
        return customer  # Retornamos la entidad pura

    def list_all(self) -> list[Customer]:
        # Implementar mapeo inverso ORM -> Entity
        pass

    def get_by_id(self, id):
        pass
