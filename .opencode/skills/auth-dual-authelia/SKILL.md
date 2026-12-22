---
name: auth-dual-authelia
description: Implementa autenticación dual (login propio de la aplicación + SSO por Authelia tras Caddy) en servicios nuevos o existentes. Úsalo al crear un servicio con login, al añadir SSO, o al hablar de Authelia, Caddy, Remote-User, forward_auth o de la contraseña del administrador en el primer arranque.
---

# Autenticación dual: login propio + SSO

> **Activación bajo demanda:** cargar solo al crear o modificar autenticación. No cargarla en sesiones normales.

## 1. Principio (no negociable)

La aplicación tiene **dos entradas**, con OR lógico:

- **Entrada propia:** login de la aplicación; sigue funcionando siempre, intacto.
- **Entrada SSO:** la identidad que Caddy reenvía desde Authelia.

No es 2FA. El usuario se llama **igual en todas las aplicaciones**, sin tablas de equivalencias. Normalizar el nombre (recortar espacios y minúsculas) antes de buscarlo o crearlo.

## 2. Quién hace qué

| Agente | Usuario |
|---|---|
| Código de las dos vías, puente SSO y arranque del admin | Dar de alta la ruta en el panel de **caddy-admin** |
| Leer `CADDY_IP` de `agent-shared.env` | Escribir la contraseña del admin la primera vez |
| **Entregar la lista de rutas de entrada** con sus datos para Caddy | — |

**Al terminar, entregar siempre la lista de rutas por las que se entra a la aplicación**, aunque solo sea una. Para cada una: nombre, subdominio/host, upstream y modo de autenticación. Esa lista es la que el usuario pega en caddy-admin. Si hay más de una entrada (API, WebDAV, etc.), indicar también cuáles quedan **fuera** del SSO.

## 3. Configuración

- `CADDY_IP` en `../agent-shared.env`: IP **exacta** del proxy que autentica (`/32`), nunca una subred de la red Docker. Vacía = SSO desactivado; queda solo el login propio.
- **Quién la pone:** el usuario, una vez, en el fichero compartido. El agente la lee de ahí; **no la adivina ni la descubre por su cuenta**.
- **Si Caddy cambia de máquina:** se actualiza solo ese valor en `agent-shared.env` y se reinicia el servicio para que lo lea de nuevo. No se toca código y **no se ensancha a una subred** para "evitar el problema": eso es precisamente lo que permite suplantar la identidad.
- Declarar la variable en el `environment:` del compose: añadirla solo al `.env` no basta. Recrear el contenedor (`docker compose up -d`).
- No publicar el puerto de la app al host: solo acceso desde la red Docker.

## 4. Orden de decisión en `require_auth`

1. Token/cookie propio válido → usuario local, como hasta ahora.
2. Sin sesión, cabecera `Remote-User` recibida desde `CADDY_IP` **y ese usuario existe en la aplicación** → autenticar como ese usuario, sin pedir contraseña.
3. Cabecera `Remote-User` de confianza pero usuario inexistente → **no crearlo**; caer al login propio de la aplicación.
4. En cualquier otro caso → 401.

Antes de fiarse de la cabecera, comprobar la IP de origen. Ignorar `Remote-User` si viene de otra IP y no fiarse de cabeceras `X-Forwarded-*` que envíe el cliente.

## 5. Usuarios que llegan por SSO

**Authelia autentica; la aplicación decide quién entra.** El SSO **nunca crea usuarios**.

- Ante `Remote-User: juan`, la aplicación comprueba si `juan` existe como usuario local.
- **Existe** → entra con esa identidad, sin pedir contraseña. Se usan sus permisos y su configuración de la app.
- **No existe** → se muestra el login propio de la aplicación. No se crea `juan`, no se le asigna contraseña y no se le da acceso.
- Por tanto, los usuarios que deben entrar por SSO tienen que estar dados de alta previamente en la aplicación (por el administrador o por el proceso que corresponda). Pueden ser usuarios con contraseña local o usuarios marcados como "solo SSO".
- Un usuario "solo SSO" es el que existe en la app pero no tiene contraseña local: Authelia lo autentica y el formulario local le está cerrado. No se genera ninguna contraseña, ni aleatoria ni fija.
- No hay tablas de equivalencias: el nombre es el mismo en Authelia y en la aplicación. Normalizar (recortar y minúsculas) antes de comparar.

## 6. Puente SSO

`POST /api/v1/auth/sso-login`: solo devuelve la sesión normal de la app (JWT/cookie) si el usuario de `Remote-User` **existe** en la aplicación y la petición viene de `CADDY_IP`. Si no existe, no crea nada y devuelve fallo. El frontend al arrancar:

1. ¿Sesión guardada válida? → entrar.
2. Si no → llamar al puente; si devuelve sesión → entrar sin mostrar login.
3. Si falla (cabecera ausente, IP no fiable o usuario inexistente) → mostrar el login local de siempre.

Cookies con `HttpOnly`, `Secure` y `SameSite`; comprobar el origen. No registrar cabeceras ni tokens en logs.

## 7. Primer arranque: contraseña del administrador

Requisito de producto; aplica también aunque el SSO esté desactivado.

- Si no existe administrador, la **pantalla de login** pide crear su contraseña.
- La escribe el usuario y se guarda hasheada. Ningún valor generado por el agente.
- Hasta completarlo, ninguna otra ruta de la app está disponible.
- Idempotente: no se puede saltar por SSO; si arrancan dos instancias a la vez, solo una crea el administrador.

## 8. Caddy (lo aplica el usuario, lo describe el agente)

- Ruta normal: `<app>.<dominio>` → `auth=none`, upstream de la app.
- Ruta SSO: `<app>-sso.<dominio>` → `auth=authelia`, **mismo upstream**.
- Datos para el alta en caddy-admin: nombre `<App> SSO`, modo subdominio, host `<app>-sso`, upstream y auth `authelia`.
- No editar la configuración de Caddy a mano.

## 9. Excluidos del SSO

WebDAV, API keys y clientes sin navegador conservan su autenticación actual. La ruta SSO es solo para usuarios con navegador.

## 10. Verificación

- Sin `Remote-User` → 401.
- Con `Remote-User` desde `CADDY_IP` y usuario existente → entrada directa, sin contraseña.
- Con `Remote-User` desde `CADDY_IP` y usuario inexistente → muestra el login local; **no se crea ningún usuario**.
- Con `Remote-User` desde otra IP → 401.
- Login local sigue funcionando.
- Primer arranque pide contraseña admin y bloquea el resto hasta crearla.
- Suite de tests en verde.
