# Template Workflow IA (OpenCode)

Sistema de contexto persistente para trabajar con IA en cualquier proyecto.
Objetivo: que un chat nuevo tenga contexto sin re-analizar el código ni gastar tokens.

## Uso

1. Copia el contenido de esta carpeta a la raíz del nuevo proyecto.
2. Abre el proyecto en OpenCode: lee `AGENTS.md` automáticamente. Ejecuta `/ayuda` para ver la guía.
3. Ejecuta `/bootstrap`.
4. Si usas un modelo local, declara el contexto con `/ctxcompact`, `/ctxmedium`, `/ctxextend` o `/ctx 128`. Sin declaracion se asume ~512k (perfil `medium`).
5. Rellena la **sección 1 de `.context/Memory.txt`** (contexto del proyecto).
6. Para analizar sin escribir: `/brainstorming` (toma notas por turno) y `/brainstormingend` para volcarlas al proyecto.
7. Para implementar: `/build` (solo lo activa el usuario).
8. Al cerrar sesión, ejecuta `/updateproject`.

## Estructura

```
AGENTS.md                     Unica fuente de verdad: persona, reglas y comandos
Project_Architecture.md       SSoT (empezar con resumen ejecutivo <=20 lineas)
agent-shared.env.example      Plantilla de secretos compartidos (copiar al padre)
.context/
  Memory.txt                  INDICE de contexto (se lee siempre) <- rellenar
  Summary.txt                 Estado de las ultimas 3 sesiones
  ToDo.txt                    Tareas
  Brainstorming_Notes.txt     Estado actual + notas por turno (se crean con /brainstorming)
  memory/*.txt                Dominios RAG (bajo demanda)
  Project_Rules.txt           Reglas activas (opcional)
  FileSize_Analysis.txt       Resultado de /analyze_health (opcional)
.opencode/
  .gitignore
  commands/*.md               Comandos slash OpenCode (17)
  skills/skill-author/        Creador de skills (bajo demanda)
  skills/auth-dual-authelia/  Login propio + SSO por Authelia (bajo demanda)
  skills/reflect/             Correcciones -> reglas/skills (bajo demanda)
  skills/dnx-ui-style/        Fluent 2: WinUI 3 / web (bajo demanda)
  skills/tcloud-delivery/     Skill de entrega al movil (opcional)

resources/
  DNX.Projects_Brand.png      Imagen del "Acerca de" (1200x1200)
  DNX.Project_Icon_Template.png Plantilla de icono: mitad derecha transparente

tools/
  tcloud_upload.py            Cliente de subida TCloud (streaming 1 MB)
  upload-file.ps1             Wrapper Windows
  upload-file.sh              Wrapper macOS/Linux
  check-shared-env.ps1/.sh    Verifica variables sin imprimir valores
  with-shared-env.ps1/.sh     Ejecuta comandos con las variables cargadas
  ssh_run.py                  Comando remoto SSH con paramiko (Windows)
  ssh-setup.ps1               Instala paramiko en venv aislado (Windows)

```

## Comandos

| Comando | Descripcion |
|---|---|
| `/ayuda` | Guia practica del workflow (arranque, comandos, modos y skills) |
| `/bootstrap` | Carga contexto inicial de la sesion |
| `/entorno` | Verifica `../agent-shared.env` sin mostrar valores |
| `/updateproject` | Persiste conocimiento al cerrar sesion |
| `/analyze_health` | Detecta ficheros grandes / refactor |
| `/autonomo` | Avanza el plan sin esperar al usuario |
| `/manual` | Sale del modo autonomo y vuelve a esperar confirmacion |
| `/architecture` | Recarga `Project_Architecture.md` |
| `/brainstorming` | Modo analisis: no escribe salvo `.context/Brainstorming_Notes.txt` (notas por turno) |
| `/brainstormingend` | Cierra el analisis y consolida las notas en el proyecto |
| `/build` | Implementacion (solo lo activa el usuario) |
| `/ctx {k}` | Declara el contexto aproximado en miles de tokens (ej. `/ctx 128`) |
| `/ctxcompact` | Perfil compacto (~128k) |
| `/ctxmedium` | Perfil medio (~512k) |
| `/ctxextend` | Perfil amplio (~1M) |
| `/reflect` | Detecta correcciones y propone cambios en reglas y skills |
| `/tcloud` | Sube un artefacto al Telegram del usuario (TCloud) |

## Filosofia de memoria

- `.context/Memory.txt` = indice corto y estable. Se lee siempre, debe caber en la cabeza.
- `.context/Summary.txt` = estado reciente (3 sesiones max; se descarta la mas antigua).
- `.context/memory/{dominio}.txt` = detalle profundo, se carga SOLO si la sesion lo toca.
- `/updateproject` sirve tambien a mitad de sesion: consolida un modulo sin cerrar el chat.
- `Project_Architecture.md` = SSoT de arquitectura, opcional pero recomendado.
- Nunca duplicar informacion entre niveles: el indice apunta, el dominio detalla.

## Flujo recomendado

```
/bootstrap -> /ctx* -> /brainstorming -> /brainstormingend -> /build -> /updateproject
              (perfil)  (notas por turno)   (volcado)            (usuario)

* Solo si usas modelo local; sin declarar se asume ~512k (`medium`). Se puede cambiar a mitad de sesion.
```

`/brainstorming` es el unico modo de solo lectura. El agente no puede pasar a `/build` por su cuenta.

Un chat trabaja siempre en su proyecto: si el prompt habla de otro, el agente pide confirmacion antes de continuar (tambien en `/autonomo`). `/autonomo` avanza el plan sin esperar al usuario; `/manual` devuelve el flujo normal.

## Entorno compartido (secretos)

Copia `agent-shared.env.example` al directorio padre del proyecto como `agent-shared.env` y rellénalo. Solo `/entorno` lo toca, y solo para verificar: muestra nombres y estado, nunca valores. Las operaciones que necesiten credenciales se ejecutan con `tools/with-shared-env.ps1 -- <comando>` (o la versión `.sh`), de modo que los secretos nunca entran en el chat ni en el contexto del agente. La contraseña SSH va por `SSHPASS`, nunca como argumento.

El fichero vive fuera del proyecto y no se commitea. Si aparece una copia dentro, avisar; si un valor se filtra en un chat, rotarlo. `/tcloud` lee también este fichero: no hay configuración de TCloud dentro del proyecto.

## Skills incluidas (bajo demanda)

- `skill-author`: crea y mejora skills con una descripcion de disparo fiable. Se usa cuando pides una skill nueva o cuando un procedimiento se repite dos veces.
- `auth-dual-authelia`: login propio de la app + SSO por Authelia. Entrega las rutas de entrada para Caddy; el usuario da de alta la ruta y escribe la contraseña del admin en el primer arranque.
- `reflect`: revisa la sesion buscando tus correcciones y propone cambios en `AGENTS.md`, skills o memoria. Se ofrece al ejecutar `/updateproject`; no aplica nada sin confirmacion.
- `dnx-ui-style`: Fluent 2 para Windows (WinUI 3/WPF) y web. Carga siempre `tokens.md` e `i18n.md` (UI en inglés + español, claves con `%TOKEN%`); según caso, `winui3.md`/`web.md`, `instance-identity.md`, `branding.md`; Kitt/LED solo si se piden.
- `tcloud-delivery`: entrega de artefactos al movil del usuario subiendolos a su canal de Telegram. Requiere servicio TCloud y `../agent-shared.env`.

## Entrega de artefactos (TCloud)

Via para enviar builds al Telegram del usuario y probarlos en el movil sin escritorio remoto:

- Skill: `.opencode/skills/tcloud-delivery/`
- Scripts: `tools/tcloud_upload.py` (streaming 1 MB), `tools/upload-file.ps1`
  (Windows) y `tools/upload-file.sh` (macOS/Linux)
- Comando: `/tcloud`

Configura `../agent-shared.env` (plantilla: `agent-shared.env.example`) con URL, token y canal.
El nombre del proyecto para el caption y el topic se toma del directorio, no de una variable.
El fichero compartido esta fuera del proyecto: **no se commitea**.

```powershell
.\tools\upload-file.ps1 -File app\build\outputs\apk\debug\app-debug.apk -Notes "resumen"
```

Por defecto, cada build que el usuario vaya a probar se sube al generarlo y se
informa de `msg_id` y enlace. Si el servicio no responde, el agente avisa y espera.
