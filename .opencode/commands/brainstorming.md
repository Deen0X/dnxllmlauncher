---
description: Modo de análisis sin modificar ficheros, salvo el registro compacto de notas por turno.
---

1. **Activación (informar una sola vez):**
   - Confirmar que se ha activado el modo de análisis (**BRAINSTORMING**).
   - Confirmar que **NO se modificarán ficheros** salvo `.context/Brainstorming_Notes.txt`.
   - Confirmar que **el agente no activará `/build` por su cuenta**: solo lo hace el usuario.
   - No repetir este encabezado en las respuestas posteriores.

2. **Carga de contexto según el perfil `CTX` activo:**
   - `compact` / `medium`: leer solo `## Resumen ejecutivo` de `Project_Architecture.md` (si no existe esa sección, leer el fichero completo).
   - `ample`: leer `Project_Architecture.md` completo.
   - Si existe `.context/Brainstorming_Notes.txt`, leer **solo** `## Estado actual`; abrir los turnos únicamente si falta detalle.

3. **Preparar el fichero de notas:**
   - Si no existe, crear `.context/Brainstorming_Notes.txt` con esta estructura:
     ```
     # Brainstorming — YYYY-MM-DD — [tema]

     ## Estado actual (se reescribe cada turno)
     - Tema / objetivo: ...
     - Decisiones firmes: ...
     - Dudas abiertas: ...
     - Próximo paso: ...

     ## Turno 1 — HH:MM
     - ...
     ```
   - Si existe, **añadir** un bloque `## Turno N — HH:MM` al final y **reescribir** `## Estado actual`. Nunca borrar turnos anteriores.

4. **Notas en cada turno (OBLIGATORIO):**
   - Escribir **3-5 bullets** por turno, sin prosa: planteamiento, aclaración, decisión, duda abierta, idea descartada con su motivo.
   - Reescribir `## Estado actual` con las decisiones firmes, las dudas que siguen abiertas y el próximo paso.
   - Antes de anotar una decisión que ya figure en `Project_Architecture.md`, poner solo un puntero en vez de copiarla.
   - No inventar: lo que no se ha acordado se anota como duda abierta.

5. **Enfoque:**
   - Preguntar al usuario por el área concreta (Arquitectura, Lógica de Negocio, Flujo de Datos, etc.).
   - Confirmar brevemente que el fichero de notas está listo.
