from abc import ABC, abstractmethod
from core.domain.entities import User, Customer
from core.domain.value_objects import DepartmentInfo, CountryInfo
from uuid import UUID
from typing import Optional, List


class UserRepository(ABC):
    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        pass

    @abstractmethod
    def get_by_id(self, user_id: UUID) -> User | None:
        pass

    @abstractmethod
    def save(self, user: User) -> User:
        pass


class CustomerRepository(ABC):
    @abstractmethod
    def save(self, customer: Customer) -> Customer:
        pass

    @abstractmethod
    def list_paginated(
        self,
        limit: int,
        offset: int,
        user_id: Optional[UUID] = None,
    ) -> tuple[list[Customer], int]:
        """List customers. If user_id is set, only return customers for that user (IDOR prevention)."""
        pass

    @abstractmethod
    def get_by_id(
        self,
        customer_id: UUID,
        user_id: Optional[UUID] = None,
    ) -> Optional[Customer]:
        """Get customer by id. If user_id is set, only return if customer belongs to that user (IDOR prevention)."""
        pass

    @abstractmethod
    def delete(self, customer_id: UUID) -> None:
        pass


class LocationRepository(ABC):
    @abstractmethod
    def list_countries(self) -> List[CountryInfo]:
        """Lists all countries."""
        pass

    @abstractmethod
    def list_departments(
        self, country_id: Optional[str] = None
    ) -> List[DepartmentInfo]:
        """Lists all departments with their cities."""
        pass
