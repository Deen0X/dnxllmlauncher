# WinUI 3 / Windows App SDK

## Referencia canónica

- **WinUI 3 Gallery**: app de la Store (`9P3JFPWWDZRC`) y código en `github.com/microsoft/WinUI-Gallery`. Muestra el XAML real de cada control y patrón.
- **Microsoft Learn**: `learn.microsoft.com/windows/apps/develop/ui/controls/` — 45+ controles con guía de diseño y ejemplos.
- Copiar el patrón del Gallery antes que aproximarlo. Si el Gallery no tiene ese caso, preguntar.

Stack actual: **WinUI 3 (`Microsoft.UI.Xaml`) + Windows App SDK**. `ModernWPF` es legacy. Para WPF existente, valorar `WPF-UI`, pero no inventar estilos nuevos.

## Controles por patrón

| Patrón | Control | Notas |
|---|---|---|
| Navegación principal | `NavigationView` | Modos `Left` / `Top`, pane compacto/expandido, indicador de selección y breadcrumb integrados. No hacer un sidebar propio. |
| Ajustes | `SettingsCard`, `SettingsExpander` (Windows Community Toolkit) | `Header`, `Description`, icono a la izquierda, control a la derecha. |
| On / off | `ToggleSwitch` | No `CheckBox` para ajustes. |
| Aviso en página | `InfoBar` | Estado de la app o de la superficie. |
| Guía contextual | `TeachingTip` | Para explicar una acción la primera vez. |
| Confirmación | `ContentDialog` | No `MessageDialog` legacy. |
| Barra de comandos | `CommandBar`, `CommandBarFlyout` | Adapta automáticamente tamaño y overflow. |
| Plegable | `Expander` | No `StackPanel` + `Visibility` manual. |
| Colecciones | `ItemsView`, `ListView`, `GridView`, `TreeView` | Usar `ItemTemplate` con datos, no bucles manuales. |
| Pestañas | `TabView`, `SelectorBar`, `Pivot` | Elegir según número de secciones. |
| Formularios | Patrón `Forms` + `NumberBox`, `ComboBox`, `DatePicker` | Etiquetas accesibles desde el control. |
| Fondo | `MicaBackdrop` / `AcrylicBackdrop` | Solo en la ventana raíz; no en cada tarjeta. |
| Barra de título | API de ventana + `TitleBar` | Si se personaliza, arrastrar y botones del sistema siguen funcionando. |

## Ejemplo mínimo de ajustes

```xml
<ct:SettingsCard Header="Modo oscuro"
                 Description="Cambia el tema de la aplicación">
    <ToggleSwitch IsOn="{x:Bind ViewModel.IsDark, Mode=TwoWay}" />
</ct:SettingsCard>
```

## Ejemplo mínimo de navegación

```xml
<NavigationView x:Name="Nav"
                PaneDisplayMode="Left"
                SelectionChanged="Nav_SelectionChanged">
    <NavigationView.MenuItems>
        <NavigationViewItem Content="Inicio" Tag="Home" Icon="Home" />
        <NavigationViewItem Content="Ajustes" Tag="Settings" Icon="Setting" />
    </NavigationView.MenuItems>
    <Frame x:Name="ContentFrame" />
</NavigationView>
```

## Iconos de la navegación lateral

- **Fuente:** `Segoe Fluent Icons` a través de `Icon="..."` en `NavigationViewItem`, o `FontIcon` / `SymbolIcon`. Nada de emoji, PNG sueltos ni glifos `\xE7xx` escritos a mano.
- **Tamaño:** el que aporta el tema del control (~20 px). No fijar `FontSize`, `Width` ni `Height` en cada item.
- **Peso:** un solo estilo en todo el menú, normalmente `Regular` / monoline. No mezclar iconos rellenos y de contorno.
- **Estados:** los gestiona `NavigationView` (selección, hover, foco). No recolorear el icono a mano ni cambiarlo al seleccionar: cambia el indicador del control.
- **Pane compacto:** el icono sigue visible y con tooltip. No ocultarlo ni sustituirlo por iniciales salvo petición explícita.
- **Etiqueta:** `Content` siempre con texto. El icono acompaña; solo queda solo en el pane compacto.
- **Logo de la app:** si hay una imagen de identidad arriba del pane, es un recurso aparte (ver `instance-identity.md`), no un icono de navegación.

```xml
<NavigationViewItem Content="Panel" Tag="Panel" Icon="Home" />
```

## Reglas

1. Usar `{ThemeResource}` para color, radio y tipografía (ver `tokens.md`). Nunca hex.
2. El control nativo gana siempre: no `Border` con padding para simular `SettingsCard`, no `ListView` artesanal para simular `NavigationView`.
3. Respetar `MinWidth` / `MinHeight` del control; no fijar dimensiones arbitrarias.
4. Light / Dark / HighContrast se prueban con el conmutador del Gallery.
5. Animaciones: las del control; no `Storyboard` propio salvo petición explícita.
6. Si el usuario pide un efecto DNX (Kitt, LED), cargar `dnx-specials.md`; si no, no añadirlo.

## Errores típicos que hay que evitar

- Sidebar con `Rectangle` para el indicador de selección.
- Botones de 40px con `BorderRadius=4` escritos a mano en cada página.
- `ComboBox` con fondo gris y texto blanco en duro.
- Iconos con glifos `\xE70D` en vez de `Icon` / `Segoe Fluent Icons`.
- Múltiples capas Mica/Acrylic anidadas.
