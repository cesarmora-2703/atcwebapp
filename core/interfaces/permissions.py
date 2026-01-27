from abc import ABC, abstractmethod
from core.domain.entities import User


class PermissionService(ABC):
    @abstractmethod
    def can_manage_customers(self, user: User) -> bool:
        """Determines if the user has permission to manage (update/delete) customers."""
        pass
