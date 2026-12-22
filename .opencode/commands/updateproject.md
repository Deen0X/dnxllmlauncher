---
description: Consolida el conocimiento de un módulo o de la sesión en el contexto persistente.
---

**Cuándo ejecutarlo:** al cerrar un módulo (el chat sigue abierto) o al cerrar la sesión.

1. **Arquitectura (SSoT):**
   - Si hay patrones nuevos, flujos críticos o reglas de sistema, actualizar `Project_Architecture.md`.
   - Priorizarlo sobre la memoria para conocimiento estructural.

2. **Memoria (RAG):**
   - Antes de escribir un hecho en `.context/Memory.txt`, buscarlo en `Project_Architecture.md`: si ya está, añadir solo un puntero; si no, escribirlo en el índice.
   - Identificar el dominio: `ui_patterns`, `architecture`, `integration`, `data`, `testing`.
   - Actualizar el detalle en `.context/memory/{dominio}.txt` (ruta única). Si el dominio o las palabras clave son nuevas, registrarlo en el índice.

3. **Estado:**
   - **Cierre de módulo:** actualizar la entrada de la sesión en curso en `.context/Summary.txt` (estado, decisión pendiente, próximo paso). No añadir otra entrada ni descartar sesiones todavía.
   - **Cierre de sesión:** añadir una entrada nueva arriba (`## Sesión YYYY-MM-DD: [Título]`) y conservar solo las últimas 3, descartando la más antigua.

4. **Tareas:**
   - Actualizar `.context/ToDo.txt` (completadas, nuevas, canceladas). Si una tarea tiene más de 3 pasos, escribirlos como checklist antes de empezar.

5. **Huérfanos:**
   - Detectar ficheros nuevos no referenciados y avisar al usuario. Al terminar el módulo, borrar los temporales creados en él salvo que estén referenciados.
   - Ignorar `.context/Brainstorming_Notes.txt`: pertenece al workflow.

6. **Reflect (opcional):**
   - Ofrecer ejecutar `/reflect` para detectar correcciones del usuario en esta sesión y proponer cambios en `AGENTS.md`, skills o `.context/`.
   - No aplicar ningún cambio sin confirmación.
