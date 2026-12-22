# Project Architecture (SSoT)

## Resumen ejecutivo (≤ 20 líneas)

- **Sistema:** DNX LLM Launcher — launcher local agnóstico de motores LLM (Strata, PolyStrata, Basalt, Magnitude) y de sus modelos.
- **Componentes principales:** `app/server.py` (HTTP + API + gestión de procesos), `app/catalog.json` (catálogo de motores/modelos/parámetros/velocidades), `app/static/` (UI vanilla), `app/locales/strings.tsv` (EN/ES).
- **Flujo de datos crítico:** UI → `POST /api/launch {engine_id, model_id, port}` → backend sustituye plantilla de args (`{config}`, `{port}`, `{server_script}`) y lanza el proceso → poll `GET /v1/models` → fase `ready` → `POST /api/stop` mata el árbol con `taskkill /T /F`.
- **Reglas arquitectónicas activas:** un solo motor a la vez; puerto de motor por defecto 18888 (UI en 18890); host siempre 0.0.0.0; catálogo self-contained (no leer `General/` en runtime).
- **Ficheros de entrada / SSoT relacionados:** `app/catalog.json` (regenerable desde `General/motores-modelos.json`), `app/locales/strings.tsv`.

## Detalle

### Estructura de directorios

- `app/server.py` — backend stdlib: estáticos + API JSON + ciclo de vida del motor.
- `app/catalog.json` — motores, modelos, plantillas de lanzamiento, env, velocidades de referencia.
- `app/static/{index.html,styles.css,app.js}` — UI: selector de motor/modelo, puerto, estado, logs; i18n EN/ES.
- `app/locales/strings.tsv` — cadenas traducibles (tab, BOM, comillas).
- `app/logs/` — logs de cada lanzamiento (timestamp_motormodelo.log).
- `app/run.cmd` — arranque con doble clic (UI en 18890).

### Componentes y responsabilidades

- `Launcher` — lanza/para motores; `_build_cmd` sustituye `{server_script}`, `{config}`, `{port}`; `_build_env` fusiona env del motor + del modelo; `_run_steps` para motores multi-paso (Magnitude: serve→context→load→proxy).
- `EngineRun` — estado único (fase, puerto, pids, log).
- `Handler` — rutas `/api/*` + `/locales/strings.tsv` + estáticos.

### Flujos

- Lanzar: UI → API → validación (motor/modelo/puerto libre) → spawn → poll readiness (`/v1/models`) → `ready`.
- Parar: API → `taskkill /PID /T /F` sobre los pids registrados → `stopped`.
- Logs: UI pide `/api/logs?n=60` cada 3 s; backend emite las últimas líneas del log activo.

### Decisiones estructurales

> Formato: `- [YYYY-MM-DD] decisión -- motivo`

- [2026-12-22] Catálogo en `app/catalog.json` -- el launcher funciona sin dependencias externas; la fuente maestra vive en `General/motores-modelos.json` y se copia al regenerar.
- [2026-12-22] Velocidades de referencia embebidas en el catálogo (`reference.avg_tok_s`) -- la UI muestra tok/s medios sin recalcular.
- [2026-12-22] Tokens Fluent 2 como variables CSS en un único fichero -- app sin build ni CDN; light/dark por `data-theme`.

- [2026-12-22] Systray con pystray+pillow (pip --user); sin ellas el launcher sigue con UI web.
- [2026-12-22] `/api/chat` reenvía en streaming al motor activo; `chat.html` consume SSE.
- [2026-12-22] `/api/switch` = stop + espera puerto libre + launch (cambio de modelo desde systray).

### Integraciones

- Motores locales: Strata 0.1.77 (python server.py), PolyStrata 0.2.20-poly.16, Basalt 0.6.2 sm86, Magnitude 0.3.48 (CLI + proxy 18888→10100). Punto de fallo: VRAM ocupada por otro motor → readiness no llega (timeout 900 s).

### Trampas arquitectónicas

- No poner puertos literales en `args_template`; usar `{port}`.
- No matar motores de otras sesiones sin comprobar el puerto y la línea de comandos.
