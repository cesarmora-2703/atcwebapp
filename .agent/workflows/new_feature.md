---
description: "Crear Caso de Uso Completo"
---

# Crear Caso de Uso Completo

Este workflow guía la creación de una nueva funcionalidad siguiendo los principios de Clean Architecture y las reglas del proyecto.

## Pasos

1. **Crear Entidad**: Crear Entidad en `domain/entities.py` usando `@dataclass`.
   - **Requisito**: Python Strong Typing.
2. **Definir Interfaz**: Definir Interfaz del Repositorio en `domain/interfaces.py`.
   - **Requisito**: Abstracción pura.
3. **Implementar Modelo**: Implementar Modelo Django en `infrastructure/models.py` con `PostgresFields`.
   - **Requisito**: Django 6 compatibility.
4. **Generar Mapper**: Generar Mapper en `infrastructure/mappers.py`.
   - **Skill**: Use `GenerateMapper` skill.
5. **Crear API**: Crear ViewSet y Serializer (DTO) en `infrastructure/api/`.
   - **Requisito**: Django Rest Framework standards.
6. **Crear UI & JS**: Crear Template con Tailwind v4 y extraer JS.
   - **Skill**: Use `ExtractAndCleanJS` skill.
