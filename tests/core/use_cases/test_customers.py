import pytest
from unittest.mock import Mock
from core.domain.entities import Customer
from core.domain.value_objects import IdType, LocationInfo
from core.use_cases.customers import (
    CreateCustomerUseCase,
    GetCustomerUseCase,
    UpdateCustomerUseCase,
    DeleteCustomerUseCase,
    ListCustomersUseCase,
)
from core.interfaces.repositories import CustomerRepository
import uuid


@pytest.fixture
def mock_repo():
    repo = Mock(spec=CustomerRepository)
    repo.list_paginated = Mock(return_value=([], 0))
    return repo


class TestCreateCustomerUseCase:
    def test_create_customer_success(self, mock_repo):
        use_case = CreateCustomerUseCase(mock_repo)
        data = {
            "user_id": str(uuid.uuid4()),
            "id_type": "CC",
            "id_number": "123456789",
            "first_name": "Juan",
            "last_name": "Perez",
            "customer_email": "juan@test.com",
            "billing_email": "juan@test.com",
            "phone_1": "+573001234567",
            "address": "Calle 123",
            "city": "Bogota",
            "department": "Cundinamarca",
        }
        mock_repo.save.return_value = Mock(spec=Customer)
        result = use_case.execute(data)
        mock_repo.save.assert_called_once()
        saved_customer = mock_repo.save.call_args[0][0]
        assert saved_customer.id_type == IdType.CC
        assert saved_customer.id_number == "123456789"

    def test_create_customer_nit_without_company_fails(self, mock_repo):
        use_case = CreateCustomerUseCase(mock_repo)
        data = {
            "user_id": str(uuid.uuid4()),
            "id_type": "NIT",
            "id_number": "900123456",
            "company_name": "",
            "customer_email": "empresa@test.com",
            "phone_1": "+573001234567",
            "address": "Calle 123",
            "city": "Bogota",
        }
        with pytest.raises(ValueError, match="Company Name"):
            use_case.execute(data)

    def test_create_customer_cc_requires_names(self, mock_repo):
        use_case = CreateCustomerUseCase(mock_repo)
        data = {
            "user_id": str(uuid.uuid4()),
            "id_type": "CC",
            "id_number": "123456789",
            "first_name": "",
            "last_name": "Perez",
            "customer_email": "juan@test.com",
            "phone_1": "+573001234567",
            "address": "Calle 123",
            "city": "Bogota",
        }
        with pytest.raises(ValueError, match="First and Last Name"):
            use_case.execute(data)


class TestGetCustomerUseCase:
    def test_get_customer_success(self, mock_repo):
        use_case = GetCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        expected_customer = Mock(spec=Customer)
        mock_repo.get_by_id.return_value = expected_customer
        result = use_case.execute(customer_id)
        assert result == expected_customer
        mock_repo.get_by_id.assert_called_once_with(customer_id, user_id=None)

    def test_get_customer_not_found(self, mock_repo):
        use_case = GetCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        mock_repo.get_by_id.return_value = None
        with pytest.raises(ValueError, match="not found"):
            use_case.execute(customer_id)


class TestUpdateCustomerUseCase:
    def test_update_customer_success(self, mock_repo):
        use_case = UpdateCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        existing_customer = Mock(spec=Customer)
        existing_customer.id = customer_id
        existing_customer.id_type = IdType.CC
        existing_customer.first_name = "Juan"
        mock_repo.get_by_id.return_value = existing_customer
        mock_repo.save.return_value = existing_customer
        data = {"first_name": "Juan Carlos", "phone_1": "+573009876543"}
        result = use_case.execute(customer_id, data)
        assert result.first_name == "Juan Carlos"
        mock_repo.save.assert_called_once()

    def test_update_customer_not_found(self, mock_repo):
        use_case = UpdateCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        mock_repo.get_by_id.return_value = None
        with pytest.raises(ValueError, match="not found"):
            use_case.execute(customer_id, {"first_name": "New"})

    def test_update_customer_change_id_type(self, mock_repo):
        use_case = UpdateCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        existing_customer = Mock(spec=Customer)
        existing_customer.id = customer_id
        existing_customer.id_type = IdType.CC
        mock_repo.get_by_id.return_value = existing_customer
        mock_repo.save.return_value = existing_customer
        data = {"id_type": "CE"}
        result = use_case.execute(customer_id, data)
        assert result.id_type == IdType.CE


class TestDeleteCustomerUseCase:
    def test_delete_customer_deactivates(self, mock_repo):
        use_case = DeleteCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        existing_customer = Mock(spec=Customer)
        existing_customer.id = customer_id
        existing_customer.is_active = True
        mock_repo.get_by_id.return_value = existing_customer
        use_case.execute(customer_id)
        assert existing_customer.is_active is False
        mock_repo.save.assert_called_once_with(existing_customer)

    def test_delete_customer_not_found(self, mock_repo):
        use_case = DeleteCustomerUseCase(mock_repo)
        customer_id = uuid.uuid4()
        mock_repo.get_by_id.return_value = None
        with pytest.raises(ValueError, match="not found"):
            use_case.execute(customer_id)


class TestListCustomersUseCase:
    def test_list_all_customers(self, mock_repo):
        use_case = ListCustomersUseCase(mock_repo)
        expected_customers = [Mock(spec=Customer), Mock(spec=Customer)]
        mock_repo.list_paginated.return_value = (expected_customers, 2)
        result, total = use_case.execute()
        assert result == expected_customers
        assert total == 2
        assert len(result) == 2

    def test_list_returns_empty_when_none(self, mock_repo):
        use_case = ListCustomersUseCase(mock_repo)
        mock_repo.list_paginated.return_value = ([], 0)
        result, total = use_case.execute()
        assert result == []
        assert total == 0
