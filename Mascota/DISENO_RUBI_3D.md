# Diseño: Rubi en 3D low poly

Fecha: 2026-11-26. Estado: borrador para que Aldo lo apruebe.

## Para qué

Rubi es la mascota de PinDungeon Daily y es burlona: se ríe cuando al jugador le va mal y se enoja cuando le va bien. Hasta ahora solo existe en 2D (ilustraciones y caras en pixel). Aldo la quiere en 3D low poly para que **se mueva dentro del juego** y para **tenerla en poses**.

En el juego vive en una esquina con su propia cámara de frente y reacciona a dos momentos:

- **Pierdes la bola:** se ríe.
- **Haces récord:** se enoja.

El resto del tiempo está en reposo y parpadea.

## Metas

1. Un modelo low poly de Rubi que se reconozca como la de `Rubi/ilustraciones/rubi_pose_t_y_a.webp`: proporciones chibi, pelo rosa en picos, chamarra roja abierta, top rojo con llave, short negro con cinturón de llaves, medias a rayas azul y negro, botas negras de plataforma con hebilla dorada y bolsa dorada de candado.
2. La cara es el dibujo de Aldo, no uno modelado: una textura que se cambia por expresión, sacada de sus caras de `Rubi/pixel/caras/` y del parpadeo de `Rubi/animacion/`.
3. Esqueleto humanoide sencillo y tres animaciones: `reposo` (en ciclo), `risa` y `enojo`.
4. Un `.glb` que el juego carga con el mismo `GLTFLoader` que ya usa.
5. **En el celular:** busto en el tablero ilustrado de arriba, a la izquierda. El título se recorre a la derecha y se hace más chico.
6. **En la computadora:** cuerpo entero a un lado de la mesa.
7. Un récord por jugador guardado en el servidor, para saber cuándo se enoja.

## Lo que no entra (por ahora)

- **Animar la boca o sincronizarla con voz:** se descartó el 2026-11-26. La boca solo cambia cuando cambia la expresión.
- **Física de pelo o de ropa.**
- **Más reacciones** que las tres de arriba.
- **Usarla en la pantalla de inicio o en el GAME OVER.** El modelo y sus poses lo permiten, pero se decide después.
- **Tabla de puntajes visible.** Solo se guarda el récord personal.

## Lo que no puede pasar (aunque funcione)

- Que la cara no sea la de Aldo, o que se redibuje en vez de salir de sus pixeles.
- Que tape la mesa o el marcador en el celular.
- Que baje los cuadros por segundo del juego en el celular.
- Que se mueva de más. La regla de las caras aplica: menos es más (`GUIA_ANIMACION.md`).
- Que copie arte de otro juego o personaje.
- Que se vea de otro estilo que el resto del juego, por ejemplo liso y con sombras suaves junto a una mesa en pixel art.

## Restricciones

- **Fecha:** el hackathon cierra el **2026-12-08 a las 6:00 pm**, hora del Pacífico.
- **Plataforma:** Devvit Web dentro de Reddit. La mayoría juega en el celular y la vista es angosta y baja. El juego usa three.js 0.187 y Vite. También hay un build para itch.io sin servidor de Devvit.
- **Herramientas:** Blender 5.2 de Steam (`C:\Program Files (x86)\Steam\steamapps\common\Blender`) y Aseprite 1.3.18 (`E:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe`, con el MCP de pixel-plugin).
- **Acomodo actual de la pantalla** (`juegoGemini.js`, función `acomodar`): de arriba a abajo van el tablero ilustrado, el marcador y la mesa, todos del mismo ancho. El tablero mide 128 px lógicos de ancho y de 28 a 44 de alto, según lo que sobre. En un celular normal queda en 28 (unos 80 px reales). El título PINDUNGEON ocupa 118 de los 128 px.
- **Eventos del juego:** salen de `table.events` y pasan por `efecto(ev)` en `juegoGemini.js`. La bola perdida es `ev.kind === "drain"` y el fin de partida es `"game_over"`. Para probar desde la consola: `window.__efecto({ kind: "drain" })`.
- **No existe récord:** el servidor (`src/server/routes/api.ts`) hoy solo tiene `/telemetry`.
- **Rendimiento:** el juego mide los cuadros por segundo en `window.__stats` y los manda por telemetría.

## Enfoques que se consideraron

1. **Claude la modela en Blender con scripts de Python** y la compara por fases contra la referencia. El esqueleto y las animaciones también van por script, como en ModeladoV y en `YChroma/tools/blender/char_build.py`.
   - A favor: se repite y se ajusta con medidas, y el low poly se presta para scripts.
   - En contra: el pelo y las manos cuestan varias vueltas.
2. **AGY la modela y Claude revisa.** Sigue el reparto de los mapas, pero tiene más vueltas de revisión, y en el fondo de arcade AGY ya metió arte copiado.
3. **Herramienta de IA de imagen a 3D más Mixamo.** La primera forma sale rápido, pero la malla hay que rehacerla para que sea low poly y Mixamo pide subir el modelo a un servicio de afuera.

**Elegido por Aldo: el 1.**

## Lo que decidió Aldo

- Modelo low poly, para que se mueva en el juego y para tenerla en poses.
- Formato `.glb`.
- En una esquina de la pantalla, con su propia cámara.
- Se ríe cuando pierdes la bola y se enoja cuando haces récord.
- **Celular:** busto. **Computadora:** cuerpo entero.
- **Celular:** opción A. Rubi va a la izquierda del tablero ilustrado y el título a la derecha, más chico.
- La modela Claude con scripts (enfoque 1).
- La animación de la boca queda descartada.

## Lo que propuso Claude (Aldo puede corregirlo)

- **Estilo PS1:** pocas caras, texturas en pixel art de baja resolución, filtro sin suavizar (`NearestFilter`) y sin mipmaps. Las sombras se pintan en la textura y el material no usa luces (`MeshBasicMaterial`). Así combina con el pixel art y es lo más barato en el celular.
- **Presupuesto:** de 2,000 a 4,000 triángulos en total. Una textura del cuerpo de 256×256 con la paleta de las caras (`Rubi/pixel/rubi_caras_paleta.gpl`) y aparte la textura de la cara.
- **Proporciones:** las de la pose T y A. La cabeza con el pelo mide cerca de un tercio de la altura y las botas son grandes.
- **Qué se modela y qué se pinta:**
  - se modelan el pelo (de 12 a 16 picos), el broche de cerradura del pelo, la chamarra abierta con el cuello levantado, las botas con plataforma y la bolsa de candado;
  - se pintan en la textura el top con la llave, el cinturón de llaves, la gargantilla, las rayas de las medias, las hebillas, los cierres de la chamarra y los aretes.
- **Vista de lado y de espalda:** no hay referencia. Se modelan con lo más sencillo que cuadre con el frente, y se le muestran a Aldo como render del modelo gris para que las corrija antes de pintar.
- **La cara:**
  - es un parche plano o casi plano al frente de la cabeza, con su propia textura y su UV;
  - el fleco en 3D tapa la orilla de arriba, como en sus dibujos;
  - cada textura sale **1 a 1 de sus pixeles**, sin escalar: se recorta de su cara de 80×80 la zona de piel con ojos, cejas, nariz, boca y rubor. Los mechones que cruzan la cara se cubren con piel, porque el fleco ya es geometría;
  - Aldo retoca los recortes en Aseprite antes de usarlos.
- **Qué cara va con cada animación:**
  - `reposo`: la 04 neutral, con el parpadeo de su `.aseprite` (cuadros de 45, 90 y 45 ms, cada 2 a 5 segundos al azar);
  - `risa`: la 12 riendo, que ya tiene los ojos cerrados;
  - `enojo`: la 07 molesta, con su parpadeo.
  - Los recortes de la 04 y la 07 salen de los `.aseprite` que Aldo está retocando, así que esa parte espera a que termine. El modelo y el esqueleto no esperan.
  - Al perder la última bola solo se ríe una vez: `drain` dispara la risa y `game_over` no agrega otra.
- **Animaciones:**
  - `reposo`: ciclo de 2 a 4 s. Respira con un movimiento muy chico del pecho y los hombros y se balancea apenas;
  - `risa`: cerca de 1.2 s. Echa la cabeza un poco atrás y rebotan los hombros, como en la cara 12, y vuelve al reposo;
  - `enojo`: cerca de 1.2 s. Hace una anticipación corta, se cruza de brazos o aprieta los puños y ladea la cabeza, y vuelve al reposo;
  - los tiempos y las curvas siguen las skills de animación instaladas (timing, anticipation, slow-in-out);
  - si llega otra reacción mientras dura una, la nueva reemplaza a la anterior.
- **Esqueleto:** unos 20 huesos: `root`, `hips`, `spine`, `chest`, `neck`, `head` y, por cada lado, `shoulder`, `upper_arm`, `forearm`, `hand`, `thigh`, `shin` y `foot`. Las piezas rígidas (botas, bolsa, broche) van pegadas a un solo hueso. Como máximo, 4 huesos por vértice (lo que aguanta three.js).
- **Cuándo es celular y cuándo computadora:** no depende del tipo de dispositivo sino del espacio.
  - Si a un lado de la mesa sobran al menos unos 160 px reales, sale de cuerpo entero a la izquierda de la mesa, parada a la altura de abajo, y el tablero se queda como está hoy.
  - Si no, sale como busto en el tablero, con el acomodo A.
- **Cómo se dibuja:**
  - a la misma densidad de pixeles que la mesa (288 px lógicos a lo ancho), y luego se amplía sin suavizar;
  - fondo transparente;
  - cámara fija de frente;
  - el busto se encuadra como sus retratos de 80×80, con la cabeza ocupando cerca de dos tercios del cuadro.
- **El récord:**
  - se guarda por usuario en el Redis de Devvit, con `GET` y `POST` en `/api/best`;
  - el cliente lo pide al empezar;
  - Rubi se enoja una sola vez por partida, en el momento en que `table.score` pasa el récord, y solo si ya había uno mayor que 0. Así no se enoja en la primera partida de todas;
  - el récord nuevo se guarda al terminar la partida;
  - si la API no responde (por ejemplo en el build de itch.io), se usa `localStorage`.
- **Archivos:**
  - scripts en `Mascota/herramientas/3d/`, en inglés y con comentarios breves;
  - el modelo en `Mascota/Rubi/3d/` (`rubi.blend`, `rubi.glb`, texturas y renders de revisión);
  - la copia del juego en `pindungeon-daily/public/assets/personajes/rubi.glb`;
  - en el juego, un módulo nuevo en `src/client/pinball/` que carga el modelo, tiene su escena, su cámara y su `AnimationMixer`, y expone `reaccion("risa" | "enojo")`.

## Revisiones de Aldo

Las caras salen de su diseño, así que hay cuatro puntos donde Aldo ve el resultado antes de seguir. Las imágenes se muestran grandes, una por fila y centradas en la pieza.

1. **Modelo gris** de frente, de lado y de espalda, junto a la referencia: aprueba la silueta y corrige el lado y la espalda.
2. **Modelo pintado y recortes de la cara:** retoca los recortes en Aseprite.
3. **Las tres animaciones** en video, abierto en Edge.
4. **Capturas del juego** en el celular (busto y tablero nuevo) y en la computadora (cuerpo entero).

## Lo que se deja a quien lo construya

- La topología exacta y cuántos triángulos lleva cada pieza, dentro del presupuesto.
- El tamaño del parche de la cara, mientras la textura salga 1 a 1 de los pixeles de Aldo.
- Cómo dibujarla en el juego: un segundo canvas con su propio renderer o el mismo renderer con otra vista. Lo que cuenta es que no baje los cuadros por segundo, medidos con `window.__stats` antes y después.
- El diseño del tablero con el acomodo A: el tamaño del título y si DAILY va abajo o junto. Aldo lo aprueba en la revisión 4.
- Las curvas y los tiempos finos de cada animación, dentro de lo de arriba.

## Cómo se comprueba

- Renders del modelo con la misma cámara que la referencia, comparados uno al lado del otro (la skill `blender-image-to-3d` trae los scripts de comparación por fases).
- El conteo de triángulos y huesos y el peso del `.glb`, que debe ser menor a 300 KB.
- El `.glb` cargado en three.js: las tres animaciones con su nombre, las texturas sin suavizar y el cambio de cara.
- En el juego: `window.__efecto({ kind: "drain" })` hace reír a Rubi, y un récord falso la hace enojarse.
- Capturas con Edge sin ventana a 375×667 (celular) y 1280×800 (computadora), y los cuadros por segundo antes y después.
