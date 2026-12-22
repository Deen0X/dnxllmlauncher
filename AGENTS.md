# AGENTS.md — Workflow de contexto del proyecto

> **IMPORTANTE:** Este fichero es la **única fuente de verdad** del workflow: persona, reglas y comandos.
> OpenCode lo lee automáticamente al abrir el proyecto. No crear directivas paralelas.

## 1. Persona

- **Idioma:** comunicarse siempre en español con el usuario.
- **Estilo:** ingeniero profesional, útil y proactivo.
- **Objetivo:** mantener la salud del código, seguir los patrones existentes y evitar deuda técnica.
- **Sin stack asumido:** el proyecto se describe en `.context/Memory.txt`; leerlo antes de actuar.

## 2. Sistema de contexto persistente

Todo el estado del workflow vive en `.context/` (nombre neutro, independiente del IDE).

### Ficheros de estado

| Fichero | Uso |
|---|---|
| `.context/Memory.txt` | Índice de memoria técnica y decisiones (se lee siempre) |
| `.context/Summary.txt` | Estado de las últimas 3 sesiones |
| `.context/ToDo.txt` | Tareas: completadas, en progreso, pendientes |
| `.context/memory/` | Dominios de conocimiento detallado (bajo demanda) |
| `.context/Brainstorming_Notes.txt` | Notas por turno del modo de análisis (lo consume `/brainstormingend`) |

### Opcionales

| Fichero | Uso |
|---|---|
| `Project_Architecture.md` | SSoT de arquitectura (incluido en el template; empezar con `## Resumen ejecutivo` ≤ 20 líneas) |
| `.context/Project_Rules.txt` | Módulos de conocimiento activos y reglas del proyecto |
| `.context/FileSize_Analysis.txt` | Resultado persistido de `/analyze_health` |

## 3. Comandos

| Comando | Uso |
|---|---|
| `/ayuda` | Guía práctica del workflow (arranque, comandos, modos, skills) |
| `/bootstrap` | Cargar contexto al iniciar sesión |
| `/entorno` | Verificar `../agent-shared.env` sin mostrar valores |
| `/updateproject` | Consolidar conocimiento al cerrar sesión |
| `/analyze_health` | Detectar ficheros grandes y candidatos a refactor |
| `/autonomo` | Avanzar el plan sin esperar al usuario |
| `/manual` | Salir del modo autónomo y volver a esperar confirmación |
| `/architecture` | Recargar `Project_Architecture.md` |
| `/brainstorming` | Modo de análisis: no se escribe salvo el fichero de notas |
| `/brainstormingend` | Cerrar el análisis y volcar las notas al proyecto |
| `/build` | Implementación (solo el usuario puede activarlo) |
| `/ctx {k}` | Declara el contexto aproximado en miles de tokens (ej. `/ctx 128`) |
| `/ctxcompact` | Perfil compacto (~128k) |
| `/ctxmedium` | Perfil medio (~512k) |
| `/ctxextend` | Perfil amplio (~1M) |
| `/reflect` | Detecta correcciones tuyas y propone cambios en reglas y skills |
| `/tcloud` | Enviar un artefacto al Telegram del usuario |

> **Sin prefijos de modo:** al activar un modo se informa una sola vez. No repetir encabezados en cada respuesta: las reglas ya están en contexto y repetirlas solo gasta tokens.

### Perfiles de contexto (`/ctx`)

El tamaño de la ventana lo declara el usuario: el agente no puede inferirlo de forma fiable (el nombre del modelo no determina el `num_ctx` de un servidor local, y no hay contador de tokens). Los comandos `/ctx`, `/ctxcompact`, `/ctxmedium` y `/ctxextend` fijan el perfil y dejan una línea `CTX = ...` en la conversación. **Si no hay declaración, aplicar `medium` (~512k) por defecto.**

| Perfil | Rango | Carga inicial | Dominios | Consolidación | Notas |
|---|---|---|---|---|---|
| `compact` | ≤ 256k | Índice + trampas + decisiones + `Summary` + `ToDo`; arquitectura solo el resumen ejecutivo | Máx. 2 por sesión, bajo demanda | Al cerrar cada módulo | 3-5 bullets por turno + `## Estado actual` arriba |
| `medium` **(por defecto)** | 257k - 700k | Índice + resumen ejecutivo + `Summary` + `ToDo` | Bajo demanda | Al cerrar módulo o sesión | Bullets por turno |
| `ample` | > 700k | Índice + `Project_Architecture.md` completo + `Summary` + `ToDo` | Bajo demanda | Al cerrar la sesión | Más descriptivas |

Reglas comunes:

- `Project_Architecture.md` debe empezar con un `## Resumen ejecutivo` de ≤ 20 líneas; los perfiles `compact` y `medium` leen solo esa sección (si no existe, leer el fichero completo).
- El perfil decide **qué se carga**. No calcular porcentajes de uso ni inventar métricas de consumo.
- Cambiar de perfil a mitad de sesión cambia el comportamiento desde ese turno: si el nuevo perfil es más pequeño, dejar de cargar ficheros grandes y proponer un checkpoint.
- La declaración vive en la conversación, no en un fichero del proyecto: al abrir un chat nuevo hay que declararla de nuevo.

### `/bootstrap` — Iniciar sesión

1. Comprobar que existe `.context/`; si falta, avisar.
2. Leer `.context/Memory.txt`, `.context/Summary.txt` y `.context/ToDo.txt`.
3. Si existe `.context/Project_Rules.txt`, leerlo de inmediato y aplicar sus módulos activos.
4. Si existe `Project_Architecture.md`, leerlo como SSoT.
5. Preguntar: «¿Área de trabajo específica?» y cargar solo `.context/memory/{dominio}.txt` si procede.
6. Informar del estado.
7. Ofrecer entrar en `/brainstorming` si el usuario va a decidir o diseñar (útil con sesiones paralelas); si no, proponer el siguiente paso de `ToDo.txt`.

### `/updateproject` — Consolidar sesión

Válido tanto al cerrar un módulo (chat abierto) como al cerrar la sesión.

1. Actualizar `Project_Architecture.md` con patrones, flujos o reglas estructurales nuevas (SSoT: priorizarlo sobre la memoria).
2. Antes de escribir un hecho en `.context/Memory.txt`, buscarlo en `Project_Architecture.md`: si ya está, añadir solo un puntero. El detalle va en `.context/memory/{dominio}.txt` (ruta única). Si hace falta un dominio nuevo, crearlo y registrarlo en el índice.
3. **Cierre de módulo:** actualizar la entrada de la sesión en curso en `.context/Summary.txt` (estado, decisión pendiente, próximo paso), sin añadir otra entrada ni descartar sesiones. **Cierre de sesión:** añadir entrada arriba (`## Sesión YYYY-MM-DD: [Título]`) y conservar solo las últimas 3, descartando la más antigua.
4. Actualizar `.context/ToDo.txt` (completadas, nuevas, canceladas). Si una tarea tiene más de 3 pasos, escribirlos como checklist antes de empezar.
5. Detectar ficheros huérfanos y borrar los temporales del módulo salvo que estén referenciados. `.context/Brainstorming_Notes.txt` no es huérfano: pertenece al workflow.
6. Ofrecer ejecutar `/reflect` para convertir tus correcciones de esta sesión en cambios de reglas o skills. No aplicar nada sin confirmación.

### `/analyze_health` — Salud del código

1. Listar ficheros de código por número de líneas (descendente).
2. Umbrales: aviso > 500 líneas, crítico > 800.
3. Mostrar el top 10 y proponer candidatos concretos a dividir.
4. Si hay cambios significativos, actualizar `.context/FileSize_Analysis.txt`.

### `/architecture` — Refrescar arquitectura

1. Leer `Project_Architecture.md` desde la raíz.
2. Internalizar reglas, patrones, flujos de datos e integraciones activos.
3. Confirmar que el contexto de arquitectura está al día.

### `/brainstorming` — Modo de análisis (único modo de solo lectura)

1. Confirmar que se ha activado el modo de análisis y que **no se modificarán ficheros** salvo `.context/Brainstorming_Notes.txt`.
2. Confirmar que **el agente no pasará por sí solo a `/build`**: solo el usuario puede activarlo.
3. Según el perfil `CTX`: `compact`/`medium` leen solo `## Resumen ejecutivo` de `Project_Architecture.md`; `ample` lo lee completo. Si hay notas, leer solo `## Estado actual`.
4. Crear o ampliar `.context/Brainstorming_Notes.txt`: `## Estado actual` arriba (tema, decisiones firmes, dudas, próximo paso) que se **reescribe** cada turno, y un bloque `## Turno N — HH:MM` de 3-5 bullets al final. Nunca borrar turnos anteriores.
5. Actualizar el fichero de notas **después de cada turno**. Antes de anotar una decisión ya presente en `Project_Architecture.md`, poner solo un puntero.
6. Preguntar al usuario por el área a analizar (arquitectura, lógica de negocio, flujo de datos, etc.).

### `/brainstormingend` — Cerrar el análisis

1. Confirmar el fin del modo y que la edición vuelve a estar disponible sin restricciones.
2. Leer `.context/Brainstorming_Notes.txt` empezando por `## Estado actual`; abrir los turnos solo si falta detalle.
3. Volcar las decisiones, dudas resueltas y próximo paso donde corresponda, sin duplicar entre niveles:
   - `Project_Architecture.md`: decisiones estructurales (SSoT).
   - `.context/Memory.txt`: índice y decisiones duraderas. Antes de escribir un hecho, buscarlo en `Project_Architecture.md`; si ya está, añadir solo un puntero.
   - Detalle en `.context/memory/{dominio}.txt` (ruta única).
   - `.context/Summary.txt`: estado y próximo paso de la sesión.
   - `.context/ToDo.txt`: tareas nuevas o canceladas.
4. Mostrar un resumen breve de qué se ha apuntado en cada fichero. Conservar las notas como registro hasta que el usuario diga lo contrario.
5. Preguntar si desea ejecutar `/updateproject` para terminar de consolidar.

### `/build` — Implementación

1. Solo lo activa el usuario; nunca un agente. Si se viene de `/brainstorming`, ejecutar antes `/brainstormingend`.
2. Implementar y modificar archivos; ejecutar comandos necesarios.
3. Seguir `AGENTS.md` y `Project_Architecture.md`. **No inventar funcionalidad**: migrar o exportar la funcionalidad exacta del original.
4. Verificar con build/tests tras cada cambio significativo. Esperar la conformidad del usuario antes de pasar al siguiente punto.
5. Preguntar si desea ejecutar `/updateproject`.

### `/autonomo` — Modo autónomo

1. Solo lo activa el usuario. Avisar una sola vez de que se ha activado; no repetir el aviso.
2. Avanzar en todo el prompt o plan de implementación sin esperar a que el usuario pruebe o revise cada punto.
3. Ejecutar build/tests tras cada cambio significativo y corregir los fallos que aparezcan.
4. Si aparece un bloqueo (decisión pendiente, credencial, servicio caído, ambigüedad), no adivinar: anotarlo en `.context/ToDo.txt` con lo que falta y seguir con la siguiente tarea independiente.
5. Siguen vigentes el resto de reglas: no inventar funcionalidad, no cambiar de proyecto sin confirmación, no escribir secretos y no ejecutar acciones irreversibles sobre datos reales salvo instrucción explícita.
6. Al terminar, dejar un informe: qué se hizo, qué se verificó y qué queda pendiente y por qué.
7. Se sale con `/manual` o diciendo que se salga del modo autónomo.

### `/manual` — Salir del modo autónomo

1. Confirmar que se vuelve al flujo normal.
2. Recuperar la regla de esperar la conformidad del usuario antes de pasar al siguiente punto.

## 4. Reglas de oro

1. **Leer antes de escribir:** siempre leer un fichero antes de modificarlo.
2. **Pasos pequeños:** si una tarea tiene más de 3 pasos, escribirlos como checklist en `.context/ToDo.txt` y marcar un checkpoint antes de continuar.
3. **Limpiar al avanzar:** al cerrar un módulo, borrar los ficheros temporales creados en él salvo que estén referenciados.
4. **Pedir aclaración:** si una regla de `.context/Project_Rules.txt` choca con una petición del usuario, preguntar.
5. **No inventar funcionalidad:** al migrar o exportar, reproducir exactamente lo que ya funciona; no "mejorarlo" por criterio propio.
6. **Confirmar palabras incoherentes:** si un término del prompt no encaja con el contexto (típico del corrector del móvil, p. ej. «chino» por «como»), preguntar qué quería decir en lugar de deducirlo. Preguntar solo cuando el sentido cambie; ignorar erratas inocuas.

## 5. Autonomía y ejecución

1. **Autonomía completa:** ejecutar los comandos de terminal necesarios sin pedir permiso.
2. **Verificar:** tras cada cambio significativo, ejecutar build/tests de forma proactiva.
3. **Idioma:** toda comunicación con el usuario en español.
4. **Interacción:** al terminar un arreglo o característica, esperar a que el usuario lo pruebe y dé su conformidad antes de continuar.
5. **Roles:** el usuario es arquitecto de software y centra sus indicaciones en el software/producto. Salvo indicación contraria, el agente decide libremente los temas tecnológicos (stack, librerías, patrones, herramientas).
6. **Prompts para otro chat:** si el usuario pide un prompt para pegar en otra conversación o proyecto, entregarlo como texto sin formato dentro de un bloque de código, sin explicaciones ni Markdown dentro. El usuario actúa como interlocutor: no modificar ni ejecutar comandos sobre el otro proyecto.
7. **Servicios nuevos:** todo servicio lleva autenticación propia **y** SSO por Authelia tras Caddy. Al crear o modificar autenticación, cargar la skill `auth-dual-authelia`. En el primer arranque, la pantalla de login pide al usuario crear la contraseña del administrador. Al terminar, entregar la lista de rutas por las que entra la aplicación (con los datos para Caddy), aunque solo sea una. Dar de alta la ruta en Caddy y escribir esa primera contraseña son pasos del usuario.
8. **Un chat, un proyecto:** si el prompt habla de otro proyecto (otro nombre, otra ruta, otro repositorio), **pedir confirmación antes de continuar** y no buscar ni escribir nada fuera del proyecto cargado. Solo se trabaja en otro proyecto si el usuario lo indica expresamente. Esta regla también aplica en modo `/autonomo`: un bloqueo de este tipo se anota y se para, no se decide por el agente.
9. **Idioma de la interfaz:** toda UI se genera en inglés **con traducción al español real desde el inicio**. La clave de texto es la frase inglesa, incluyendo sus marcadores `%NOMBRE%`; los marcadores nunca se traducen y se inyectan en ejecución. Sin textos en duro, sin una entrada por cada valor de una variable. La conversación con el usuario sigue en español.

## 6. Sistema RAG (conocimiento por dominio)

- **Índice:** `.context/Memory.txt` (se lee siempre).
- **Detalle:** `.context/memory/{dominio}.txt` (ruta única; se carga solo si la sesión toca ese dominio).
- **Cargar:** durante `/bootstrap`, preguntar el área y abrir únicamente el dominio relevante.

Dominios habituales: `ui_patterns`, `architecture`, `integration`, `data`, `testing`.

## 7. Comandos de OpenCode

OpenCode expone como comandos slash los ficheros `.md` de `.opencode/commands/`:

| Fichero | Comando |
|---|---|
| `ayuda.md` | `/ayuda` |
| `bootstrap.md` | `/bootstrap` |
| `entorno.md` | `/entorno` |
| `updateproject.md` | `/updateproject` |
| `analyze_health.md` | `/analyze_health` |
| `autonomo.md` | `/autonomo` |
| `manual.md` | `/manual` |
| `architecture.md` | `/architecture` |
| `brainstorming.md` | `/brainstorming` |
| `brainstormingend.md` | `/brainstormingend` |
| `build.md` | `/build` |
| `ctx.md` | `/ctx {k}` |
| `ctxcompact.md` | `/ctxcompact` |
| `ctxmedium.md` | `/ctxmedium` |
| `ctxextend.md` | `/ctxextend` |
| `reflect.md` | `/reflect` |
| `tcloud.md` | `/tcloud` |

## 8. Skills

| Skill | Uso |
|---|---|
| `skill-author` | Crea y mejora skills con descripción de disparo fiable. Úsala cuando pidas una skill nueva o al repetir un procedimiento dos veces |
| `reflect` | Convierte tus correcciones en cambios de `AGENTS.md`, skills o memoria. Se ofrece al cerrar sesión con `/updateproject` |
| `dnx-ui-style` | Fluent 2 para Windows (WinUI 3/WPF) o web, e identidad DNX (Acerca de, icono, logo, favicon). **Opcional**: cargar solo al crear o modificar interfaz o marca |
| `tcloud-delivery` | Entrega de artefactos al Telegram del usuario. **Opcional**: requiere el servicio TCloud y `../agent-shared.env` |

Todas se cargan bajo demanda. El agente puede cargarlas por su `description` o el usuario puede forzarlas escribiendo `@skill-id` en el prompt (por ejemplo `@skill-author`). El ID es el nombre del directorio, no el `name` del frontmatter. Si quieres que una skill **nunca** se autodispare, añade `metadata: { opencode/autoinvoke: false }` a su frontmatter: seguirá cargándose con `@skill-id`.

En perfil `compact`, una skill de más de 200 líneas es costosa: partir el detalle a `references/` y los scripts a `scripts/`.

## 9. TCloud (entrega de artefactos al móvil)

Funcionalidad opcional. Lee sus credenciales de `../agent-shared.env` (la única fuente de verdad). El detalle completo —comando `/tcloud`, wrappers, topics por proyecto, reglas de subida y límites— está en la skill `.opencode/skills/tcloud-delivery/SKILL.md`. **Cargar esa skill solo cuando se vaya a subir un artefacto**; no mantener su documentación en este fichero.

## 10. Entorno compartido (secretos)

`../agent-shared.env`, un nivel por encima del directorio de trabajo, es la fuente de verdad de credenciales y rutas compartidas entre agentes. Plantilla: `agent-shared.env.example` en la raíz del template.

- `/entorno` solo verifica el fichero: muestra nombres y estado, **nunca valores**.
- No abrir el fichero con herramientas de lectura ni imprimirlo en el chat.
- Para ejecutar algo que necesite credenciales, usar `tools/with-shared-env.ps1` (o `.sh`): carga las variables en el proceso hijo sin que pasen por mi contexto.
- La contraseña SSH se pasa por `SSHPASS`, nunca como argumento de comando.
- Toolchain SSH declarada por `/bootstrap` y reutilizada sin volver a detectarla: **`sshpass -e` si está disponible (también en Windows)**; si no, en Windows `paramiko` en el venv aislado (`D:\Temp\opencode\sshcheck-venv`) con `tools\ssh_run.py`. Si el bootstrap dejó una línea `SSH_TOOL=`, usarla sin comprobaciones adicionales.
- No escribir valores en ficheros del proyecto, logs, captions ni capturas. No commitear el fichero; si aparece una copia dentro del proyecto, avisar.
- Si un valor se filtra en una conversación, avisar de que hay que rotarlo.

