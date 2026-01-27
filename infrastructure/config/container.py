from core.use_cases.register import RegisterUserUseCase
from core.use_cases.login import LoginUserUseCase
from core.use_cases.password_recovery import (
    RequestPasswordResetUseCase,
    ResetPasswordConfirmUseCase,
    ActivateUserUseCase,
)
from core.use_cases.customers import (
    CreateCustomerUseCase,
    ListCustomersUseCase,
    GetCustomerUseCase,
    UpdateCustomerUseCase,
    DeleteCustomerUseCase,
)
from core.use_cases.locations import GetLocationOptionsUseCase
from core.use_cases.users import UpdateUserUseCase

from infrastructure.adapters import (
    DjangoUserRepository,
    DjangoPasswordHasher,
    DjangoEmailService,
    DjangoTokenGenerator,
    SimpleJWTTokenService,  # Importado
    DjangoPermissionService,
)
from infrastructure.apps.customers.repository import (
    DjangoCustomerRepository,
    DjangoLocationRepository,
)


class Container:
    """
    Simple Dependency Injection Container.
    Manages the instantiation of repositories, services, and use cases.
    """

    # --- Repositories & Services (Singletons usually) ---
    @staticmethod
    def user_repository():
        return DjangoUserRepository()

    @staticmethod
    def password_hasher():
        return DjangoPasswordHasher()

    @staticmethod
    def email_service():
        return DjangoEmailService()

    @staticmethod
    def token_generator():
        return DjangoTokenGenerator()

    @staticmethod
    def token_service():
        return SimpleJWTTokenService()

    @staticmethod
    def permission_service():
        return DjangoPermissionService()

    @staticmethod
    def customer_repository():
        return DjangoCustomerRepository()

    # --- Use Cases (Factories) ---
    @staticmethod
    def register_user_use_case():
        return RegisterUserUseCase(
            user_repo=Container.user_repository(),
            hasher=Container.password_hasher(),
            email_service=Container.email_service(),
            token_generator=Container.token_generator(),
        )

    @staticmethod
    def login_user_use_case():
        return LoginUserUseCase(
            user_repo=Container.user_repository(),
            hasher=Container.password_hasher(),
            token_service=Container.token_service(),
        )

    @staticmethod
    def request_password_reset_use_case():
        return RequestPasswordResetUseCase(
            user_repo=Container.user_repository(),
            email_service=Container.email_service(),
            token_generator=Container.token_generator(),
        )

    @staticmethod
    def create_customer_use_case():
        return CreateCustomerUseCase(repo=Container.customer_repository())

    @staticmethod
    def list_customers_use_case():
        return ListCustomersUseCase(repo=Container.customer_repository())

    @staticmethod
    def get_customer_use_case():
        return GetCustomerUseCase(repo=Container.customer_repository())

    @staticmethod
    def update_customer_use_case():
        return UpdateCustomerUseCase(repo=Container.customer_repository())

    @staticmethod
    def delete_customer_use_case():
        return DeleteCustomerUseCase(repo=Container.customer_repository())

    @staticmethod
    def reset_password_confirm_use_case():
        return ResetPasswordConfirmUseCase(
            user_repo=Container.user_repository(),
            token_generator=Container.token_generator(),
        )

    @staticmethod
    def activate_user_use_case():
        return ActivateUserUseCase(
            user_repo=Container.user_repository(),
            token_generator=Container.token_generator(),
        )

    @staticmethod
    def location_repository():
        return DjangoLocationRepository()

    @staticmethod
    def get_location_options_use_case():
        return GetLocationOptionsUseCase(repo=Container.location_repository())

    @staticmethod
    def update_user_use_case():
        return UpdateUserUseCase(
            user_repo=Container.user_repository(),
            permission_service=Container.permission_service(),
        )
