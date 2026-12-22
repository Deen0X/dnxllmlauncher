---
name: skill-author
description: Crea y mejora skills de OpenCode a partir de una descripción en lenguaje natural o de un procedimiento que se repite. Úsalo cuando el usuario pida "crear skill", "nueva skill", "escribe una skill", "mejora esta skill", "convierte esto en una skill", o cuando lleves dos veces explicando el mismo procedimiento. También para revisar y recortar una skill existente.
---

# Skill Author

> **Activación bajo demanda:** usar solo cuando se vaya a crear o revisar una skill. No cargar en sesiones normales: en perfil `compact` su coste es alto.
> **Objetivo:** que la skill cambie el resultado, no solo que exista.

## 1. Capturar intención

Extraer primero de la conversación, antes de preguntar:

- Qué debe hacer el agente.
- Cuándo debe activarse: frases reales del usuario, contexto y casos límite.
- Formato de salida esperado.
- Si necesita `scripts/` (determinista), `references/` (detalle bajo demanda) o `assets/`.

Preguntar solo lo que falte y confirmar el plan antes de escribir.

## 2. Escribir la skill

Crear `.opencode/skills/<nombre>/SKILL.md`:

```
---
name: <nombre>
description: <qué hace Y cuándo usarla>
---
```

Reglas del `description` (es lo único siempre en contexto):

- Incluir **qué hace** y **cuándo dispara**, con frases que el usuario diría de verdad.
- Ser deliberadamente explícito: las skills tienden a infradispararse.
- Añadir 1-2 *near-misses* («no usar cuando ...»).
- Máximo ~300 caracteres.

Reglas del cuerpo:

- Empezar con `> **Activación bajo demanda:** ...` para no cargarla «por contexto».
- Escribir en imperativo, pero **explicar el porqué**: los LLM siguen mejor una razón que un MUST en mayúsculas.
- <200 líneas en perfil `compact`; <500 en general. Si crece, mover el detalle a `references/*.md` y los scripts a `scripts/`, con punteros claros desde el cuerpo.
- Tablas y ejemplos concretos antes que principios abstractos.
- Si el mismo script auxiliar aparece en varios casos de prueba, bundlearlo en `scripts/` en vez de reescribirlo cada vez.

## 3. Verificar (ligero, sin infraestructura)

1. Escribir 2-3 prompts de prueba realistas, del tipo que el usuario escribiría.
2. Ejecutar cada uno **con la skill** y **sin ella** (o contra la versión anterior si se está mejorando una).
3. Comparar en el chat: ¿cambió el resultado?, ¿se activó cuando debía?, ¿se activó cuando no debía?
4. Preguntar al usuario antes de dar la skill por buena.

## 4. Iterar

- Generalizar el feedback: no sobreajustar la skill a los 3 ejemplos.
- Recortar lo que no cambia el resultado, aunque parezca útil.
- Repetir hasta que el usuario diga que está bien.

## 5. Lo que no se porta de Claude

No crear `evals/`, viewers HTML, `benchmark.json`, `run_loop.py` ni paquetes `.skill`: no hay equivalente en OpenCode y aquí el coste supera el beneficio.
