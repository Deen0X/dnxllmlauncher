# Tokens Fluent 2 (base común)

## Principio

Fluent 2 separa **intención** (token) de **valor** (color, radio, tipografía). El valor cambia según tema, plataforma y accesibilidad. Por eso no se escriben hex en el código de la UI.

Capas, de menor a mayor nivel:

1. **Palette** — colores crudos. No usar directamente.
2. **Tokens semánticos** — `Fill`, `Stroke`, `Text`, `Accent`. Son los que se usan.
3. **Tokens de control** — los que expone cada control nativo; tienen prioridad sobre los semánticos.

## Grupos semánticos

| Grupo | Uso | Ejemplos de nombre |
|---|---|---|
| Texto | Contenido y jerarquía | `TextPrimary`, `TextSecondary`, `TextOnAccent`, `TextDisabled` |
| Relleno | Superficies y contenedores | `FillCanvas`, `FillBody`, `FillSubtle`, `FillControl`, `AccentFill` |
| Trazo | Bordes y separadores | `StrokeControl`, `StrokeSubtle`, `StrokeCard` |
| Radio | Esquinas | `ControlCornerRadius`, `OverlayCornerRadius`, `CardCornerRadius` |
| Elevación | Sombras y capas | `ElevationShadow*` |
| Movimiento | Duraciones y curvas | `Duration*`, `Curve*` |

Los nombres exactos dependen de la plataforma: en WinUI son recursos `ThemeResource`; en web, variables CSS que expone Fluent UI. **No traducirlos a hex manualmente.**

## WinUI 3 / XAML

```xml
<TextBlock Text="Título"
           Style="{ThemeResource SubtitleTextBlockStyle}"
           Foreground="{ThemeResource TextFillColorPrimaryBrush}" />

<Border Background="{ThemeResource CardBackgroundFillColorDefaultBrush}"
        BorderBrush="{ThemeResource CardStrokeColorDefaultBrush}"
        BorderThickness="1"
        CornerRadius="{ThemeResource ControlCornerRadius}" />
```

- Colores: `{ThemeResource ...Brush}`.
- Radios: `{ThemeResource ControlCornerRadius}` / `OverlayCornerRadius`.
- Tipografía: estilos con nombre — `CaptionTextBlockStyle`, `BodyTextBlockStyle`, `BodyStrongTextBlockStyle`, `SubtitleTextBlockStyle`, `TitleTextBlockStyle`, `TitleLargeTextBlockStyle`, `DisplayTextBlockStyle`.
- Iconos: `Segoe Fluent Icons` (monoline), nunca glifos `\xE7xx` copiados a mano salvo que no exista alternativa.

## Web / Fluent UI

```tsx
<FluentProvider theme={webDarkTheme}>   {/* o webLightTheme */}
  <Text font="body" size={400}>Título</Text>
</FluentProvider>
```

```css
.panel {
  color: var(--colorNeutralForeground1);
  background: var(--colorNeutralBackground1);
  border-radius: var(--borderRadiusMedium);
}
```

- Usar `tokens` de `@fluentui/react-components` o variables CSS de Fluent UI, no hexadecimales.
- `FluentProvider` define el tema; el cambio Light/Dark se hace cambiando el theme, no reescribiendo colores.
- Tipografía: componente `Text` con `font` / `size`, no `font-size` arbitrario.

## Acento DNX

DNX define **un** color de acento por proyecto. Se aplica al token de acento de la plataforma (en WinUI, el color de acento del sistema/app; en web, un tema brand creado a partir de `webLightTheme` / `webDarkTheme`). No se redefinen el resto de tokens: el acento matiza, no redefine el sistema.

## Prohibido

- Hex en duro en XAML, CSS o TSX.
- Mezclar escalas de px de la guía anterior (`24/14/12` y `16/12/20-24`).
- Fijar `Width`/`Height` en controles que el layout debe decidir.
- Desactivar el foco de teclado o los estados de HighContrast.
