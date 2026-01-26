import uuid
from typing import Optional
from core.domain.entities import User
from core.domain.value_objects import UserRole, UserProfile
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher, EmailService, TokenGenerator
from core.use_cases.exceptions import UserAlreadyExistsError


class RegisterUserUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        hasher: PasswordHasher,
        email_service: EmailService,
        token_generator: TokenGenerator,
    ):
        self.user_repo = user_repo
        self.hasher = hasher
        self.email_service = email_service
        self.token_generator = token_generator

    def execute(
        self,
        email: str,
        password: str,
        role: UserRole = UserRole.CUSTOMER,
        profile_data: Optional[dict] = None,
        allow_staff_roles: bool = False,
    ) -> User:
        # Validación: Solo permitir CUSTOMER en registro público
        if not allow_staff_roles and role != UserRole.CUSTOMER:
            from core.use_cases.exceptions import UnauthorizedRoleError

            raise UnauthorizedRoleError(
                "Public registration only allows CUSTOMER role. "
                "Staff members must be registered through admin interface."
            )

        # Verificar si el usuario ya existe
        if self.user_repo.get_by_email(email):
            raise UserAlreadyExistsError("User with this email already exists.")

        # Hashear password
        hashed_password = self.hasher.hash_password(password)

        # Crear perfil de usuario
        if profile_data is None:
            profile_data = {}

        profile = UserProfile(
            position=profile_data.get("position", ""),
            language=profile_data.get("language", "es-CO"),
            timezone=profile_data.get("timezone", "America/Bogota"),
            notifications_enabled=profile_data.get("notifications_enabled", True),
            rh_grupo=profile_data.get("rh_grupo", "A+"),
            rh_tipo=profile_data.get("rh_tipo", "positivo"),
            phone=profile_data.get("phone", ""),
            contact_person=profile_data.get("contact_person", ""),
            phone_contact=profile_data.get("phone_contact", ""),
            email_contact=profile_data.get("email_contact"),
        )

        # Crear entidad (Aquí se validan reglas de dominio como formato de email)
        new_user = User(
            id=uuid.uuid4(),
            email=email,
            password=hashed_password,
            role=role,
            profile=profile,
            is_active=True,  # Accounts are active by default
            # 5. (Optional) Send activation email if needed in future
            # activation_token = self.token_generator.generate_token(saved_user)
            # self.email_service.send_activation_email(saved_user.email, activation_token)
        )

        # 4. Persistir
        saved_user = self.user_repo.save(new_user)

        # 5. Send activation email
        activation_token = self.token_generator.generate_token(saved_user)
        self.email_service.send_activation_email(saved_user.email, activation_token)

        return saved_user
