---
description: Verifica el fichero compartido de entorno (../agent-shared.env) sin mostrar sus valores.
---

1. **Ubicación:** el fichero está en `../agent-shared.env`, un nivel por encima del directorio de trabajo. No buscarlo en otros sitios ni inventar valores si falta.

2. **Verificar sin leer valores:**
   - Windows: `.\tools\check-shared-env.ps1`
   - macOS/Linux: `bash tools/check-shared-env.sh`
   - Mostrar solo la salida del script: nombres de variables y estado (`CONFIGURADO` / `VACIO`). **No abrir el fichero con herramientas de lectura ni imprimir su contenido en el chat.**

3. **Resultado:**
   - Si el fichero no existe, avisar con la ruta exacta y parar.
   - Si faltan variables para la tarea que viene, preguntar al usuario; no inventarlas.
   - Informar de cuántas variables hay configuradas, solo por su número y nombres.

4. **Uso posterior:** cuando haga falta una credencial, ejecutar la operación a través del wrapper (`.\tools\with-shared-env.ps1 -- <comando>` o `bash tools/with-shared-env.sh <comando>`). El wrapper carga las variables en el proceso hijo; los valores nunca entran en mi contexto ni en la transcripción.

5. **Reglas de seguridad:**
   - Nunca escribir valores en ficheros del proyecto, logs, captions de TCloud ni capturas.
   - Nunca pasarlos como argumentos de comando: la contraseña SSH va por `SSHPASS`, nunca en la línea de comandos.
   - El fichero compartido vive fuera del proyecto y no se commitea; si aparece una copia dentro, avisar.
   - Si un valor se filtra en un chat, avisar de que hay que rotarlo.
