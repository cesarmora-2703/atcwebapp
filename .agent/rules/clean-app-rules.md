---
trigger: always_on
---

{
  "project_rules": [
    {
      "id": "PYTHON_STRONG_TYPING",
      "description": "Obligar el uso de Type Hints en todas las funciones y clases.",
      "enforcement": "Error si falta el retorno o el tipo en los argumentos. Prohibido 'Any'."
    },
    {
      "id": "CLEAN_ARCH_BOUNDARIES",
      "description": "Las entidades de dominio no pueden importar nada de infraestructura o modelos de Django.",
      "enforcement": "Sugerir abstracciones (Interfaces) si se detecta acoplamiento."
    },
    {
      "id": "JS_ISOLATION_POLICY",
      "description": "Prohibido el uso de etiquetas <script> con lógica dentro de archivos .html.",
      "enforcement": "Mover automáticamente cualquier JS a static/js/features/ y enlazarlo mediante {% static %}."
    },
    {
      "id": "TAILWIND_V4_STANDARDS",
      "description": "Uso exclusivo de sintaxis Tailwind v4 CSS-first.",
      "enforcement": "No permitir estilos inline 'style=' ni configuraciones de v3 antiguas."
    },
    {
      "id": "UV RUN",
      "description": "siempre usar uv run [comandos] para ejecutar comandos o rtests necesarios para hacer debuging o testing",
      "enforcement": "El uso de UV No olvida activar el entorno virtual apra hacer testing"
    },
    {
      "id": "UV RUN",
      "description": "Siempre pedir confirmación antes de ejecutar cualquier commando o aplicar cambios a un archivo preguntando Si/No",
      "enforcement": "Todo requiere autorizacion del usuario"
    }
  ]
}