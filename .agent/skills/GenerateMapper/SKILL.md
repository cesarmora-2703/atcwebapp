---
name: "GenerateMapper"
description: "Crea un mapper de datos entre el modelo de Django (Infra) y la Entidad (Dominio)."
---

# GenerateMapper

Crea un mapper de datos entre el modelo de Django (Infra) y la Entidad (Dominio).

## Inputs
- `DjangoModel`: The Django ORM model class.
- `DomainEntity`: The Domain entity class.

## Logic
Generar clase estática con métodos `to_entity()` y `to_model()` usando tipado fuerte.

## Example
```python
class UserMapper:
    @staticmethod
    def to_entity(model: ORMUser) -> User:
        ...

    @staticmethod
    def to_model(entity: User) -> ORMUser:
        ...
```
