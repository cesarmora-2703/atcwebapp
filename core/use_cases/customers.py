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
        # Mantenemos "Colombia" hardcodeado como regla de negocio por ahora
        loc = LocationInfo(
            address=data["address"],
            city=data["city"],
            department=data["department"],
            neighborhood=data.get("neighborhood", ""),
            locality=data.get("locality", ""),
            postal_zone=data.get("postal_zone", ""),
            country="Colombia",
        )

        customer = Customer(
            id=uuid.uuid4(),
            id_type=IdType(data["id_type"]),  # Convierte string a Enum
            id_number=data["id_number"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            company_name=data.get("company_name", ""),
            email=data["email"],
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
