---
description: Activa el modo BUILD (implementación con modificación de archivos).
---

1. **Activación:**
   - Solo lo activa el usuario; un agente no puede activarlo por sí mismo.
   - Confirmar que se ha activado el modo **BUILD** y que las herramientas de edición y ejecución están habilitadas.
   - Si se viene de `/brainstorming`, ejecutar antes `/brainstormingend` para consolidar las notas.

2. **Rol del agente Build:**
   - Implementar código, modificar archivos y ejecutar comandos.
   - Seguir `AGENTS.md` y `Project_Architecture.md`.
   - **No inventar funcionalidad**: migrar o exportar la funcionalidad exacta del original.

3. **Verificación:**
   - Tras cada cambio significativo, ejecutar build/tests.
   - Esperar la conformidad del usuario antes de pasar al siguiente punto.

4. **Cierre:**
   - Preguntar si desea ejecutar `/updateproject` para sincronizar el conocimiento.
