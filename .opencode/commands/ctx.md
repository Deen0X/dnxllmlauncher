---
description: Declara el contexto aproximado del agente, en miles de tokens, y aplica el perfil correspondiente.
---

Uso: `/ctx 128`, `/ctx 512`, `/ctx 1m`, `/ctx compact`, `/ctx medium`, `/ctx extend`.

1. **Interpretar `$ARGUMENTS`:**
   - Un número (`128`, `256`, `512`, `1000`) = miles de tokens de capacidad.
   - `1m` o `1000` también significa ~1M.
   - `compact`, `medium`, `extend` son alias directos de los perfiles.
   - Si está vacío, aplicar el perfil por defecto `medium` (~512k) y confirmarlo.
   - Si el valor no se reconoce, preguntar. **No adivinar.**

2. **Asignar el perfil** según `AGENTS.md` → «Perfiles de contexto»:
   - ≤ 256 → `compact`
   - 257 - 700 → `medium`
   - > 700 → `ample`

3. **Dejar constancia en la conversación (OBLIGATORIO):**
   - Responder con **una sola línea**: `CTX = {perfil} (~{valor}k). {frase breve con el cambio de comportamiento}.`
   - Ejemplo: `CTX = compact (~128k). Cargo solo índice, trampas y estado; dominios bajo demanda; consolidación por módulo.`
   - Esa línea es la referencia para el resto del chat y para cualquier agente que continúe la sesión. No repetirla en cada respuesta.

4. **Aplicar desde este turno:**
   - Seguir la fila correspondiente de «Perfiles de contexto» en `AGENTS.md` para carga inicial, dominios, consolidación y notas.
   - Si el perfil nuevo es más pequeño que el anterior, dejar de cargar ficheros grandes y proponer un checkpoint antes de continuar.
   - No calcular porcentajes de uso ni inventar métricas de consumo: el perfil solo decide **qué se carga**.
