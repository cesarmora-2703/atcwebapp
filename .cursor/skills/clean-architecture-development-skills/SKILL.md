---
name: clean-architecture-development-skills
description: Guides development following Clean Architecture principles in Django projects. Ensures code respects domain/infrastructure separation, proper use case patterns, DTO validation, and security best practices. Use when developing new features, reviewing code, or refactoring to maintain architectural integrity.
---

# Clean Architecture Development Skills

## Core Principles

This project follows Clean Architecture with strict layer separation:

- **Core layer** (`core/`): Framework-agnostic business logic. No Django imports allowed.
- **Infrastructure layer** (`infrastructure/`): Django-specific implementations (ORM, views, adapters).

## Layer Responsibilities

### Core Domain (`core/domain/`)

**Entities** (`entities.py`):
- Pure Python dataclasses with business rules
- Validation in `__post_init__` or domain methods
- Example: `User`, `Customer` entities

**Value Objects** (`value_objects.py`):
- Immutable types: `UserRole`, `IdType`, `LocationInfo`, `UserProfile`
- Use `Enum` or `dataclass` as appropriate

**Interfaces** (`core/interfaces/`):
- Abstract base classes defining contracts
- Repositories: `UserRepository`, `CustomerRepository`, `LocationRepository`
- Services: `PasswordHasher`, `EmailService`, `TokenGenerator`, `TokenService`, `PermissionService`

### Use Cases (`core/use_cases/`)

**Pattern**:
```python
class CreateCustomerUseCase:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def execute(self, data: dict) -> Customer:
        # Business logic only
        customer = Customer(...)
        return self.repo.save(customer)
```

**Rules**:
- One class per business action
- Dependencies injected via constructor
- Main method named `execute()`
- Operate on domain entities/value objects only
- Never import Django or ORM models

### DTOs (`core/dto/`)

**Pattern**:
```python
@dataclass
class CreateCustomerRequestDTO(BaseRequestDTO, ValidationMixin):
    user_id: str
    id_type: str
    # ... fields

    def validate(self) -> None:
        self.validate_uuid(self.user_id, "user_id")
        # ... other validations
```

**Rules**:
- Dataclasses for input/output
- Must have `validate()` method
- Raise `ValidationError` on failure
- No business logic beyond format validation

### Infrastructure (`infrastructure/`)

**Adapters** (`adapters.py`, `*/repository.py`):
- Implement core interfaces
- Map ORM ↔ Domain entities
- Example: `DjangoUserRepository` implements `UserRepository`

**Views** (`*/views.py`):
- Parse request → Build DTO → Validate → Call `Container.use_case()` → Map response
- No business logic in views

**Container** (`config/container.py`):
- Dependency injection factory
- Always use `Container.xxx()` to get instances
- Never instantiate directly: `Container.create_customer_use_case()`

## Data Flow Pattern

**API Endpoint Flow**:
1. View receives request
2. Build DTO from request data
3. Call `dto.validate()`
4. Get use case: `use_case = Container.create_customer_use_case()`
5. Execute: `result = use_case.execute(...)`
6. Map result to JSON response

**Example**:
```python
def post(self, request):
    data = json.loads(request.body)
    dto = CreateCustomerRequestDTO(**data)
    dto.validate()

    use_case = Container.create_customer_use_case()
    customer = use_case.execute(RequestToEntityMapper.create_customer_dto_to_dict(dto))

    return JsonResponse({"message": "Created", "id": str(customer.id)})
```

## Security Patterns

**Authentication**:
- JWT tokens in HttpOnly cookies
- `JWTAuthCookieMiddleware` handles token extraction
- Check `request.user.is_authenticated` in views

**Authorization**:
- Use `PermissionService`: `Container.permission_service().can_manage_customers(user_entity)`
- IDOR prevention: Pass `filter_by_user_id` to use cases when user is not staff

**Example**:
```python
user_entity = Container.user_repository().get_by_id(request.user.id)
if not Container.permission_service().can_manage_customers(user_entity):
    filter_by_user_id = request.user.id

customers = use_case.execute(filter_by_user_id=filter_by_user_id)
```

## Common Patterns

### Creating New Feature

1. **Domain**: Add entity/value object in `core/domain/`
2. **Interface**: Define repository/service interface in `core/interfaces/`
3. **Use Case**: Create use case in `core/use_cases/`
4. **DTO**: Create request/response DTOs in `core/dto/`
5. **Adapter**: Implement interface in `infrastructure/adapters.py` or `*/repository.py`
6. **View**: Create view using Container pattern
7. **Container**: Register factory methods in `Container` class

### Repository Pattern

**ORM → Entity mapping**:
```python
def _to_entity(self, orm_obj: ORMCustomer) -> Customer:
    return Customer(
        id=orm_obj.id,
        id_type=IdType(orm_obj.id_type),  # Enum conversion
        # ... map fields
    )
```

**Entity → ORM saving**:
```python
def save(self, customer: Customer) -> Customer:
    orm_obj, _ = ORMCustomer.objects.update_or_create(
        id=customer.id,
        defaults={...}  # Map entity fields to ORM
    )
    return customer  # Return domain entity
```

## Anti-Patterns to Avoid

❌ **Never**:
- Import Django in `core/` layer
- Call `Model.objects` from use cases
- Put business logic in views or ORM models
- Skip DTO validation
- Expose domain entities directly in JSON
- Instantiate classes directly: `SomeRepository()` (use Container)
- Duplicate authorization logic (use PermissionService)

✅ **Always**:
- Keep core framework-agnostic
- Use Container for dependencies
- Validate DTOs before use cases
- Map entities to DTOs for responses
- Use PermissionService for authorization checks
- Pass `filter_by_user_id` for IDOR prevention

## Testing Approach

**Unit tests** (`tests/core/use_cases/`):
- Test use cases with mocked repositories/services
- No Django required for core tests

**Integration tests**:
- Test views with Django test client
- Test repository implementations with test database

## Key Technologies

- **Python**: Dataclasses, type hints, ABC, Enums
- **Django**: ORM, views, middleware, auth system
- **SimpleJWT**: Token generation/validation
- **Security**: Rate limiting, CSRF, secure cookies, IDOR prevention

## Quick Reference

**Get use case**: `Container.create_customer_use_case()`
**Get repository**: `Container.user_repository()`
**Get service**: `Container.permission_service()`
**Validate DTO**: `dto.validate()` (raises `ValidationError`)
**Map DTO (request)**: `RequestToEntityMapper.create_customer_dto_to_dict(dto)` / `update_customer_dto_to_dict(dto)`
**Map entity (response)**: `EntityToDTOMapper.customer_to_response_dto(customer)` o serialización manual a dict
**Check permissions**: `Container.permission_service().can_manage_customers(user_entity)`

**Domain exceptions** (in views): `UserAlreadyExistsError`, `InvalidCredentialsError`, `UnauthorizedRoleError` from `core.use_cases.exceptions`; translate to 400/401/403 and generic messages where appropriate.
**Configuration app**: Country/Department/City CRUD uses classic Django CBVs and ORM directly; not use-case-based. Rest of project follows Container + use cases.
