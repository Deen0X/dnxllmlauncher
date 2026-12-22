---
description: Analiza el tamaño de los ficheros y detecta candidatos a refactor.
---

1. **Escanear:**
   - Listar todos los ficheros de código del proyecto ordenados por número de líneas (descendente).

2. **Umbrales:**
   - Aviso: > 500 líneas.
   - Crítico: > 800 líneas.

3. **Informe:**
   - Tabla con los 10 ficheros más grandes.
   - Resaltar los que superan los umbrales.
   - Proponer ficheros concretos para dividir.

4. **Persistir:**
   - Si hay cambios significativos, actualizar `.context/FileSize_Analysis.txt`.
