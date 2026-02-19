# Especificación: Módulo de Diagnóstico Financiero

## 1. Contexto y Objetivo
Se requiere crear un nuevo módulo llamado "Diagnósticos Financieros" para una aplicación web existente en Django. La aplicación evalúa la salud financiera de los clientes basándose en sus ingresos, egresos, patrimonio y riesgo crediticio.

## 2. Reglas de Arquitectura (Arquitectura Limpia)
El proyecto utiliza Arquitectura Limpia (Clean Architecture) separando las reglas de negocio del framework:
* **Capa `core/`:** No tiene dependencias de Django. Contiene Entidades de Dominio (lógica y matemáticas), Casos de Uso (orquestación) e Interfaces (contratos para repositorios o servicios externos como PDF/Email).
* **Capa `infrastructure/`:** Contiene los detalles del framework (Django). Aquí viven los modelos ORM, los repositorios (adaptadores de base de datos), vistas, formularios, adaptadores de PDF y Email.
* **Comunicación:** Las vistas de Django solo deben llamar a los Casos de Uso. Los Casos de Uso interactúan con las Entidades y usan las interfaces de los repositorios.

## 3. Estructura de Datos y Matemáticas

### Entidad de Dominio (`core/domain/entities.py`)
Crear/Actualizar la entidad `FinancialDiagnostic` con los siguientes atributos:
* **Identificación:** `id` (UUID), `customer_id` (UUID), `period_year` (int), `period_month` (int).
* **Ingresos:** `salary`, `occasional_profit`, `business_income`, `investment_income`.
* **Egresos:** `obligations`, `debts`, `general_expenses`.
* **Ahorros y Patrimonio:** `savings`, `total_assets`, `total_liabilities`.
* **Riesgo Crediticio:** `credit_card_used_balance`, `credit_card_total_quota`.
* **Resultados:** `indicators` (Dict[str, float]).

**Fórmulas Matemáticas a implementar en la Entidad:**
1.  **Ingresos Totales:** Salario + Ganancia Ocasional + Negocios + Inversiones.
2.  **Egresos Totales:** Obligaciones + Deudas + Gastos Generales.
3.  **Superávit / Déficit:** Ingresos Totales - Egresos Totales.
4.  **Capital Libre:** (Ingresos Totales - Egresos Totales) + Ahorros.
5.  **Inversión Mínima:** Capital Libre * 0.20 (si Capital Libre > 0).
6.  **Inversión Máxima:** Capital Libre * 0.35 (si Capital Libre > 0).
7.  **Patrimonio Neto:** Total Activos - Total Pasivos.
8.  **Utilización de Crédito:** (Saldo Utilizado Tarjetas / Cupo Total Tarjetas) * 100.
9.  **Alerta de Riesgo Crediticio:** Si la Utilización de Crédito es > 55%, entonces "Riesgo Medio/Alto", de lo contrario "Riesgo Bajo/Óptimo".

### Modelos ORM (`infrastructure/apps/diagnostics/models.py`)
Crear `ORMFinancialDiagnostic` mapeando exactamente los atributos de la entidad, con relación ForeignKey a `ORMCustomer`. Añadir un campo `JSONField` llamado `calculated_indicators` para almacenar el diccionario de resultados.

## 4. Tareas a ejecutar por el Asistente (Cursor)

Por favor, actúa como un desarrollador experto en Python y Django bajo Clean Architecture y ejecuta las siguientes tareas paso a paso:

1.  **Paso 1:** Escribe el código completo de la entidad `FinancialDiagnostic` en `core/domain/entities.py` con el método `calculate_indicators()` implementando las fórmulas descritas.
2.  **Paso 2:** Escribe la interfaz del repositorio `core/interfaces/diagnostic_repository.py` y la interfaz del servicio PDF `core/interfaces/pdf_service.py`.
3.  **Paso 3:** Desarrolla el orquestador `GenerateDiagnosticUseCase` en `core/use_cases/diagnostics.py` que reciba los datos, calcule los indicadores, los guarde vía repositorio, genere el PDF y envíe el correo.
4.  **Paso 4:** Genera el modelo de Django `ORMFinancialDiagnostic` y el formulario de captura web `DiagnosticCaptureForm` en la capa de infraestructura.
5.  **Paso 5:** Crea el adaptador del repositorio `DjangoDiagnosticRepository` que convierta entre la entidad y el ORM.
6.  **Paso 6:** Crea la Vista de Django que muestre el formulario, procese el POST y llame al Caso de Uso.

Asegúrate de incluir comentarios claros y mantener un estricto tipado (Type Hints) en Python.