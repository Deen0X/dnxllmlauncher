# DNX LLM Launcher

Launcher local agnóstico de motores LLM. Permite elegir **motor**, **modelo** y **parámetros**, y lanzarlo en el puerto que indiques (por defecto **18888**).

## Uso

```
run.cmd            · o:  python server.py --port 18890
```

Abre la UI en `http://127.0.0.1:18890` (también accesible desde la LAN).

`build.cmd` regenera el ejecutable autocontenido (`DNXLLMLauncher.exe`, PyInstaller
`--onefile --noconsole`): código y UI van dentro; fuera solo la configuración
(`catalog.json`, `locales/strings.tsv`, `logs/`).

## Qué hace

- **Selector de motor**: Strata 0.1.77, PolyStrata 0.2.20-poly.16, Basalt 0.6.2 sm86, Magnitude 0.3.48.
- **Selector de modelo** por motor, con cuantización, tamaño y velocidad media de referencia (tok/s).
- **Puerto** configurable (1024-65535, por defecto 18888); host fijo `0.0.0.0`.
- **Lanzar/Parar**: lanza el motor con su plantilla de argumentos y variables de entorno; para el árbol de procesos completo.
- **Systray (bandeja)**: icono con abrir interfaz, abrir chat, lista de modelos (cambia el cargado: descarga el actual y carga el nuevo) y salir; el tooltip muestra el modelo cargado.
- **Chat**: página `/chat.html` contra el motor activo en streaming (SSE vía `/api/chat`).
- **Estado y registros**: fase (detenido/iniciando/listo/error), modelo activo, API base con copiar, y tail del log del motor.
- **Idioma EN/ES** y tema claro/oscuro con tokens Fluent 2. `DNX_LANG=es` fija el idioma del systray.

## Dependencias opcionales

`pip install --user pystray pillow` activa el icono de bandeja. Sin ellas el launcher funciona solo con la UI web.

## Icono del systray

Si junto al ejecutable hay un fichero `<nombre>.ico` o `<nombre>.png` (p. ej. `DNXLLMLauncher.png`),
se usa como icono de la bandeja; si no, se dibuja uno por defecto.

## Catálogo

`catalog.json` contiene motores, modelos, plantillas de lanzamiento y velocidades de referencia.
Se regenera desde `D:\Develop-AI-OC\General\motores-modelos.json` (fuente maestra) y se copia aquí.

## API

| Ruta | Método | Uso |
|---|---|---|
| `/api/catalog` | GET | motores y modelos |
| `/api/status` | GET | fase del motor activo |
| `/api/launch` | POST | `{engine_id, model_id, port}` |
| `/api/stop` | POST | parar el motor |
| `/api/logs?n=60` | GET | últimas líneas del log |
