# Web — Fluent UI v9 / Web Components v3

## Referencia canónica

- `react.fluentui.dev` — storybook de Fluent UI React v9.
- `web-components.fluentui.dev` — storybook de Fluent UI Web Components v3.
- `fluent2.microsoft.design/components/web/react` — índice de componentes y sus usos.

Fluent 2 es el mismo sistema que WinUI 3, pero con componentes y tokens propios de web. No traducir XAML a CSS: usar los componentes web.

## Arranque

```tsx
import { FluentProvider, webLightTheme, webDarkTheme, Card, Field, Switch, Text } from '@fluentui/react-components';

export function Panel() {
  return (
    <FluentProvider theme={webDarkTheme}>
      <Card>
        <Field label="Modo oscuro">
          <Switch checked={dark} onChange={(_, d) => setDark(d.checked)} />
        </Field>
        <Text font="body" size={400}>Contenido</Text>
      </Card>
    </FluentProvider>
  );
}
```

El tema se cambia sustituyendo `theme`, no reescribiendo colores. Para seguir al sistema, combinar con `matchMedia('(prefers-color-scheme: dark)')`.

## Componentes por patrón

| Patrón | Fluent UI v9 |
|---|---|
| Contenedor | `Card` |
| Nav lateral | `Nav` (o `Drawer` si es secundario) |
| Ajustes | `Card` + `Field` + control |
| On / off | `Switch` |
| Aviso | `MessageBar` |
| Diálogo | `Dialog` |
| Plegable | `Accordion` |
| Barra de acciones | `Toolbar` |
| Menú | `Menu` |
| Pestañas | `TabList` |
| Progreso | `ProgressBar` / `Spinner` |
| Iconos | `@fluentui/react-icons`, un solo set y tamaño; sin emoji |
| Tipografía | `Text` (`font`, `size`, `weight`) |

## Reglas

1. `FluentProvider` siempre en la raíz; debajo, componentes de Fluent UI, no HTML con clases inventadas.
2. Tokens: `tokens` de `@fluentui/react-components` o variables CSS (`--colorNeutralForeground1`, `--borderRadiusMedium`, etc.). Sin hex.
3. Espaciado y radios vienen del componente; no `margin: 13px` arbitrario.
4. Accesibilidad: foco visible y ARIA los aporta el componente; no quitar `outline`.
5. Responsive: los componentes se adaptan; usar `grid`/`flex` del layout, no anchos fijos copiados del sidebar de Windows.
6. Si falta un componente, preguntar antes de crear uno propio.

## No hacer

- Aplicar estilos WinUI (Mica, glifos Segoe, `NavigationView`) directamente en web.
- Mezclar librerías (MUI, Chakra, Bootstrap) con Fluent UI en la misma pantalla.
- Hardcodear colores de marca en cada archivo: se definen una vez en el theme.
