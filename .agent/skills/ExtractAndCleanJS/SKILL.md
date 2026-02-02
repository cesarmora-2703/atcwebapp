---
name: "ExtractAndCleanJS"
description: "Identifica bloques de script en templates y los exporta a archivos .js independientes."
---

# ExtractAndCleanJS

Identifica bloques de script en templates y los exporta a archivos .js independientes.

## Actions
1. Crear archivo en `static/js/features/{{template_name}}.js`.
2. Inyectar etiqueta `<script src='...'>` en el bloque de scripts del template.

## Rules
- Prohibido el uso de etiquetas `<script>` con lógica dentro de archivos `.html`.
- Mover automáticamente cualquier JS a `static/js/features/` y enlazarlo mediante `{% static %}`.
