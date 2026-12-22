---
description: Muestra la guía práctica del workflow: arranque, comandos, perfiles de contexto, modos y skills.
---

Mostrar al usuario una guía práctica de este workflow, en español.

1. **Fuente de verdad:** leer `AGENTS.md` y `README.md`. No inventar comandos, rutas ni reglas que no estén en esos ficheros.

2. **Contenido de la guía:**
   - **Para qué sirve** y secuencia de arranque: `/bootstrap` → declarar contexto con `/ctx*` → elegir modo.
   - **Comandos**: tabla con todos los comandos de `AGENTS.md` y una frase de uso cada uno.
   - **Perfiles de contexto**: `compact` (≤256k), `medium` (defecto, ~512k) y `ample` (>700k); recordar que se pueden cambiar a mitad de sesión y que el perfil decide qué se carga, no mide consumo.
   - **Modos**: `/brainstorming` (solo lectura salvo notas) → `/brainstormingend` (consolida) → `/build` (solo lo activa el usuario). El agente no pasa solo a `/build`.
   - **Memoria**: qué contienen `.context/Memory.txt`, `.context/Summary.txt`, `.context/ToDo.txt`, `.context/Brainstorming_Notes.txt` y `Project_Architecture.md`, y que son conducto entre chats, no documentación para el usuario.
   - **Skills**: cómo cargarlas escribiendo `@skill-id` en el prompt (`skill-author`, `reflect`, `dnx-ui-style`, `tcloud-delivery`).
   - **Reglas útiles**: confirmar palabras incoherentes del corrector del móvil; el usuario es arquitecto de producto y el agente decide la tecnología salvo indicación; los prompts para otro chat se entregan como texto sin formato en un bloque de código.

3. **Formato:** breve, máximo una pantalla y media. No volcar el contenido de los ficheros, solo resumirlo. Agrupar con encabezados y una tabla de comandos.

4. **Cierre:** preguntar al usuario qué quiere hacer ahora.
