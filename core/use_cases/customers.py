import uuid
from core.domain.entities import Customer
from core.domain.value_objects import IdType, LocationInfo
from core.interfaces.repositories import CustomerRepository
from typing import List
from core.domain.entities import Customer
from core.interfaces.repositories import CustomerRepository


class CreateCustomerUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(self, data: dict) -> Customer:
        # Aquí transformarías un DTO plano a objetos de dominio

        # Soporte para estructura anidada o plana
        loc_data = data.get("location", data)

        # Mantenemos "Colombia" hardcodeado como regla de negocio por ahora
        loc = LocationInfo(
            address=loc_data["address"],
            city=loc_data["city"],
            department=loc_data.get(
                "department", ""
            ),  # Puede no venir si enviamos ID de ciudad
            neighborhood=loc_data.get("neighborhood", ""),
            locality=loc_data.get("locality", ""),
            postal_zone=loc_data.get("postal_zone", ""),
            country="Colombia",
        )

        customer = Customer(
            id=uuid.uuid4(),
            user_id=uuid.UUID(data["user_id"]),  # Required: link to User
            id_type=IdType(data["id_type"]),  # Convierte string a Enum
            id_number=data["id_number"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            company_name=data.get("company_name", ""),
            customer_email=data.get(
                "customer_email", data.get("email", "")
            ),  # Backward compat
            billing_email=data.get(
                "billing_email", data.get("customer_email", data.get("email", ""))
            ),
            phone_1=data["phone_1"],
            phone_2=data.get("phone_2", ""),
            website=data.get("website", ""),
            location=loc,
        )

        return self.repo.save(customer)


class ListCustomersUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(self) -> List[Customer]:
        # Aquí podrías aplicar filtros o lógica de negocio extra antes de retornar
        return self.repo.list_all()
