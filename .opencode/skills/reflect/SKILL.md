---
name: reflect
description: Revisa la sesión en busca de correcciones del usuario y propone cambios concretos en AGENTS.md, skills o ficheros de contexto. Úsalo al cerrar una sesión o módulo, tras /updateproject, o cuando el usuario diga "reflexiona", "¿qué he corregido?", "actualiza las reglas" o "no vuelvas a hacer eso".
---

# Reflect

> **Activación bajo demanda:** ejecutar al cerrar sesión o módulo, o cuando el usuario lo pida. No cargar en sesiones normales.

El objetivo es que un error corregido una vez deje de repetirse. El usuario no tiene que explicarlo dos veces.

## 1. Buscar correcciones en la conversación

- «No, hazlo así», «siempre...», «nunca...», «te equivocaste», «eso no es lo que dije».
- Respuestas que el usuario rehízo, descartó o pidió corregir.
- Términos que tuvo que aclarar (incluidos los cambios del corrector del móvil).
- Preferencias implícitas que aparecieron al menos dos veces.

## 2. Clasificar cada hallazgo

| Tipo | Destino |
|---|---|
| Regla general de comportamiento | `AGENTS.md` |
| Procedimiento específico o repetido | Skill existente (o nueva, con `skill-author`) |
| Dato del proyecto, trampa o decisión | `.context/Memory.txt` |
| Transitorio (solo aplica a esta tarea) | Descartar |

## 3. Proponer, no aplicar

Mostrar una lista numerada con: hallazgo, fichero destino, cambio propuesto y motivo. Marcar confianza:

- `alta` — corrección explícita del usuario.
- `media` — patrón repetido al menos dos veces.
- `baja` — inferencia; requiere confirmación sí o sí.

**No modificar ningún fichero sin confirmación del usuario.** Preguntar cuáles aplicar.

## 4. Aplicar y verificar

1. Aplicar solo lo confirmado.
2. Si el cambio afecta a una skill, comprobar que su `description` sigue indicando cuándo disparar y que el cuerpo sigue siendo breve.
3. Anotar en `.context/Summary.txt` qué se cambió, para que la sesión siguiente lo sepa.

## 5. Límite

No convertir preferencias de una sola vez en reglas permanentes. Si hay duda, proponer con confianza `baja` y dejar que el usuario decida.
