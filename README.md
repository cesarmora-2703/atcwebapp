CleanAPP
ESTRUCTURA DE DIRECTORIOS

cleanApp/
├── core/           # <--- LÓGICA PURA (Clean Architecture)
│   ├── domain/     # Entidades y Reglas de Negocio (Sin dependencias externas)
│   ├── use_cases/  # Casos de uso (Orquestación: Registro, Login)
│   └── interfaces/ # Puertos (Interfaces para Repositorios, Servicios de Email)
├── infrastructure/ # <--- IMPLEMENTACIÓN (Django)
│   ├── django_app/ # Configuración de Django (settings, wsgi)
│   ├── adapters/   # Implementación de Repositorios, Vistas, Serializadores
│   └── manage.py
├── tests/          # Tests (Unitarios para Core, Integración para Infra)
├── pyproject.toml  # Gestión con uv
└── README.md

PRUEBA DE DEPLOYMENT - Rama deployment 5/02/2026
Servidor de produccion local - simulacion de despliegue a la nube