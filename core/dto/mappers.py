from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime

from core.domain.entities import User, Customer
from core.dto.user_dtos import UserResponseDTO
from core.dto.customer_dtos import CustomerResponseDTO, LocationOptionsResponseDTO


class EntityToDTOMapper:
    """Utility class to convert domain entities to DTOs"""

    @staticmethod
    def user_to_response_dto(user: User) -> UserResponseDTO:
        """Convert User entity to UserResponseDTO"""
        return UserResponseDTO(
            id=str(user.id),
            email=user.email,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at.isoformat() if user.created_at else None,
            modified_at=user.modified_at.isoformat() if user.modified_at else None,
            profile=user.profile.__dict__ if user.profile else {},
        )

    @staticmethod
    def customer_to_response_dto(customer: Customer) -> CustomerResponseDTO:
        """Convert Customer entity to CustomerResponseDTO"""
        return CustomerResponseDTO(
            id=str(customer.id),
            user_id=str(customer.user_id),
            id_type=customer.id_type.value,
            id_number=customer.id_number,
            first_name=customer.first_name,
            last_name=customer.last_name,
            company_name=customer.company_name,
            customer_email=customer.customer_email,
            billing_email=customer.billing_email,
            phone_1=customer.phone_1,
            phone_2=customer.phone_2,
            website=customer.website,
            city_display=f"{customer.location.city}, {customer.location.department}",
            is_active=customer.is_active,
            created_at=customer.created_at.isoformat() if customer.created_at else None,
            modified_at=(
                customer.modified_at.isoformat() if customer.modified_at else None
            ),
            city_id=customer.city_id,
            department_id=customer.department_id,
            country_id=customer.country_id,
        )

    @staticmethod
    def customer_list_to_response_dto(
        customers: List[Customer],
    ) -> List[Dict[str, Any]]:
        """Convert list of Customer entities to list of dictionaries"""
        return [
            EntityToDTOMapper.customer_to_response_dto(customer).to_dict()
            for customer in customers
        ]

    @staticmethod
    def location_options_to_response_dto(
        departments: List[Any],
    ) -> List[Dict[str, Any]]:
        """Convert location options to response DTO format"""
        result = []
        for dept in departments:
            cities_data = [{"id": city.id, "name": city.name} for city in dept.cities]
            result.append({"id": dept.id, "name": dept.name, "cities": cities_data})
        return result


class RequestToEntityMapper:
    """Utility class to convert DTOs to domain entities or compatible dicts"""

    @staticmethod
    def create_customer_dto_to_dict(dto) -> Dict[str, Any]:
        """Convert CreateCustomerRequestDTO to dict for use case compatibility"""
        result = {
            "user_id": dto.user_id,
            "id_type": dto.id_type,
            "id_number": dto.id_number,
            "first_name": dto.first_name,
            "last_name": dto.last_name,
            "company_name": dto.company_name,
            "customer_email": dto.customer_email,
            "billing_email": dto.billing_email,
            "phone_1": dto.phone_1,
            "phone_2": dto.phone_2,
            "website": dto.website,
            "country_id": dto.country_id,
        }

        # Handle location data
        if dto.location:
            result.update(
                {
                    "location": {
                        "address": dto.location.address,
                        "city": dto.location.city,
                        "department": dto.location.department,
                        "neighborhood": dto.location.neighborhood,
                        "locality": dto.location.locality,
                        "postal_zone": dto.location.postal_zone,
                    }
                }
            )
        elif dto.address or dto.city:
            # Use flat fields
            result.update(
                {
                    "address": dto.address,
                    "city": dto.city,
                    "department": dto.department,
                    "neighborhood": dto.neighborhood,
                    "locality": dto.locality,
                    "postal_zone": dto.postal_zone,
                }
            )

        return result

    @staticmethod
    def update_customer_dto_to_dict(dto) -> Dict[str, Any]:
        """Convert UpdateCustomerRequestDTO to dict for use case compatibility"""
        result = {}
        if dto.id_type is not None:
            result["id_type"] = dto.id_type
        if dto.id_number is not None:
            result["id_number"] = dto.id_number
        if dto.first_name is not None:
            result["first_name"] = dto.first_name
        if dto.last_name is not None:
            result["last_name"] = dto.last_name
        if dto.company_name is not None:
            result["company_name"] = dto.company_name
        if dto.customer_email is not None:
            result["customer_email"] = dto.customer_email
        if dto.billing_email is not None:
            result["billing_email"] = dto.billing_email
        if dto.phone_1 is not None:
            result["phone_1"] = dto.phone_1
        if dto.phone_2 is not None:
            result["phone_2"] = dto.phone_2
        if dto.website is not None:
            result["website"] = dto.website
        if dto.country_id is not None:
            result["country_id"] = dto.country_id
        if dto.is_active is not None:
            result["is_active"] = dto.is_active

        # Handle location
        if dto.location:
            result["location"] = {
                "address": dto.location.address,
                "city": dto.location.city,
                "department": dto.location.department,
                "neighborhood": dto.location.neighborhood,
                "locality": dto.location.locality,
                "postal_zone": dto.location.postal_zone,
            }
        elif any(
            v is not None
            for v in [
                dto.address,
                dto.city,
                dto.department,
                dto.neighborhood,
                dto.locality,
                dto.postal_zone,
            ]
        ):
            loc = {}
            if dto.address is not None:
                loc["address"] = dto.address
            if dto.city is not None:
                loc["city"] = dto.city
            if dto.department is not None:
                loc["department"] = dto.department
            if dto.neighborhood is not None:
                loc["neighborhood"] = dto.neighborhood
            if dto.locality is not None:
                loc["locality"] = dto.locality
            if dto.postal_zone is not None:
                loc["postal_zone"] = dto.postal_zone
            result["location"] = loc

        return result


class ValidationErrorFormatter:
    """Utility to format validation errors for API responses"""

    @staticmethod
    def format_validation_error(error: Exception) -> Dict[str, Any]:
        """Format validation error for API response"""
        if hasattr(error, "field") and error.field:
            return {
                "error": error.message,
                "field": error.field,
                "type": "validation_error",
            }
        return {"error": error.message, "type": "validation_error"}
