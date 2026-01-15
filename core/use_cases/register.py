import uuid
from core.domain.entities import User
from core.interfaces.repositories import UserRepository
from core.interfaces.services import PasswordHasher
from core.use_cases.exceptions import UserAlreadyExistsError


class RegisterUserUseCase:
    def __init__(self, user_repo: UserRepository, hasher: PasswordHasher):
        self.user_repo = user_repo
        self.hasher = hasher

    def execute(self, email: str, password: str) -> User:
        # Verificar si el usuario ya existe
        if self.user_repo.get_by_email(email):
            raise UserAlreadyExistsError("User with this email already exists.")
        
        # Hashear password
        hashed_password = self.hasher.hash_password(password)

        #Crear entidad (Aquí se validan reglas de dominio como formato de email)
        # Generamos un ID temporal, el repo podría asignar el final si es autoincremental, 
        # pero usando UUID es buena práctica generarlo aquí.
        new_user = User(
            id=uuid.uuid4(), 
            email=email, 
            password=hashed_password
        )

        # 4. Persistir
        saved_user = self.user_repo.save(new_user)

        return saved_user
