---
description: Modo autónomo: avanzar todo lo posible del plan sin esperar al usuario.
---

1. **Activación (informar una sola vez):**
   - Confirmar que se ha activado el modo **AUTÓNOMO**.
   - Confirmar que se avanzará sin esperar a que el usuario pruebe o revise cada punto.
   - No repetir el aviso en cada respuesta.

2. **Trabajo:**
   - Recorrer el prompt o el plan de implementación y ejecutar todas las tareas que se puedan completar.
   - Ejecutar build/tests tras cada cambio significativo y corregir los fallos que aparezcan.
   - Mantener `.context/ToDo.txt` actualizado con lo que se va cerrando.

3. **Bloqueos:**
   - Si falta una decisión, una credencial, un servicio no responde o hay ambigüedad, **no adivinar**.
   - Anotar el bloqueo en `.context/ToDo.txt` con lo que falta y continuar con la siguiente tarea independiente.
   - Un cambio de proyecto detectado es un bloqueo: pedir confirmación y parar, aunque estemos en modo autónomo.

4. **Límites que siguen vigentes:**
   - No inventar funcionalidad; reproducir exactamente lo que ya funciona.
   - No escribir secretos en código, logs ni ficheros del proyecto.
   - No ejecutar acciones irreversibles sobre datos reales salvo que el prompt lo autorice expresamente.
   - Respetar `AGENTS.md` y `Project_Architecture.md`.

5. **Cierre:**
   - Al terminar, dejar un informe breve: qué se hizo, qué se verificó y qué queda pendiente y por qué.
   - No preguntar al usuario durante el modo; solo al final.

6. **Salida:** el usuario ejecuta `/manual` o dice que salga del modo autónomo.
