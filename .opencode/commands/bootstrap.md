---
description: Inicializa la sesión cargando el contexto persistente de .context/.
---

1. **Comprobar el contexto:**
   - Verificar que existe `.context/`. Si falta, avisar al usuario.
   - `AGENTS.md` ya está cargado automáticamente por OpenCode: no buscar directivas paralelas.

2. **Cargar la arquitectura (SSoT):**
   - Leer `Project_Architecture.md` si existe.

3. **Cargar el estado reciente:**
   - Leer `.context/Summary.txt` (últimas 3 sesiones).
   - Leer `.context/ToDo.txt`.

4. **Conocimiento por dominio (RAG):**
   - Leer `.context/Memory.txt` (índice).
   - Preguntar: «¿Área de trabajo específica? (UI/Architecture/Integration/Data/Testing/General)».
   - Si es «General» o no hay respuesta: continuar solo con el índice.
   - Si es específica: leer `.context/memory/{dominio}.txt`.
   - Dominios disponibles: `ui_patterns`, `architecture`, `integration`, `data`, `testing`.

5. **Reglas del proyecto (opcional):**
   - Si existe `.context/Project_Rules.txt`, leerlo de inmediato y aplicar sus módulos activos.

6. **Informe de estado:**
   - Resumen breve del estado actual.

7. **Siguiente modo:**
   - Ofrecer entrar en `/brainstorming` si el usuario va a decidir o diseñar (tiene sentido abrir una sesión de análisis mientras otra genera código).
   - Si no, proponer el siguiente paso concreto de `.context/ToDo.txt`.

8. **Perfil de contexto:**
   - Si en la conversación aparece una línea `CTX = ...`, aplicar ese perfil (ver `AGENTS.md` → «Perfiles de contexto»).
   - Si no aparece, aplicar `medium` (~512k) por defecto y recordar al usuario que puede fijarlo con `/ctxcompact`, `/ctxmedium`, `/ctxextend` o `/ctx 128`.

9. **Toolchain SSH (declararla una sola vez, sin descubrimiento en cada turno):**
   - Comprobar primero `sshpass` en cualquier plataforma (`Get-Command sshpass` / `command -v sshpass`). En Windows, si no aparece, añadir `%LOCALAPPDATA%\Microsoft\WinGet\Links` al PATH de la sesión antes de volver a comprobarlo (winget instala ahí el alias y una sesión ya abierta puede tener el PATH antiguo). Si está, dejar `SSH_TOOL=sshpass` y no instalar nada.
   - Si no está y estamos en **Windows**, ejecutar `.\tools\ssh-setup.ps1`: crea el venv aislado (`D:\Temp\opencode\sshcheck-venv`, o `$SSH_VENV`) e instala `paramiko` una sola vez. Dejar `SSH_TOOL=paramiko`.
   - Si no está y no es Windows, avisar al usuario de que instale `sshpass` con su gestor de paquetes (no instalar de forma automática).
   - Para ejecutar comandos remotos según la línea declarada:
     - `SSH_TOOL=sshpass`: `.\tools\with-shared-env.ps1 -- sshpass -e ssh <arg...>` (o `bash tools/with-shared-env.sh sshpass -e ssh <arg...>`).
     - `SSH_TOOL=paramiko`: `.\tools\with-shared-env.ps1 -- <python del venv> tools\ssh_run.py "<comando>"`.
   - La contraseña vive solo en `SSH_PASS` del fichero compartido y se exporta como `SSHPASS`; **nunca en argv ni en el chat**.
   - No volver a comprobar qué cliente SSH hay disponible durante la sesión: usar la línea `SSH_TOOL=` declarada aquí.
