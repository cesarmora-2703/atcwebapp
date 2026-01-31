from typing import List, Optional, Dict, Any
from core.domain.value_objects import DepartmentInfo, CountryInfo
from core.interfaces.repositories import LocationRepository


class GetLocationOptionsUseCase:
    def __init__(self, repo: LocationRepository):
        self.repo = repo

    def execute(self, country_id: Optional[str] = None) -> Dict[str, Any]:
        countries = self.repo.list_countries()
        departments = self.repo.list_departments(country_id)
        return {"countries": countries, "departments": departments}
