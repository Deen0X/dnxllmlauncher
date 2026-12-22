# Identidad visual por instancia

## Cuándo cargar

Cuando la aplicación se despliega en **varias instancias** (local, DESA, PROD, servidores externos) y hay que distinguirlas de un vistazo, o cuando el usuario pide una página de **Apariencia**. Si solo existe una instancia, no cargar este fichero.

Los tres ejes de identidad son independientes: **acento**, **fondo** y **nombre**. Cambiar uno no implica cambiar los otros.

## 1. Nombre de instancia

- Formato en cabecera /sidebar: `<Aplicación> · <Instancia>` (ej. `TCloud · DESA`).
- Subtítulo pequeño con el rol o consola (ej. `consola`), usando `TextSecondary`.
- El nombre se edita en la propia app (campo «Nombre de instancia» + Guardar) y se refleja en la cabecera y en el título de la ventana.
- En el panel principal conviene mostrar el valor actual junto al control de guardado, para confirmar qué instancia se está mirando.
- No codificar el nombre en el código: viene de la configuración de la instalación.

## 2. Color de acento

- **Un acento por instancia**, aplicado al token de acento de la plataforma (`{ThemeResource SystemAccentColor*}` en WinUI; tema brand en web). Ver `tokens.md`.
- Nunca fijar el acento con hex dentro de controles: el acento tiñe botones, selección e indicadores, y debe cambiar en un solo sitio.
- El acento no redefine el resto de tokens: fondo, texto y trazos siguen siendo los del tema activo.
- Si el usuario elige un acento claro sobre tema claro (o viceversa), comprobar contraste del texto sobre acento.

## 3. Fondo / textura («DNX Background»)

- La imagen pertenece a la **instalación**, no al usuario: se procesa una sola vez en el servidor y todos los clientes reciben el mismo resultado.
- Controles habituales de la página «Apariencia»:
  - **Imagen**: selección o arrastrar y soltar. PNG/JPEG/WebP/GIF, límite de tamaño y de dimensiones.
  - **Salida**: Auto (según análisis de la imagen), Claro u Oscuro.
  - **Intensidad**: baja por defecto (ej. ~6 %). La textura acompaña, no compite con el contenido.
  - **Suavizado**: desenfoque suave (ej. 2 px) para que el texto no pelee con la textura.
  - **Máscara**: recorte aplicado a la imagen; vista previa de los resultados claro y oscuro antes de guardar.
- El fondo se aplica **detrás del contenido**, nunca sobre tarjetas ni controles; las superficies de contenido conservan sus tokens `Fill`/`Stroke`.
- En **HighContrast** la textura se desactiva: la legibilidad manda.
- Si se cambia la imagen o la máscara, hay que regenerar el resultado: no reutilizar el procesado anterior.

## Estructura recomendada de la página «Apariencia»

```
Apariencia
├── Fondo de la aplicación
│   ├── Imagen (elegir / arrastrar)
│   ├── Salida (Auto / Claro / Oscuro)
│   ├── Intensidad
│   ├── Suavizado
│   ├── Avanzado (máscara)
│   ├── Vista previa (Claro / Oscuro)
│   └── Guardar fondo / Quitar
└── Identidad (si aplica)
    ├── Nombre de instancia
    └── Color de acento
```

El «Nombre de instancia» también puede vivir en el Panel principal, junto a otros datos de la instancia; lo importante es que se guarde en la configuración y se refleje en la cabecera.

## Reglas

1. Los tres ejes se persisten en la instalación, no en el código ni en el tema por defecto.
2. Todo lo visual se aplica mediante tokens del tema; el fondo es la única capa propia de la instalación.
3. Comprobar siempre los dos temas (Claro y Oscuro) antes de dar por buena una combinación acento + textura.
4. La textura nunca reduce el contraste del texto ni del foco de teclado.

## Checklist

- [ ] ¿El nombre de instancia se lee de configuración y aparece en cabecera y título?
- [ ] ¿El acento se aplica al token de acento, no a controles sueltos?
- [ ] ¿La textura tiene intensidad baja y suavizado?
- [ ] ¿Hay vista previa en Claro y Oscuro?
- [ ] ¿HighContrast desactiva la textura?
- [ ] ¿El resultado se guarda en la instalación y lo reciben todos los clientes?
