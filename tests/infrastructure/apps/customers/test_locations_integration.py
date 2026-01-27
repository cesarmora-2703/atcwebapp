import pytest
from infrastructure.apps.customers.models import Department, City
from infrastructure.config.container import Container


@pytest.mark.django_db
class TestLocationOptions:
    def test_get_location_options(self):
        # 1. Setup Data
        dept = Department.objects.create(name="Test Dept")
        City.objects.create(name="Test City", department=dept)

        # 2. Execute Use Case (Integration level)
        use_case = Container.get_location_options_use_case()
        result = use_case.execute()

        # 3. Verify
        assert len(result) == 1
        assert result[0].name == "Test Dept"
        assert len(result[0].cities) == 1
        assert result[0].cities[0].name == "Test City"
