# El usuario ya existe
class UserAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class UnauthorizedRoleError(Exception):
    pass


class UserNotFoundError(Exception):
    pass
