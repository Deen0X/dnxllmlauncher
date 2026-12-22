# instructionsllm.md — Completar el JSON del launcher en otra máquina

Instrucciones para un LLM que deba **generar o completar `catalog.json`** del DNX LLM
Launcher en una máquina distinta. El launcher es agnóstico: todo lo que sabe de motores,
modelos y parámetros vive en este JSON. No inventes motores ni rutas: **detecta y verifica**.

## 1. Esquema (schema `motores-modelos/v1`)

```json
{
  "schema": "motores-modelos/v1",
  "engines": [
    {
      "id": "strata-0.1.77",            // único, estable, en minúsculas
      "name": "Strata 0.1.77 (oficial)",
      "version": "0.1.77",
      "kind": "strata",                  // strata | poly | basalt | magnitude
      "exe": "RUTA\\AL\\EJECUTABLE.exe",
      "cli": "RUTA\\CLI.exe",           // solo magnitude
      "launch": {
        "runner": "python.exe",         // intérprete que arranca el servidor
        "server_script": "serve\\server.py",
        "cwd": "DIRECTORIO\\DE\\TRABAJO",
        "args_template": ["-I", "-B", "-X", "utf8", "{server_script}",
                          "--engine", "strata", "--config", "{config}",
                          "--port", "{port}", "--no-api-key"],
        "env": { "VAR": "valor" },      // variables de entorno del motor
        "host": "0.0.0.0",
        "port": 18888,
        "api_base": "http://127.0.0.1:18888/v1"
      },
      "reference": { "metric": "timings.predicted_per_second",
                     "avg_tok_s": 87.9, "note": "..." },
      "models": [
        {
          "id": "swift-iq4xs",
          "name": "Swift Qwen4 IQ4_XS propio + DFlash2",
          "quant": "IQ4_XS",
          "size_gb": 28.37,
          "weights": "RUTA\\AL\\GGUF",
          "config": "RUTA\\AL\\perfil.json",   // perfil que acepta args_template
          "model_id": "qwen4-35b-a3b-ud-q4_k_xl",  // id que expone /v1/models
          "args": [ ... ],                  // args propios del perfil, sin puerto
          "env": { ... },
          "reference": { "avg_tok_s": 93.5, "tests": 4,
                         "per_test_tok_s": { "tetris": 89.0 } }
        }
      ]
    }
  ]
}
```

Reglas del esquema:

- **Marcadores obligatorios** en `args_template`: `{server_script}`, `{config}`, `{port}`.
  Nunca pongas un puerto literal (`18888`) dentro de `args_template`; usa `{port}`.
- `host` siempre `0.0.0.0`; el puerto de motor por defecto es `18888` (lo cambia el usuario).
- `model_id` es el id que devuelve `GET /v1/models` de ese motor con ese perfil.
  Si no lo conoces, omite la clave; el launcher la captura al estar listo.
- `reference` es opcional: velocidad medida, nunca estimada. Si no hay medida, omite
  `avg_tok_s` y `per_test_tok_s`.
- Velocidad **en vivo** (solo lectura, el launcher no genera nada): el launcher la
  obtiene del propio motor según `kind`: `strata`/`poly` → `GET /metrics`
  (`live.tok_s`); `lemonade` → `GET /v1/stats` (`tokens_per_second`,
  `live.active_requests`); `llamacpp` → `GET /metrics` Prometheus
  (`llamacpp:predicted_tokens_seconds`, requiere arrancar el server con `--metrics`).
  Cualquier otro `kind` no muestra velocidad en vivo.
- Un motor solo puede estar corriendo a la vez; no pongas dos motores en el mismo puerto.

## 2. Qué detectar en la máquina destino

1. **Motores instalados**: busca los ejecutables/programas (Strata, PolyStrata, Basalt,
   Magnitude) y anota versión y ruta reales (`exe`, `runner`, `server_script`, `cwd`).
2. **Modelos disponibles**: lista los GGUF/packs y sus perfiles de configuración.
   Cada perfil debe existir y ser válido para ese motor.
3. **Id de API**: arranca cada motor con su perfil y consulta `GET /v1/models`
   para obtener `model_id` real.
4. **Velocidades (opcional)**: si se van a medir, usa las 4 pruebas de calidad
   (Tetris, Kart, Castillo, Castillo+Kart) con `timings.predicted_per_second`.

## 3. Procedimiento

1. Copia el esquema de arriba y rellena **solo lo detectado**; borra motores que no existan.
2. Verifica cada ruta con `Test-Path` (o equivalente): si falta, pregunta o elimina la entrada.
3. Valida el JSON: debe parsear y respetar el esquema (claves obligatorias por motor).
4. Prueba de humo por motor: lanza con el puerto libre que indiques, espera
   `GET /v1/models` 200, luego para el motor. Si no arranca, corrige `args_template`
   (flags del motor) o elimina el modelo.
5. Coloca `catalog.json` **junto al ejecutable** del launcher (es la configuración externa).
   `locales/strings.tsv` es opcional y también externo.

## 4. Prohibido

- Inventar motores, versiones, cuantizaciones o velocidades.
- Poner secretos (tokens, contraseñas) en el JSON.
- Fijar puertos literales en plantillas de argumentos.
- Suponer rutas de otra máquina: todo se detecta o se pregunta.

## 5. Salida esperada

Un `catalog.json` válido para la máquina destino, con al menos un motor y un modelo
verificados mediante prueba de humo, y un resumen de qué se detectó / qué faltó.

## 6. Lemonade (GPD-WIN5) y alias `local-model`

En máquinas con Lemonade, `local-model` NO apunta al modelo cargado automáticamente:
es un alias manual (`C:\Users\<U>\.cache\lemonade\aliases.json`). El launcher debe
gestarlo con `pre_steps`, que se ejecutan ANTES de `lemonade run`:

1. Comprobar que `LemonadeServer.exe` está activo en 18888.
2. `lemonade.exe alias remove local-model >nul 2>&1`
3. `lemonade.exe alias add local-model <modelo>`  (`<modelo>` sin prefijo `extra.`)
4. `lemonade run extra.<modelo> [opciones...]`

Verificación: `lemonade.exe status` → modelo `ready` en 18888; `GET /v1/models`
con `id: "local-model"` y `checkpoint` al modelo; `POST /v1/chat/completions` con
`"model": "local-model"` devuelve `content` limpio y `reasoning_content` aparte.
No usar modelos cuyo chat template filtre el razonamiento en `content` (rompen
`tool_calls` de OpenCode). En máquinas con Strata, `local-model` se resuelve solo:
no crear alias.
