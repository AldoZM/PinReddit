# Investigación: menús de inicio para inspirar el de PinDungeon Daily

Fecha: 2026-11-26.
- **Imágenes:** están en `referencias/`. Son miniaturas de videos de YouTube; los enlaces a cada video están en `referencias/fuentes.json`. Solo sirven de referencia interna, no se usan en el juego.
- **Para verlas todas grandes:** abrir `referencias.html`.

## Lo que hay hoy

`pindungeon-daily/src/client/splash.html` es la tarjeta que se ve en el feed de Reddit.
- Lleva a Rubi riendo, el título en fuente del sistema, el texto "Tech test", un saludo y los botones **Play** y **Old test table**.
- Tiene que ser ligera (sin three.js) y caber en una tarjeta de 400×320 en el celular.
- Se usa con el dedo.

## Referencias, una por una

### Pinball (lo más cercano)

1. **Xenotilt** (`xenotilt.jpg`):
   - el logo grande a la izquierda;
   - el menú a la derecha está dentro de un **panel de máquina**: marco metálico con pantalla verde tipo matriz de puntos y opciones en recuadros (Start Game, Leaderboards, Codex, Options, Quick Guide, Credits);
   - el fondo es una ilustración (fuego y balas).
   - **Para nosotros:** ya tenemos el marcador de matriz de puntos y el tablero ilustrado del juego. El menú puede ser **el mismo marcador** mostrando las opciones.
2. **Demon's Tilt** (`demons_tilt.jpg`): logo metalero, y a la derecha una pantalla de máquina que solo dice "PRESS A". Es el "modo de espera" (attract mode) de las máquinas reales.
3. **Pinball FX** (`pinball_fx.jpg`): un salón de arcade en 3D con las máquinas alrededor, y el menú es pasear entre ellas. Es caro de hacer y no cabe en una tarjeta del feed.

### Juegos de bolitas que rebotan (pachinko y roguelike)

4. **Balatro** (`balatro.jpg`):
   - **un logo gigante en pixel** en el centro, sobre un fondo animado de remolino;
   - abajo una fila de **botones gordos de colores** (Play grande en azul, Options naranja, Quit rojo, Collection verde);
   - perfil a la izquierda e idioma a la derecha.
   - Es el más claro para usarse con el dedo.
5. **Ballionaire** (`ballionaire.jpg`):
   - fondo de doodles en un solo color;
   - logo gordo y brillante;
   - **la mascota parada encima del logo**, animada;
   - el menú en texto abajo (Play, Options, Quit), y **Profile** y **Unlocks (7)** arriba a la derecha (lo que llevas desbloqueado).
6. **Peglin** (`peglin.jpg`): fondo oscuro, logo con la mascota (el goblin) y una lista simple (New Game, Encyclopedia, Options, Credits, Quit).
7. **BALL x PIT** (`ball_x_pit.jpg`): la escena del juego de fondo (el pozo), y el logo con una lista chica arriba a la izquierda.

### Pixel art y calabozos

8. **Enter the Gungeon** (`enter_the_gungeon.jpg`): escena pixel con el castillo y una calavera brillante, el logo al centro y el menú en texto chiquito abajo a la izquierda.
9. **Darkest Dungeon** (`darkest_dungeon.jpg`): cielo rojo con la silueta del castillo, logo gótico y **un solo botón** (Campaign). Es el más directo.
10. **Dead Cells** (`dead_cells.jpg`): ilustración pixel del castillo al atardecer, logo arriba a la izquierda y lista debajo.
11. **Stardew Valley** (`stardew_valley.jpg`): el logo en un letrero de madera y **4 botones de madera en pixel** (New, Load, Co-op, Exit). Los botones combinan con el mundo del juego.
12. **Shovel Knight** (`shovel_knight.jpg`): fondo negro, logo y lista con una flecha que marca la opción, como en el NES.
13. **Celeste** (`celeste.jpg`): la montaña de fondo y una lista con un ícono por opción (Climb, Options, Credits, Exit).
14. **Hotline Miami** (`hotline_miami.jpg`): texto neón que se mueve y tiembla.
15. **Vampire Crawlers** (`vampire_crawlers.jpg`): ilustración grande del personaje y una fila de botones abajo.
16. **The Binding of Isaac** (`binding_of_isaac.jpg`): dibujo en papel y "PRESS START".
17. **Pizza Tower** (`pizza_tower.jpg`): el título es un cuarto donde el personaje camina, con televisiones que son las opciones.

## Lo que se repite

- **El logo es lo más grande de la pantalla,** casi siempre en el estilo del juego (pixel, metal o caricatura).
- **La mascota sale en el menú** y casi siempre se mueve (Ballionaire, Peglin, Pizza Tower, Vampire Crawlers).
- **Pocas opciones,** y la de jugar es la más grande o la primera. Darkest Dungeon solo tiene una.
- **El fondo está vivo:** remolino (Balatro), fuego (Xenotilt), escena del juego (BALL x PIT, Gungeon) o el modo de espera de las máquinas (Demon's Tilt).
- **Los botones son del mundo del juego:** madera en Stardew, panel de máquina en Xenotilt, fichas de colores en Balatro.
- **Lo que llevas va arriba en una esquina:** Profile y Unlocks en Ballionaire, Profile en Balatro.

## Qué se puede aplicar a PinDungeon Daily

- Logo "PINDUNGEON DAILY" grande en pixel, con la misma letra y los colores del tablero del juego (dorado con sombra roja), en vez de la fuente del sistema.
- Rubi encima o junto al logo, burlándose (con las caras animadas que ya existen).
- Un botón **PLAY** grande y gordo para el dedo, en pixel. Lo demás, chico.
- El menú dentro del **marcador de matriz de puntos** o del **tablero de la máquina** (como Xenotilt y Demon's Tilt), porque ya los tenemos dibujados en código.
- **Fondo vivo** sin three.js: el muro del calabozo con las antorchas del tablero, o una bola que rebota dibujada en canvas 2D.
- **Arriba en una esquina,** lo del día: la mesa de hoy, la racha y el récord (cuando existan).

## Propuestas de dirección (para elegir)

- **A. La máquina:** la tarjeta es el frente de la máquina de pinball. Arriba va el tablero con el título y Rubi, y abajo el marcador de puntos con "PRESS START" parpadeando y las opciones. Se parece a Xenotilt y Demon's Tilt, y reutiliza lo que ya está dibujado en el juego.
- **B. Portada de Balatro:** logo gigante en pixel sobre un fondo animado (el calabozo con antorchas), Rubi a un lado y una fila de botones gordos abajo (PLAY grande, y luego bolas y récords).
- **C. Calabozo minimalista:** como Darkest Dungeon. Fondo oscuro del calabozo, logo, Rubi y un solo botón PLAY, con el récord y la racha pequeños arriba.

## Fuentes

- Videos de cada imagen: `referencias/fuentes.json` (búsquedas de YouTube "<juego> main menu title screen").
- [Game UI Database](https://www.gameuidatabase.com/): más de 55,000 capturas de interfaces de juegos ([80.lv](https://80.lv/articles/game-ui-database-2-0-has-been-released)). Bloquea las descargas automáticas; sirve para buscar a mano con el filtro "Main Menu".
- [GamesRadar: el valor de los menús principales](https://gamesradar.com/the-hidden-value-of-video-game-main-menus-and-the-design-secrets-that-compel-you-to-hit-play).
- [Punished Backlog: mejores pantallas de inicio](https://punishedbacklog.com/best-video-game-start-screens/): una pantalla llena de distracciones le quita fuerza a "Start Game".
- [Digital Pinball Fans: menús de selección de mesa](https://digitalpinballfans.com/threads/pinball-arcade-interface-time-for-an-overhaul.1219/post-17931): que se pueda escoger y jugar sin pasar por dos menús.
