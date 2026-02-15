from typing import List, Optional
from uuid import UUID
from core.domain.entities import Customer
from core.domain.value_objects import (
    IdType,
    LocationInfo,
    DepartmentInfo,
    CityInfo,
    CountryInfo,
)
from core.interfaces.repositories import CustomerRepository, LocationRepository
from infrastructure.apps.customers.models import ORMCustomer, City, Department, Country


class DjangoCustomerRepository(CustomerRepository):
    def save(self, customer: Customer) -> Customer:
        # Buscar la instancia de Ciudad (infra detail)
        # El ValueObject location.city puede traer el ID (str) o el nombre, depende del input.
        # Intentamos resolverlo como ID primero.

        city_input = customer.location.city
        city_orm = None

        # 1. Intentar buscar por ID
        if str(city_input).isdigit():
            city_orm = City.objects.filter(id=int(city_input)).first()

        # 2. Si no, buscar por nombre (Fallback legacy)
        if not city_orm:
            city_orm = City.objects.filter(name=city_input).first()

        if not city_orm:
            # Fallback o Error si la ciudad no existe en DB maestra
            raise ValueError(f"City '{city_input}' not found in DB")

        orm_obj, created = ORMCustomer.objects.update_or_create(
            id=customer.id,
            defaults={
                "id_type": customer.id_type.value,
                "id_number": customer.id_number,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "company_name": customer.company_name,
                "customer_email": customer.customer_email,
                "billing_email": customer.billing_email,
                "phone_1": customer.phone_1,
                "phone_2": customer.phone_2,
                "website": customer.website,
                "address": customer.location.address,
                "city": city_orm,
                "neighborhood": customer.location.neighborhood,
                "locality": customer.location.locality,
                "postal_zone": customer.location.postal_zone,
                "country_id": customer.country_id,
                "user_id": customer.user_id,
                "is_active": customer.is_active,
            },
        )
        return customer  # Retornamos la entidad pura

    def list_paginated(
        self,
        limit: int,
        offset: int,
        user_id: Optional[UUID] = None,
    ) -> tuple[list[Customer], int]:
        qs = ORMCustomer.objects.select_related(
            "city", "city__department", "country"
        ).filter(is_active=True)
        if user_id is not None:
            qs = qs.filter(user_id=user_id)
        total_count = qs.count()
        orm_customers = qs.order_by("-created_at")[offset : offset + limit]
        return [self._to_entity(orm_c) for orm_c in orm_customers], total_count

    def _to_entity(self, orm_c: ORMCustomer) -> Customer:
        """Helper privado para mapear ORM -> Entidad"""
        # Reconstruimos el Value Object Location
        loc = LocationInfo(
            address=orm_c.address,
            city=orm_c.city.name,
            department=orm_c.city.department.name,
            neighborhood=orm_c.neighborhood,
            locality=orm_c.locality,
            postal_zone=orm_c.postal_zone,
        )

        return Customer(
            id=orm_c.id,
            user_id=orm_c.user_id,
            id_type=IdType(orm_c.id_type),  # String a Enum
            id_number=orm_c.id_number,
            first_name=orm_c.first_name,
            last_name=orm_c.last_name,
            company_name=orm_c.company_name,
            customer_email=orm_c.customer_email,
            billing_email=orm_c.billing_email or orm_c.customer_email,  # Fallback
            phone_1=orm_c.phone_1,
            phone_2=orm_c.phone_2,
            website=orm_c.website,
            location=loc,
            city_id=orm_c.city_id,
            department_id=orm_c.city.department_id,
            country_id=orm_c.country_id,
            is_active=orm_c.is_active,
            created_at=orm_c.created_at,
            modified_at=orm_c.modified_at,
        )

    def get_by_id(
        self,
        customer_id: UUID,
        user_id: Optional[UUID] = None,
    ) -> Optional[Customer]:
        qs = ORMCustomer.objects.select_related(
            "city", "city__department", "country"
        ).filter(id=customer_id)
        if user_id is not None:
            qs = qs.filter(user_id=user_id)
        orm_c = qs.first()
        if not orm_c:
            return None
        return self._to_entity(orm_c)

    def delete(self, customer_id: UUID) -> None:
        """Soft delete via is_active flag"""
        ORMCustomer.objects.filter(id=customer_id).update(is_active=False)


class DjangoLocationRepository(LocationRepository):
    def list_countries(self) -> List[CountryInfo]:
        countries = Country.objects.all().order_by("name")
        return [CountryInfo(id=c.id, name=c.name) for c in countries]

    def list_departments(
        self, country_id: Optional[str] = None
    ) -> List[DepartmentInfo]:
        qs = Department.objects.prefetch_related("city_set").all()
        if country_id:
            qs = qs.filter(country_id=country_id)

        departments = qs.order_by("name")
        result = []
        for dept in departments:
            cities = [
                CityInfo(id=city.id, name=city.name)
                for city in dept.city_set.all().order_by("name")
            ]
            result.append(
                DepartmentInfo(
                    id=dept.id,
                    name=dept.name,
                    country_id=dept.country_id,
                    cities=cities,
                )
            )
        return result
