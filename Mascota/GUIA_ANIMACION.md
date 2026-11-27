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
  - `boca`: quedó vacía. **La boca no se anima** (decisión de Aldo, 2026-11-26).
- **Etiquetas (tags):**
  - `reposo`: cuadro 1, 1000 ms;
  - `parpadeo`: cuadros 2 a 4, de 45, 90 y 45 ms.
- **Caras sin parpadeo:** la 02, la 10 y la 12. Tienen un solo cuadro y solo la etiqueta `reposo`.
- Al lado va un `_vista_previa.gif` con el parpadeo: dos sueltos y uno doble. Las caras sin parpadeo tienen un GIF quieto.
- **Para editar:** se cambian los pixeles en Aseprite y se guarda. Después se corre `herramientas/animacion/export_from_aseprite.py`, que rehace el sheet y los GIF sin tocar los `.aseprite`. **No correr `export_all.py`:** genera todo desde los PNG y borra los retoques.

## Muestras

1. **`rubi_04_neutral`** (2026-11-25): la primera muestra.
   - La boca media y la abierta salieron de la línea de la boca cerrada: 7 pixeles de ancho, centradas en x=40 y y=53.
   - **Corrección de Aldo:** el labio de arriba no se mueve. La línea de la boca cerrada (y=53) queda fija y solo baja la parte de abajo: la media mide 2 filas y la abierta 4, con la lengua.
   - Los ojos medio cerrados y cerrados se dibujaron encima de los ojos de Aldo, y él los aprobó.
   - Se generó por script. De aquí en adelante se corrige a mano en Aseprite.
   - **Retoque de Aldo en el sheet** (cuadro 7, boca abierta, 11 pixeles): de 4 filas pasó a 3.
     - La lengua quedó justo debajo del labio de arriba, a 5 pixeles de ancho.
     - Abajo cierra una fila de 5 pixeles de contorno.
     - Se quitó la fila de abajo, que hacía la boca en forma de "D".
   - El `.aseprite` y el GIF se rehicieron con su boca, y el sheet sale idéntico al que él editó.

2. **Parpadeo de las demás caras** (2026-11-25):
   - **Las bocas las anima Aldo.** Primero se generaron bocas con las reglas de la 04, pero él decidió animarlas él mismo. Los cuadros de hablar (5 a 8) quedan con su cara sin cambios y la capa `boca` vacía, salvo en la 04.
   - **Sheet para editar:** `rubi_caras_animacion_sheet.png`, de 640×1120.
     - Hay una fila por cara: 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 15 y 16.
     - Cada fila tiene los mismos 8 cuadros que la 04.
   - **Ojos normales** (03, 05, 06, 07, 08, 09, 11 y 16):
     - se borran el blanco, el iris y las pestañas pegadas al ojo, sin tocar los contornos que pegan con el pelo;
     - el medio párpado baja hasta la mitad del ojo;
     - el cerrado es una línea sobre el párpado de abajo.
   - **Ojos grandes** (01, 02 y 15):
     - se borra el ojo entero, con su contorno rellenado;
     - se conservan las orillas que también son contorno del pelo o del fondo;
     - se quitan los pedazos sueltos de menos de 10 pixeles;
     - el párpado es una curva suave sin huecos, de 2 pixeles de grueso al centro y de 1 en las puntas;
     - en el medio párpado es un arco a media altura y en el cerrado una "U" un poco abajo del centro.
     - Con el método de los ojos normales quedaban puntos sueltos y líneas cortadas.
   - **Sin parpadeo:** la 10 (lentes) y la 12 (ya ríe con los ojos cerrados).
   - La 13 y la 14 no se animaron porque repiten la 01 y la 02.
   - Los GIF de vista previa solo muestran el parpadeo.

3. **Retoques de Aldo al parpadeo** (2026-11-26):
   - Se comparó cada capa y cada cuadro contra el respaldo de antes (`herramientas/animacion/respaldo_antes_retoque/`).
   - **Sin cambios:** 01, 02, 07, 10, 11 y 12.
   - **03 burlona:** en los cuadros 2 a 4 borró de la capa `cara` lo que quedaba del contorno de arriba del ojo abierto (de 22 a 25 pixeles por cuadro), que asomaba encima del párpado.
   - **15 curiosa:**
     - en los cuadros 2 a 4 alargó la línea de las pestañas en diagonal (38 a 47 pixeles);
     - el ojo cerrado lo redibujó como una curva con sus pestañas, más gruesa.
   - **05 mirada fija:**
     - al medio párpado y al cerrado les agregó las puntas del delineado en las esquinas de afuera;
     - parte del trazo quedó en la capa `boca`, sin problema, porque las capas se juntan al exportar.
   - **16 dulce:**
     - el medio párpado es una línea más gruesa y más larga;
     - limpió pixeles sueltos de la orilla del pelo en todos los cuadros.
   - **04, 06, 08 y 09:** limpió pixeles sueltos de la cara base en todos los cuadros (de 1 a 12 pixeles), como puntos de fondo junto a la chamarra o el pelo.
   - **Sin parpadeo:** Aldo decidió que la 02 y la 12 no parpadean. La 10 ya no tenía parpadeo. Se dejaron con un solo cuadro.
   - **A la 16 le faltaba la etiqueta `reposo`;** se volvió a poner.
   - El sheet nuevo mide 320×1120 (4 cuadros por fila) y sale de `export_from_aseprite.py`. Se comprobó que cada cuadro es idéntico a lo que Aldo dejó en sus capas.
   - **Limpieza del contorno del pelo** (pedido de Aldo):
     - se quitaron de la capa `cara`, igual en todos los cuadros, los pixeles grises y crema que estaban solos en la línea negra del pelo o en sus puntas: 125 en las 14 caras;
     - si el pixel tocaba el fondo, se borró; si estaba dentro de la línea, se pintó del negro de al lado;
     - los dorados del broche y de los aretes no se tocaron.

## Lo que se aprendió de los retoques de Aldo

- **Menos es más.** Al hablar, la boca abierta crece apenas 1 fila más que la media. La diferencia entre cuadros es chica: lo que se lee es el ritmo, no el tamaño.
- **Bocas de 80×80, tamaños base:**
  - cerrada: 1 fila de 7;
  - media: 2 filas (7 y luego 5);
  - abierta: 3 filas (7 de contorno, 7 con 5 de lengua adentro y 5 de contorno).
- **La lengua se ve en cuanto se abre:** va pegada al labio de arriba, no al fondo de la boca.
- **Parpadeo: al bajar el párpado se borra todo el contorno de arriba del ojo abierto,** también el que está en la cara base. Si queda, asoma encima del párpado (03).
- **El ojo cerrado conserva las pestañas y el delineado:** la línea del párpado lleva sus pestañas y las puntas de las esquinas, no es una "U" lisa (05 y 15).
- **El medio párpado es una línea firme,** más gruesa que un pixel y del largo del ojo (16).
- **No todas las caras parpadean:** cuando la expresión ya tiene los ojos cerrados o muy marcados (12 riendo, 02 boba, 10 con lentes), se queda quieta.
- **Antes de animar, la cara base se limpia:** pixeles sueltos de fondo junto al contorno.
- **El contorno del pelo es negro, sin pixeles grises ni crema sueltos** en la línea o en las puntas. Quedaron de pasar la ilustración a pixel; Aldo los señaló el 2026-11-26 y se quitaron de las 14 caras.
- **El labio de arriba no se mueve;** solo baja la mandíbula.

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
