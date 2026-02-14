import uuid
from typing import List, Optional
from uuid import UUID

from core.domain.entities import Customer
from core.domain.value_objects import IdType, LocationInfo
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
            department=loc_data.get("department", ""),
            neighborhood=loc_data.get("neighborhood", ""),
            locality=loc_data.get("locality", ""),
            postal_zone=loc_data.get("postal_zone", ""),
        )

        customer = Customer(
            id=uuid.uuid4(),
            user_id=uuid.UUID(data["user_id"]),
            id_type=IdType(data["id_type"]),
            id_number=data["id_number"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            company_name=data.get("company_name", ""),
            customer_email=data.get("customer_email", data.get("email", "")),
            billing_email=data.get(
                "billing_email", data.get("customer_email", data.get("email", ""))
            ),
            phone_1=data["phone_1"],
            phone_2=data.get("phone_2", ""),
            website=data.get("website", ""),
            location=loc,
            country_id=data.get("country_id"),
            is_active=True,
        )

        return self.repo.save(customer)


class ListCustomersUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(
        self,
        page: int = 1,
        limit: int = 7,
        filter_by_user_id: Optional[UUID] = None,
    ) -> tuple[List[Customer], int]:
        """When filter_by_user_id is set (e.g. CUSTOMER role), only that user's customers are returned."""
        offset = (page - 1) * limit
        return self.repo.list_paginated(limit, offset, user_id=filter_by_user_id)


class GetCustomerUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(
        self,
        customer_id: uuid.UUID,
        filter_by_user_id: Optional[UUID] = None,
    ) -> Customer:
        """When filter_by_user_id is set (e.g. CUSTOMER role), only returns customer if it belongs to that user."""
        customer = self.repo.get_by_id(customer_id, user_id=filter_by_user_id)
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")
        return customer


class UpdateCustomerUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(self, customer_id: uuid.UUID, data: dict) -> Customer:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")

        # Update fields if present in data
        if "id_type" in data:
            customer.id_type = IdType(data["id_type"])
        if "id_number" in data:
            customer.id_number = data["id_number"]
        if "first_name" in data:
            customer.first_name = data["first_name"]
        if "last_name" in data:
            customer.last_name = data["last_name"]
        if "company_name" in data:
            customer.company_name = data["company_name"]
        if "customer_email" in data:
            customer.customer_email = data["customer_email"]
        if "billing_email" in data:
            customer.billing_email = data["billing_email"]
        if "phone_1" in data:
            customer.phone_1 = data["phone_1"]
        if "phone_2" in data:
            customer.phone_2 = data["phone_2"]
        if "website" in data:
            customer.website = data["website"]
        if "country_id" in data:
            customer.country_id = data["country_id"]

        if "location" in data or any(
            k in data
            for k in [
                "address",
                "city",
                "department",
                "neighborhood",
                "locality",
                "postal_zone",
            ]
        ):
            loc_data = data.get("location", data)
            from dataclasses import replace

            # Solo actualizamos si no es None o string vacio (opcional segun negocio, pero None seguro)
            customer.location = replace(
                customer.location,
                address=loc_data.get("address", customer.location.address),
                city=loc_data.get("city", customer.location.city),
                department=loc_data.get("department", customer.location.department),
                neighborhood=loc_data.get(
                    "neighborhood", customer.location.neighborhood
                ),
                locality=loc_data.get("locality", customer.location.locality),
                postal_zone=loc_data.get("postal_zone", customer.location.postal_zone),
            )

        # IDs especificos de infraestructura si vienen
        if "city_id" in data and data["city_id"] is not None:
            customer.city_id = data["city_id"]
        if "department_id" in data and data["department_id"] is not None:
            customer.department_id = data["department_id"]
        if "country_id" in data and data["country_id"] is not None:
            customer.country_id = data["country_id"]

        if "is_active" in data:
            customer.is_active = data["is_active"]

        return self.repo.save(customer)


class DeleteCustomerUseCase:
    """Soft delete: deactivates the customer"""

    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(self, customer_id: uuid.UUID):
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")

        customer.is_active = False
        self.repo.save(customer)
