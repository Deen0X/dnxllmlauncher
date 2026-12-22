---
name: dnx-ui-style
description: Aplica Fluent 2 al crear o modificar UI en Windows (WinUI 3/WPF) o web, e identidad visual DNX. Úsalo al escribir XAML, estilos, ventanas, controles o CSS; al pedir un "Acerca de", icono, logo, favicon o marca; o al mencionar Fluent 2, WinUI 3, NavigationView, SettingsCard, Mica o "estilo DNX".
---

# Estilo DNX = Fluent 2

> **Activación bajo demanda:** cargar solo cuando se vaya a crear o modificar interfaz. No cargarla "por contexto": en perfil `compact` su coste es alto.
> **Fuente única de verdad:** Fluent 2 (`fluent2.microsoft.design`). WinUI 3 Gallery es la referencia de Windows; Fluent UI v9 / Web Components la de web.
> DNX solo aporta el color de acento del proyecto. **No** es un sistema de diseño paralelo.

## 1. Decidir antes de escribir

1. Identificar la plataforma:
   - WinUI 3 / WPF → leer `references/winui3.md`.
   - Web (React / HTML / CSS) → leer `references/web.md`.
   - Si no está claro, preguntar. No asumir.
2. Leer siempre `references/tokens.md` e `references/i18n.md` (bases comunes: estilo e idioma). Si se va a crear el módulo de idiomas, leer también `references/i18n-implementation.md` y copiar su `t()` como base.
3. Si la app tiene **varias instancias** (local/DESA/PROD/servidores) o pide una página de **Apariencia**, leer `references/instance-identity.md`.
4. Si el usuario pide un **«Acerca de»**, icono, logo, favicon o identidad visual, leer `references/branding.md`.
5. **No** leer `references/dnx-specials.md` salvo que el usuario pida Kitt o LED.

## 2. Reglas que no se negocian

- **Tokens, nunca hex en duro.** En XAML usa `{ThemeResource}`; en web, variables de tema de Fluent UI. Los hex de la guía antigua quedan obsoletos.
- **Control nativo primero.** Si existe un control de WinUI 3 o Fluent UI para el patrón, úsalo. No reconstruir un `Border` con padding para imitar una tarjeta de ajustes.
- **Una sola escala tipográfica.** Rampa con nombre (Caption / Body / Subtitle / Title / Display) según la plataforma. No mezclar tamaños en px de distintas secciones.
- **Tema y accesibilidad desde el inicio.** Light / Dark / HighContrast y foco visible vienen gratis con tokens y controles nativos.
- **No inventar efectos.** Gradientes, glows y barras animadas solo si el usuario los pide, y entonces desde `dnx-specials.md`.
- **Contrastar con la referencia oficial** antes de dar un patrón por bueno: WinUI 3 Gallery o el storybook de Fluent UI. Si no coincide, corregir.

## 3. Decisiones rápidas

| Necesidad | Windows (WinUI 3) | Web (Fluent UI v9) |
|---|---|---|
| Navegación lateral | `NavigationView` | `Nav` / `Drawer` |
| Ajustes | `SettingsCard` / `SettingsExpander` | `Card` + `Field` |
| On / off | `ToggleSwitch` | `Switch` |
| Aviso global | `InfoBar` | `MessageBar` |
| Diálogo | `ContentDialog` | `Dialog` |
| Agrupación plegable | `Expander` | `Accordion` |
| Barra de acciones | `CommandBar` | `Toolbar` |
| Iconos | Segoe Fluent Icons | `@fluentui/react-icons` |
| Textos | `references/i18n.md` (clave = frase inglesa, `%TOKEN%`) | `references/i18n.md` |
| Identidad por instancia | `references/instance-identity.md` | `references/instance-identity.md` |
| Acerca de / icono / favicon | `references/branding.md` | `references/branding.md` |

## 4. Checklist antes de entregar UI

- [ ] ¿Se ha leído la referencia de la plataforma correcta?
- [ ] ¿No hay colores ni tamaños en duro que deban ser tokens?
- [ ] ¿Se usan controles nativos en vez de recrearlos?
- [ ] ¿Light / Dark / HighContrast funcionan sin código adicional?
- [ ] ¿La tipografía sigue una sola rampa con nombre?
- [ ] ¿El resultado coincide con el Gallery o el storybook oficial?
- [ ] ¿Los iconos de navegación usan un solo set, sin emoji ni tamaños a mano?
- [ ] ¿No se han añadido efectos DNX no pedidos?

## 5. Si el usuario pide algo que no está en Fluent

Preguntar antes de diseñar un control propio. Si se acepta, documentarlo en `references/dnx-specials.md` como **excepción**, nunca como estilo general.
