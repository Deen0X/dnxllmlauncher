# Excepciones DNX (solo bajo petición)

Este fichero se carga **únicamente** cuando el usuario pide explícitamente los controles «Kitt» o «LED». No forman parte del estilo general y no se añaden "porque sí".

## Regla común

Aunque sean especiales, siguen usando tokens de `tokens.md`: colores del acento del tema, radios del tema y movimiento con las curvas del sistema. Se documentan como **excepción local**, no como patrón a replicar en otras pantallas.

## Kitt Scanner

- Barra luminosa oscilante estilo Knight Rider.
- Contenedor alargado con superficie sutil del tema.
- Luz: degradado que se desplaza de ida y vuelta, teñido con el acento.
- Sin `DropShadow` propio salvo que el usuario lo pida: usar elevación del tema.

## Indicadores LED

- Estado binario u ordinal.
- Forma: círculo o cuadrado redondeado con el radio del tema.
- Apagado: trazo sutil, relleno transparente.
- Encendido: relleno de acento, sin glow adicional por defecto.

## Checklist para excepciones

- [ ] ¿El usuario lo ha pedido expresamente?
- [ ] ¿Usa tokens en vez de hex?
- [ ] ¿Está aislado en un componente, no repetido en cada página?
- [ ] ¿Light / Dark / HighContrast siguen funcionando?
