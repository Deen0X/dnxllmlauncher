# Identidad visual DNX: «Acerca de» e icono

## Cuándo cargar

Cuando el usuario pida una sección **«Acerca de»**, un **icono de aplicación**, logo, favicon o identidad visual. No cargar en sesiones normales.

## Assets (rutas desde la raíz del proyecto)

| Fichero | Tamaño | Uso |
|---|---|---|
| `resources/DNX.Projects_Brand.png` | 1200×1200, fondo blanco | Imagen de la sección «Acerca de» |
| `resources/DNX.Project_Icon_Template.png` | 1200×1200, mitad derecha **transparente** | Plantilla de marca: se superpone sobre el icono generado |

**No modificar ni sobrescribir estos dos ficheros.** Son la fuente.

## 1. Sección «Acerca de»

- Añadir una entrada «Acerca de» en la navegación (junto a Apariencia u otras opciones).
- Mostrar `DNX.Projects_Brand.png` sin recortarla, manteniendo la proporción 1:1.
- Debajo, el texto **`DNX.Projects`** como enlace a `https://github.com/Deen0X`.
- El contenedor usa tokens del tema (`Fill`/`Stroke`); la imagen no se tiñe ni se invierte.
- Texto alternativo de la imagen: «DNX.Projects».

## 2. Icono de la aplicación

La plantilla es la marca DNX reducida a la **mitad izquierda**, dejando la derecha libre. El icono de la app se genera **debajo** de esa plantilla.

Procedimiento:

1. Generar una imagen de **1200×1200**, exactamente el mismo tamaño que la plantilla.
2. Dibujar el motivo de la aplicación **centrado en la mitad derecha** (el área transparente de la plantilla). Fondo transparente.
3. Superponer `DNX.Project_Icon_Template.png` **encima**, sin escalar, recortar ni desplazar ninguna de las dos capas.
4. El resultado es el icono de la aplicación, de 1200×1200.
5. Guardar también el motivo generado por separado: el usuario va a retocarlo luego.

Reglas:

- La mitad izquierda de la plantilla **nunca** se tapa ni se redibuja: es la marca.
- La mitad derecha de la plantilla es transparente: ahí se ve el motivo generado.
- Si el resultado se va a usar en tamaños pequeños, derivar las versiones reducidas desde el icono compuesto, manteniendo la proporción; no recolocar elementos a mano.

## 3. Dónde se aplica el icono

| Plataforma | Destino |
|---|---|
| Nativa (Windows) | Icono del ejecutable / paquete compilado (`.ico` con varios tamaños derivados del compuesto) |
| Web | `favicon` y logo de la aplicación |
| Ambas | Cabecera del panel izquierdo: icono arriba y **nombre de la aplicación debajo** |

Si la app tiene varias instancias, el sufijo de instancia se muestra junto al nombre según `instance-identity.md`; el icono no cambia entre instancias.

## 4. Checklist

- [ ] ¿El «Acerca de» muestra la imagen sin recortar y el enlace a `https://github.com/Deen0X`?
- [ ] ¿El icono generado mide exactamente 1200×1200 y el motivo está en la mitad derecha?
- [ ] ¿La plantilla se ha superpuesto encima sin escalarla?
- [ ] ¿Se ha conservado el motivo generado por separado para retocarlo?
- [ ] ¿El icono está aplicado a exe/paquete, favicon y cabecera del panel izquierdo?
- [ ] ¿El nombre de la aplicación aparece debajo del icono?
