from typing import List
from core.domain.value_objects import DepartmentInfo
from core.interfaces.repositories import LocationRepository


class GetLocationOptionsUseCase:
    def __init__(self, repo: LocationRepository):
        self.repo = repo

    def execute(self) -> List[DepartmentInfo]:
        return self.repo.list_departments()
