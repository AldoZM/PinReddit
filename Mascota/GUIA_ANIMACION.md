# Guía de animación de la cara de Rubi

Investigación del 2026-11-25 sobre cómo se animan la boca y la cara en los retratos de diálogo, y cómo se aplica a Rubi. Se anima en pixel art, cuadro por cuadro, como en PinDungeon (`PinDungeon/PixelArtClaude/COMO_HACER_PIXEL_ART.md`, sección 5).

## Lo que dicen las fuentes

### Dos maneras de mover la boca

- **Sincronía con la voz:** una forma de boca por cada grupo de sonidos.
  - Lo clásico son las 9 bocas de Preston Blair: A/I, E, O, U, C/D/G/K, F/V, L/Th, M/B/P y reposo. Los estilos sencillos usan 5 o 6, porque juntan la E con la A/I y quitan L/Th.
  - Disney usaba 12 posiciones y Oculus Lipsync usa 15. Según el estilo, van de 5 a 20.
  - Solo tiene sentido si hay voz grabada.
  - Los sonidos son fonemas y las bocas que se ven son visemas. Varios sonidos comparten la misma boca.
- **Boca que aletea mientras sale el texto:** es lo más común en los retratos de diálogo de los juegos. Mientras se escribe el texto se repite un ciclo de 2 o 3 bocas, y al terminar se cierra.

### Reglas para la boca

- **Abrir y cerrar con solo 2 cuadros se ve brusco.** Un cuadro intermedio suaviza el movimiento: cerrada, media, abierta.
- **Se arma por partes:** la cara queda fija y encima se cambian solo la boca y los ojos.
- **Que no tiemble:** la boca cerrada, la media y la abierta comparten las esquinas, la dirección de la mandíbula y la sombra. La nariz y la barbilla no se mueven entre cuadros.
- **Revisar a tamaño real y a la velocidad del diálogo.** Una boca abierta que se ve bien ampliada puede verse como un bloque que parpadea al tamaño del juego.
- **El tiempo del aleteo** se puede atar al largo del texto, con un margen ajustable, en lugar de a cada letra.
- **Con voz:** las vocales se sostienen, las consonantes son rápidas y la boca vuelve a reposo entre frases. A 12 cuadros por segundo cada boca dura al menos 2 cuadros.

### Lo demás de la cara

- **Las cejas y la cabeza actúan más que la boca.** En retratos chicos, mover una ceja o la cabeza 1 pixel comunica más que la boca sola.
- **Parpadeo:** medio párpado 45 ms, cerrado 90 ms, medio párpado 45 ms. Se repite a intervalos al azar para que no se vea mecánico.
- **Si se parpadea mientras habla,** los ojos y la boca van en capas separadas para que no choquen.
- **Velocidad de reposo:** de 4 a 8 cuadros por segundo (125 a 250 ms por cuadro).
- **En PinDungeon** ya se usan 180 ms para el reposo y la boca se abre con los cuadros `0, 1, 2, 1, 0`.

## Cómo se aplica a Rubi (propuesta)

- **Boca que aletea, no las 9 bocas.** A 80×80 y sin voz grabada, las 9 formas son trabajo que no se nota.
- **Por cada cara:**
  - 3 bocas (la cerrada original, una media y una abierta);
  - el ciclo `cerrada, media, abierta, media` a 90 ms mientras sale el texto;
  - el parpadeo al azar.
- **El interior de la boca** es del color del contorno, como en las caras de Aldo (la 01 y la 12). La lengua va en el rosa de la paleta.
- **Pendiente:**
  - movimiento de 1 pixel de cabeza o de cejas en reposo;
  - ciclo propio de carcajada para la cara 12, que ya tiene la boca abierta (la boca se abre más y los hombros rebotan 1 pixel).

## Cómo está armado el archivo de Aseprite

- **Carpeta:** `Rubi/animacion/`. Un `.aseprite` por cara, de 80×80, indexado con la paleta de las caras.
- **Capas:**
  - `cara`: la cara de Aldo sin cambios, en todos los cuadros;
  - `ojos`: solo en los cuadros del parpadeo. Tapa los ojos con piel y dibuja el párpado;
  - `boca`: solo en los cuadros de hablar. Tapa la boca con piel y dibuja la boca nueva.
- **Etiquetas (tags):**
  - `reposo`: cuadro 1, 1000 ms;
  - `parpadeo`: cuadros 2 a 4, de 45, 90 y 45 ms;
  - `hablar`: cuadros 5 a 8, de 90 ms cada uno.
- Al lado va un `_vista_previa.gif` que simula una línea de diálogo: reposo, parpadeo, hablar, cerrar y parpadeo.
- **Para editar:** se cambian los pixeles de la capa `ojos` o `boca` en su cuadro. La capa `cara` no se toca, para que la cara no tiemble.

## Muestras

1. **`rubi_04_neutral`** (2026-11-25): la primera muestra.
   - La boca media y la abierta salieron de la línea de la boca cerrada: 7 pixeles de ancho, centradas en x=40 y y=53.
   - **Corrección de Aldo:** el labio de arriba no se mueve. La línea de la boca cerrada (y=53) queda fija y solo baja la parte de abajo: la media mide 2 filas y la abierta 4, con la lengua.
   - Aldo aprobó los ojos (medio párpado y cerrados).
   - **Retoque de Aldo en el sheet** (cuadro 7, boca abierta, 11 pixeles): de 4 filas pasó a 3.
     - La lengua quedó justo debajo del labio de arriba, a 5 pixeles de ancho.
     - Abajo cierra una fila de 5 pixeles de contorno.
     - Se quitó la fila de abajo, que hacía la boca en forma de "D".
   - El `.aseprite` y el GIF se rehicieron con su boca, y el sheet sale idéntico al que él editó.

## Lo que se aprendió de los retoques de Aldo

- **Menos es más.** Al hablar, la boca abierta crece apenas 1 fila más que la media. La diferencia entre cuadros es chica: lo que se lee es el ritmo, no el tamaño.
- **Bocas de 80×80, tamaños base:**
  - cerrada: 1 fila de 7;
  - media: 2 filas (7 y luego 5);
  - abierta: 3 filas (7 de contorno, 7 con 5 de lengua adentro y 5 de contorno).
- **La lengua se ve en cuanto se abre:** va pegada al labio de arriba, no al fondo de la boca.
- **El labio de arriba no se mueve;** solo baja la mandíbula.
   - Los ojos medio cerrados y cerrados se dibujaron encima de los ojos de Aldo.
   - Se generó por script. De aquí en adelante se corrige a mano en Aseprite.

## Fuentes

- [Frameo: tabla de bocas para animación](https://frameo.ai/en/learn/animation-mouth-chart)
- [Adventure Creator: lip sync en retratos](https://adventurecreator.org/node/163)
- [CryEngine: fonemas y visemas](https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/1310741)
- [Meta: referencia de visemas de Oculus Lipsync](https://developers.meta.com/horizon/documentation/unity/audio-ovrlipsync-viseme-reference/)
- [RMCAD: lip sync en diálogo](https://www.rmcad.edu/blog/lip-sync-like-a-pro-dialogue-animation-performance/)
- [gamedev.net: retratos que hablan](https://gamedev.net/forums/topic/685274-talking-portrait-sprite-artist/)
- [Fire Emblem GBA: guía de retratos en pixel](https://fireemblemgba.com/resources/portrait-pixel-art/)
- [Depths: cuadros de parpadeo y de habla](https://github.com/jonathanvarro/Depths/issues/124)
- [matlu: retratos que hablan estilo JRPG](https://github.com/FilipMarzuki/matlu/issues/1679)
- [Pixel Asset Lab: guía de cuadros de animación](https://pikanim.com/resources/reference/animation-frame-guide)
