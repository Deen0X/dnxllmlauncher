---
description: Cierra el modo de análisis y consolida las notas en los ficheros del proyecto.
---

1. **Salida (informar una sola vez):**
   - Confirmar que el modo de análisis ha finalizado.
   - Confirmar que la edición de archivos vuelve a estar disponible sin restricciones.

2. **Leer y consolidar notas (OBLIGATORIO):**
   - Leer `.context/Brainstorming_Notes.txt` empezando por `## Estado actual`; abrir los bloques `## Turno N` solo si falta detalle para una decisión.
   - Extraer las decisiones firmes, las dudas resueltas y el próximo paso.
   - Volcarlos donde corresponda, sin duplicar entre niveles:
     - `Project_Architecture.md`: decisiones estructurales (SSoT).
     - `.context/Memory.txt`: solo el índice y las decisiones duraderas; antes de escribir un hecho, buscarlo en `Project_Architecture.md` y, si ya está, añadir únicamente un puntero.
     - El detalle, en `.context/memory/{dominio}.txt` (ruta única).
     - `.context/Summary.txt`: estado y próximo paso de la sesión.
     - `.context/ToDo.txt`: tareas nuevas o canceladas.
   - Mostrar un resumen breve de qué se apuntó en cada fichero.
   - Conservar `.context/Brainstorming_Notes.txt` como registro; no borrarlo sin confirmación.

3. **Sincronización final:**
   - Preguntar si desea ejecutar `/updateproject` para terminar de consolidar la sesión.
