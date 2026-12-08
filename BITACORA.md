# Bitácora de PinReddit

## Estado actual (2026-11-22 noche, para seguir mañana)

PinReddit es la entrada de Aldo al hackathon **Reddit's Game of the Day 2026** (Devpost). Es un juego diario de pinball hecho a partir de **PinDungeon** (repositorio aparte: `AldoZM/PinDungeon`), y se trabaja en un repositorio aparte "para no tener todo revuelto" (Aldo). **La app se llama `pindungeon-daily`** y el juego, "PinDungeon Daily".

- **Repositorio:** https://github.com/AldoZM/PinReddit (privado). Local en la Mac: `~/Documents/Codigo Abierto/PinReddit`; en Windows: `C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit`. Sigue privado hasta que la mesa sea propia (ver "Ojo: propiedad intelectual").
- **Ramas:**
  - `main`: solo el README y el `.gitignore`.
  - `prueba-tecnica`: todo el trabajo. **La siguiente sesión empieza aquí.**
- **Lo de la sesión de la tarde-noche del 2026-11-22 (Windows) ya tiene commit y push** en `prueba-tecnica` (3 commits: el mapa 05 de AGY, la app y las bitácoras). Ver secciones 9 a 13: tablero ilustrado y animaciones del marcador, el mapa 05 de AGY jugable, vallas en los outlanes, luces y el build para itch.io.
- **Ya está hecho:**
  - la prueba técnica de la Mac (`prueba/`): mesa genérica en pixel art con toon, física de PinDungeon y riel con altura;
  - **la app de Devvit `pindungeon-daily` corriendo en Reddit** (subreddit de prueba r/pindungeon_daily_dev, versión v0.0.1.17 en adelante);
  - **dos mesas jugables:** la de Gemini (copia a Space Cadet; no se comparte) y **el mapa 05 "Metrópolis Nocturna" de AGY**, que ahora es la mesa por defecto. Se cambia tocando el tablero de arriba, con la tecla T o con `?mesa=gemini|nocturna`;
  - **tablero ilustrado arriba del marcador** (como el vidrio de una máquina) y **animaciones por nivel** en el marcador y en el tablero;
  - en el mapa 05: física base, las 3 rampas con paredes, el desviador del manifold, los portales del hotel y del metro, **vallas en los outlanes** (2 pasadas por bola) y **luces** (riel y bumpers);
  - las 50 bolas de PinDungeon que ruedan;
  - medido en el Pixel 9 Pro XL con la mesa de Gemini: **120 fps estables, carga en 0.5 s**. El mapa 05 falta medirlo en el celular;
  - **build para itch.io** (`npm run build:itch`) para que amigos prueben sin cuenta de Reddit (solo el mapa 05).
- **Todavía no se ha hecho:**
  - las 8 zonas del mapa 05 que faltan (ver sección 10);
  - el juego diario: semilla del día, tabla del día en Redis, compartir como comentario, racha;
  - el selector de bolas (diseño propuesto, falta que Aldo lo apruebe);
  - el README en inglés final, el video y la entrega.

## Sesión del 2026-11-25 (Windows): la mascota Rubi

Todo está en `Mascota/BITACORA.md` (secciones 5 a 8) y en `Mascota/GUIA_ANIMACION.md`:

- `Mascota/` quedó separada en `Rubi/` y `Referencias/caras_gatos/`;
- las 16 caras de Rubi están en pixel art de 80×80, sacadas del diseño de Aldo y retocadas por él en Aseprite;
- la guía de animación de la cara;
- el parpadeo de todas las caras.

## Sesión del 2026-11-26 (Windows): parpadeo retocado y Rubi en 3D

- La boca ya no se anima. Aldo retocó el parpadeo y la 02, la 10 y la 12 se quedan sin parpadeo (`Mascota/BITACORA.md`, sección 9).
- Rubi en 3D: diseño y plan en `Mascota/DISENO_RUBI_3D.md` y `Mascota/PLAN_RUBI_3D.md`. Aldo rechazó los primeros modelos y pidió investigar primero: `Mascota/INVESTIGACION_LOW_POLY.md`. Falta que elija la ruta.

## Sesión del 2026-11-26 y 27 (Windows): menú de inicio

- **Investigación y maquetas:** `MenuInicio/INVESTIGACION_MENU.md` y `MenuInicio/referencias.html`. Aldo eligió la opción A, estilo Balatro, sin Rubi en la portada.
- **Menú v1 ya en el juego** (resumen en `MenuInicio/DISENO_MENU.md`):
  - tarjeta del feed en canvas pixel art con PINDUNGEON;
  - la "O" es una bola al azar que cae, rebota y rueda;
  - pantallas BALLS (carrusel de las 50 bolas) y RECORD (récord local);
  - transición de diamantes entre pantallas y al entrar al juego;
  - intro con LOADING mientras carga la mesa;
  - botón MENU para volver a la tarjeta;
  - 27 pruebas, que pasan junto con los tipos, el lint y el build.
- **Menú v2, diseñado y con plan, sin empezar:** `MenuInicio/DISENO_MENU_V2.md` y `MenuInicio/PLAN_MENU_V2.md` (9 tareas). Incluye:
  - botón RANDOM;
  - publicar la mejor puntuación como comentario del jugador, en respuesta a un comentario fijado (regla de Reddit);
  - fuente arcade de PinDungeon;
  - bolas animadas, con brillo y con líquido en el menú;
  - líquido 3D en la mesa: esfera interior recortada por un plano.

## Sesión del 2026-11-27 (Windows): menú v2, 5 mesas diarias y sala arcade

- **Menú v2 hecho** (las 9 tareas de `MenuInicio/PLAN_MENU_V2.md`, con revisión final y 4 arreglos; detalle en `MenuInicio/DISENO_MENU.md`):
  - fuente arcade de PinDungeon (dorada en títulos, gris en lo demás);
  - bolas vivas en el menú y en la intro: cuadros, brillo y líquido en las 6 de vidrio;
  - RANDOM en BALLS (botón o tecla R);
  - SHARE MY BEST en RECORD: comentario del jugador (`runAs: USER`) en respuesta al comentario fijado del bot; permiso `reddit.scope: "user"`;
  - líquido 3D en la mesa (esfera recortada por un plano, burbujas y cosas que flotan).
- **Ya está en Reddit en playtest** (r/pindungeon_daily_dev, v0.0.1.29 en adelante). Falta probar SHARE con un post real.
- **Teclado en computadora:** Reddit pone el juego en un marco y el marco no toma el teclado hasta que el jugador hace clic. El juego se enfoca al hacer clic en la mesa. Mientras no tiene el teclado, sale un panel grande "CLICK TO PLAY" con los controles, solo en computadora (`(hover: hover) and (pointer: fine)`); en el celular nunca sale. La vista "Mobile" del simulador de Reddit es del desarrollador y empieza sola en móvil.
- **Lanzador:** 1400 a 1800 px/s (la física frena toda bola arriba de 1800) y la carga tarda 1.7 s en llegar a 100 %.
- **5 mesas en rotación diaria** (`src/shared/tables.ts`): al crear el post se guarda `postData.table` con la mesa del día (cambia a medianoche UTC) y el post se queda con ella. Orden: Crypt Table (gemini), Neon City (02), Space Station (03), Jungle Temple (04) y Night City (05). Los posts viejos, sin `postData`, siguen con Night City. En un post diario tocar el tablero ya no cambia la mesa; la tecla T y `?mesa=` siguen para probar.
- **Mapas 02, 03 y 04 de AGY jugables** con un lector propio (`pinball/mesaAGY.js`). Correcciones solo en la física, no en los generadores:
  - outlane izquierdo: la bola se quedaba para siempre en (50, 660) entre la guía del outlane, el poste del divisor y el inicio del embudo (19.4 y 20 px para una bola de 20). El poste no choca y el embudo empieza 6 px después;
  - outlane derecho: mide 17.4 px y la bola se acuñaba encima; se cierra con una rampa que la manda al inlane;
  - con la sonda (`node herramientas/sim_gemini.mjs 150 <mapa>`): 0 atorones y todos los lanzamientos llegan a la mesa.
- **Sala arcade de AGY en 3D** en pantalla ancha: el canvas cubre la ventana y la cámara ve más allá de la mesa, que queda en el mismo lugar. En pantalla angosta solo se ve la mesa. La copia del juego (`public/assets/fondo_arcade.glb`) sale de `herramientas/limpiar_fondo_arcade.py`, que cambia por arte propio la pantalla de Space Invaders (ahora un pinball), la de Pac-Man (mapa de calabozo con Rubi), el póster del marciano (bola sobre llamas) y el letrero de neón del marciano (paleta golpeando la bola). El archivo de AGY no se tocó.
- 68 pruebas; tipos, lint y build limpios.

## Sesión del 28 de noviembre: lanzador 0–100% y Skill Shot

Plan: `docs/superpowers/plans/2026-11-28-lanzador-0-100.md` (diseño en `docs/superpowers/specs/2026-11-28-lanzador-0-100-design.md`). Hecho en Windows, commits de `171c929` a `443c458`.

- **Lo hecho:**
  - Carga de 0 a 100% en 2 s; al 100% se queda lleno (`lanzador.ts`, módulo puro con 9 pruebas).
  - DMD: `HOLD TO LAUNCH` (táctil: `HOLD RIGHT`) alterna con `BALL N` cada 2.5 s; al cargar, pantalla `POWER  74%` con barra de 100 columnas, marcas de la franja y `0 / 50 / 100`; `SKILL SHOT!` dentro de la franja y `MAX POWER!` parpadeando al 100%. El HUD ya no dice `launch XX%`.
  - ~~Cajita pixel art junto al carril (`fx.js`)~~: cambiada el mismo día por los LEDs del riel (abajo); `fx.js` y `<canvas id="fx">` ya no existen.
  - Émbolo 3D (`plunger3d.js`): la cabeza baja hacia el jugador, el resorte se aplasta desde su extremo fijo, tiembla arriba de 85% y la bola baja con él (solo en el dibujo).
  - Skill Shot en la física: soltar entre 72 y 84% da `+1,500`, un intento por bola (el primer saque); `npm run test:fisica` lo prueba en las 5 mesas.
- **Piezas del émbolo por mesa (`__embolo`):**
  - `nocturna`: Plate, Rod, HandleKnob, Spring y el medidor (Face, Plate, Tick_0..4); no trae `PlungerKnob`. `bajadaMax` 26.
  - `gemini`: Collar, HousingPlate, Knob, Rod, RubberTip, Spring; no trae `Plunger_Red`. `bajadaMax` 24.6 (lo limita el largo del resorte).
  - `ciberciudad`, `espacio`, `templo`: Plate, Rod, HandleKnob, Spring. `bajadaMax` 26.
- **Medición (Chromium sin ventana, 1280×800):** 60 fps y peor cuadro de 16.8 ms antes y después en las 5 mesas. Mallas juntadas: 44/37/30/30/31 antes y 43/36/29/29/30 después (las piezas del émbolo ya no se juntan).
- **Simulación** (`sim_gemini.mjs 200 nocturna`): rebotes, rieles y drenajes iguales; la puntuación sube de 1,535,950 a 1,567,450 (21 Skill Shots).
- **LEDs de potencia en el riel** (pedido de Aldo: la barra en la pared de la máquina, siempre ahí pero discreta). Diseño `docs/superpowers/specs/2026-11-28-leds-riel-design.md`, plan `docs/superpowers/plans/2026-11-28-leds-riel.md`, commits `d874d7b` y `925dcc8`.
  - 20 LEDs (5% cada uno) sobre `Cabinet_SideRail_R` en las 5 mesas, del émbolo hacia arriba (`z 326 - i*9.5`); la altura y el color del riel se leen del modelo antes de `juntarFijas()` (`ledsRiel.js`). Qué LED va de qué color: `leds.ts`, puro, 6 pruebas.
  - Apagados: color del riel ×0.7, cada uno en un zócalo oscuro (riel ×0.3); los 3 de la franja (72–84%) en azul oscuro mientras la bola tiene su Skill Shot. Prendidos: verde, amarillo, naranja, rojo según su altura y cian en la franja; al 100% la fila parpadea; al acertar destellan cian/blanco 0.35 s.
  - Ajustes que hicieron falta al verlo: el zócalo (el LED amarillo desaparecía sobre el riel amarillo, y el cian lo haría en `ciberciudad`) y el emisivo convertido una vez más a lineal (la pasada de paleta compara en sRGB contra la paleta lineal: con color + emisivo salía blanco y solo emisivo salía tramado).
  - **Para revisar con Aldo:** en la vista de celular (390×844) el riel queda fuera del cuadro desde la mitad de la mesa hacia abajo, así que ahí los LEDs no se ven; en celular la barra `POWER` del DMD sigue siendo el medidor. En pantalla el naranja (71–95%) se ve casi tan rojo como el último LED (la mesa 3D muestra cada color de la paleta en su versión lineal).
  - Medición: 60 fps y peor cuadro de 16.7–16.8 ms en las 5 mesas, igual que antes; 95 pruebas.
  - **2026-11-30, LEDs redondos** (pedido de Aldo, al verlos en Reddit): cada LED es un domo (media esfera aplastada, radio 3.5) en un aro oscuro (cilindro de radio 4.6) con un punto de brillo arriba a la izquierda, gris apagado y blanco prendido. Aldo: "parece perfecto". En la vista Móvil de Reddit el riel sí cabe y los LEDs se ven (de 2 a 3 pixeles). Playtest v0.0.1.59.
- **Medallas de CRYPT TABLE:** se quitaron `Medal_1..3` (física y dibujo, `QUITADAS` en `mesaGemini.js`), commit `9086d34`; `prueba_piezas.mjs` lo prueba dentro de `npm run test:fisica`.
- **Para revisar con Aldo:** en `nocturna` el émbolo queda casi oculto por el medidor y los ticks ya traen color propio, así que el encendido apenas se nota.
- **Pendientes:** proyecto 2 (feedback de puntos: números flotantes, chispas, racha; el canvas `#fx` ya no existe) y proyecto 3 (objetos de bonus por logro y semilla del día, bola extra ganada).

## Sesión del 28 de noviembre: selector de mesas

Plan: `docs/superpowers/plans/2026-11-28-selector-de-mesas.md` (diseño en `docs/superpowers/specs/2026-11-28-selector-de-mesas-design.md`). Hecho en Windows después del lanzador, commits de `b405885` a `d818010`.

- **Lo hecho:**
  - PLAY abre una pantalla nueva: arriba el botón rojo del Daily (miniatura de la mesa del post, `TODAY: <MESA>` y `TODAY'S BEST` o `PLAY TO SET TODAY'S BEST`); abajo el carrusel `FREE PLAY` con la imagen de cada mesa a 2× y `BEST <n>` o `NO SCORE YET`; `◄ ►`, flechas del teclado y deslizar cambian de mesa; GO abre esa mesa; BACK y Escape regresan.
  - El juego escoge la mesa con `pickTable` (`menu/play.ts`): `?mesa=` (juego libre, para pruebas) > elección libre del menú > mesa del post (Daily) > mesa del día. El DMD avisa `FREE PLAY` o el nombre de la mesa del día.
  - Récords: el del Daily es por post y el del juego libre por mesa. RECORD dice `TODAY'S BEST · <MESA>` y SHARE MY BEST publica solo el del día. El título dice `TODAY'S BEST`.
  - Los nombres en inglés de las mesas viven en `shared/tables.ts` (`TABLE_NAMES`), los usan el menú y el DMD.
- **Claves nuevas del navegador:**
  - `pdd_jugar`: la elección del menú (`daily` o `free:<mesa>`); el juego la usa una vez y la regresa a `daily`.
  - `pdd_best:<postId>` (fuera de Reddit `pdd_best:<YYYY-MM-DD UTC>`): récord del Daily.
  - `pdd_best_mesa:<mesa>`: récord del juego libre.
  - `pdd_best` (el récord global de antes) ya no se lee ni se escribe. `pdd_last` y `pdd_games` cuentan todas las partidas.
- **Miniaturas:** `game.html?mesa=<mesa>&foto=1` descarga una toma limpia de 288×512 cuando el modelo ya cargó; `python herramientas/miniaturas.py <carpeta con las 5 tomas>` las baja a 36×64 en Endesga 32 y las guarda en `public/assets/mesas/`. En esta sesión las tomas se sacaron con Playwright sin ventana.
- **Acomodo:** no hizo falta mover nada; probado a 400×320, 1280×800 y 390×700.
- **Para revisar con Aldo:**
  - las miniaturas de CRYPT TABLE y NIGHT CITY quedan algo revueltas a 36×64;
  - en una tarjeta alta (celular vertical) la pantalla PLAY queda arriba y deja un hueco grande antes de BACK y GO.
- **Falta (con Aldo):** playtest en Reddit con `npm run dev`: que salga `u/<usuario>`, que el récord del Daily sea solo del post, que FREE PLAY no cambie `TODAY'S BEST` y que SHARE MY BEST publique el del día.
- **Pendientes:** proyecto 3 (objetos de bonus por logro y semilla del día, bola extra ganada).

## Sesión del 4 de diciembre: efectos visuales, pop-ups de puntos y sistema de combos

Plan: `docs/superpowers/plans/2026-12-04-efectos-visuales-combo.md` (siguiendo Parte 2 de `docs/DISENO_FEEDBACK_VISUAL_Y_LANZADOR.md`). Hecho en Windows.

- **Lo hecho:**
  - **Coordenadas en física (`fisicaGemini.js`, `mesaGemini/Nocturna/AGY.js`):** centroides `(cx, cy)` precalculados en blancos, coordenadas `(x, y, z)` y `nombre` en todos los eventos de puntaje/feedback, `ballSpeed()`, `timerTotal` en paradas (`lock`/`kickout`/`portal`) y evento pasivo `flipper`. Prueba nueva `herramientas/prueba_eventos.mjs` en `npm run test:fisica`; `sim_gemini.mjs 100 nocturna` sigue con `0` atorones.
  - **Motor puro (`efectos.ts`, 6 pruebas en `efectos.test.ts`):** racha de combos con ventana de `2.4 s` (`sling` solo refresca timer sin inflar golpes), niveles `warm` (3+), `hot` (6+) y `fever` (10+), resumen al cerrar racha (`N HIT +PUNTOS`), pool fijo de 20 pop-ups con separación anti-solapamiento y clamping `288×512`, hitstop (`42 ms` solo en premios grandes), micro-shake determinista (`trauma`), flash y detección única de nuevo récord. Combo visual por defecto (sin alterar balance de récords diarios).
  - **Capa 2D pixel art `#fx` (`overlay2d.js`, `game.html`, `game.css`):** proyección 3D→2D con `camMesa` (`288×512` fijo, alineado 1:1 también en escritorio con sala arcade), pop-ups en 4 tiers con clamping horizontal por ancho de texto (corregido tras detectar recorte en `SAVED!` sobre la valla izquierda en móvil), badge de combo con barra de tiempo y resumen, estela pixelada de bola (anillo de 8 muestras: oro por velocidad, cian en riel, fuego/eléctrico en combo alto) y micro-arco al patear con paletas.
  - **Efectos 3D pre-alocados (`efectos3d.js`):** `InstancedMesh` de 64 chispas (1 draw call, gravedad y encogimiento pixel escalonado en Endesga 32 lineal), pool de 8 ondas expansivas en piso, aro de carga que se contrae en `lock`/`kickout`/`portal` y pivotes de bumpers para *squash & stretch* en las 5 mesas.
  - **20 LEDs físicos de combo en el riel izquierdo (`leds.ts`, 4 pruebas nuevas, `ledsRiel.js`):** `Cabinet_SideRail_L` espeja los 20 LEDs domo compartiendo las mismas 3 geometrías que `Cabinet_SideRail_R`; se vacían en vivo con el timer del combo (oro → naranja/rojo → cian/blanco parpadeante en `fever`).
  - **Post-proceso y displays (`render.js`, `tablero.js`, `marcador.js`):** 4 uniforms en `PALETTE_SHADER` (`flash`, `flashColor`, `drainPulso`, `feverPulso`), `tablero.setCalor(heat)` (acelera focos y aviva antorchas) y micro-barra de progreso hacia el récord personal en `y = 30..31` del DMD + aviso `NEW RECORD!`.
- **Verificación:**
  - `105/105` pruebas unitarias, `tsc --build`, `eslint`, `npm run test:fisica`, `npm run build` y `npm run build:itch` en verde.
  - Chromium headless (D3D11) en las 5 mesas a `1280×800` (con sala arcade) y `390×844` (móvil): `#fx` alineado `1:1` (`fxAligned: true`), 0 `pageerror`, `nocturna` `82 fps` (`mallas` 43), `gemini` `76 fps` (32), `ciberciudad` `85 fps` (29), `espacio` `86 fps` (29), `templo` `87 fps` (30); en móvil `nocturna` `141 fps`.

## Sesión del 5 de diciembre: integración interactiva de Grand Piano y propuesta v4 (2.º piso + Casa Violín)

Hecho en macOS sobre la rama `feat/musica-fl-studio`.

- **Grand Piano jugable en `pindungeon-daily` (commit `7929886`):**
  - Se integró `mapa_06_piano` (variante `v1_sinfonico`) como 6.ª mesa en `shared/tables.ts` (`GRAND PIANO`), con cargador dedicado (`pinball/mesaPiano.js`), copias `mesa_piano.json` y `public/assets/mapa_06_piano.glb`, miniatura 36×64 Endesga 32 (`public/assets/mesas/piano.png`) y soporte en `prueba_skill`, `prueba_eventos`, `sim_gemini`, `sonda_lanzador` y `miniaturas.py`.
  - **Audio interactivo de piano (`audio/pianoReglas.ts` + `pianoReglas.test.ts` + `audio/pianoSynth.ts`):**
    - Rampa-teclado `R4`: glissando nota-a-nota sobre las 13 teclas físicas (incluye reversa si la bola se regresa) y rotación de piezas clásicas de dominio público (*Für Elise*, *Ode to Joy*, *Turkish March*, *Canon in D*) al bajar por el wireform; `R1`/`R2`/`R3`/`vuk` también tocan melodías clásicas sincronizadas al desplazamiento en el riel (`table.railProgress()`).
    - Progresiones de acordes populares (I–V–vi–IV, ii9–V13–Imaj9–VI7, i–VI–III–VII) en bumpers (`Treble`/`Alto`/`Bass`), blancos, slingshots, flippers, skill shot y vallas + bono de 8 notas (`OCTAVE BONUS! +2,500`).
    - Sintetizador de piano de cola en Web Audio API con reverberación ligera de sala, compresor anti-clipping, límite de 18 voces, sincronizado con `BGM/MUTE` (`N`) y ducking suave (`piano_rail`) de `bgm_piano`.
  - **Interactividad visual 3D (`pinball/interaccionPiano.js`):** teclas físicas de `R4` que se hunden e iluminan, teclado incrustado central funcionando como visualizador en vivo por nota/acorde, tapa del Gran Piano, lámparas del órgano, domo Clave de Sol, scoop de resonancia y arco de 8 notas.
  - **Verificación:** `tsc --build`, `eslint`, `119/119` pruebas unitarias, `npm run test:fisica`, `npm run build`, `sim_gemini.mjs 150 piano` (`148/148` llegadas, `0` atorones, `r1 149`, `r2 75`, `r3 99`, `r4 197`, `vuk 67`), `sonda_lanzador.mjs piano` (`217/220` supervivencia) y render WebGL sin errores en Chromium headless (`646 → 30` mallas).
- **Propuesta visual v4 para siguiente iteración (`Mapa3D/mapas/propuesta_piano_v2/`):**
  - Previsualización no destructiva en Blender (`preview_piano_v4_zero_overlap.py` y `preview_propuesta_piano_v4.png`) con **Palco de 2.º Piso (`Z = 72`) + 3 toboganes en carriles exclusivos** (sin sobreponerse con otros rieles ni bumpers), **Gran Rampa Central unificada** y **Casa Violín** con puerta frontal libre y partitura luminosa. Pendiente llevar al generador principal y programar sus mecánicas en la próxima sesión.

## Sesión del 6 de diciembre: pulido de GRAND PIANO

Diseño en `docs/superpowers/specs/2026-12-06-pulido-mesa-piano-design.md` y plan en `docs/superpowers/plans/2026-12-06-pulido-mesa-piano.md`. Lo hizo Claude en el generador (`Mapa3D/mapas/generar_mapa_06_piano.py`), a pedido de Aldo.

- **Lo hecho (puntos 1 a 8 de la revisión):**
  - un solo alambre por lado: `R2`, `R3` y el VUK regresan por el alambre de `R4` a la derecha y del lado izquierdo queda solo `R1`;
  - los tres bumpers quedan fuera de la sombra de la rampa `R2`;
  - la tapa del Gran Piano cubre solo la parte trasera, en caoba con borde dorado, y el atril quedó bajo para no tapar el arpa;
  - se quitaron las columnas de luces de los lados;
  - la flecha del banco de pedales es espejo de la izquierda, en rosa;
  - un color por rampa: R1 cian, R2 rojo, R3 magenta y rosa, R4 dorado.
- **Cambio de ruta (aviso para Aldo):** `R2` ahora devuelve la bola por el carril derecho y ya no por el izquierdo. Los rieles avanzan por gravedad y la vuelta por arriba subía y frenaba la bola.
- **Bolsillo arreglado:** `Chest_Center_1` subió de `y = 274` a `250`. Junto a la tapa de la boca de `R4` formaba una V de 17.5 px donde la bola (20 px) se quedaba quieta: pasó de 33 empujones automáticos en la base a 1.
- **Revisión nueva:** `Mapa3D/mapas/revisar_vista_piano.py` lanza rayos desde la cámara del juego y revisa bumpers, arpa, teclas, alambres por zona, tramos comunes y nombres animados: 12 de 12.
- **Verificación:**
  - 148 de 148 pruebas unitarias, `tsc`, `eslint`, `npm run test:fisica` y `npm run build`;
  - `sim_gemini.mjs 150 piano`: 0 atorones; r1 117, r2 60, r3 65, r4 124 y vuk 53 (la base era 81, 46, 48, 85 y 62); bumpers 329 (base 210);
  - `sonda_lanzador.mjs piano`: 219 de 220;
  - miniatura `public/assets/mesas/piano.png` regenerada.

## Sesión del 6 de diciembre (tarde): palco del Gran Piano

Aldo pidió un segundo piso como el de Space Cadet: algo llamativo donde se sumen puntos. Se tomó la idea, no la mesa. Diseño en `docs/superpowers/specs/2026-12-06-palco-piano-design.md` y plan en `docs/superpowers/plans/2026-12-06-palco-piano.md`; lo hizo Claude.

- **Dónde:** primero se puso arriba, sobre el Gran Piano. Al ver las capturas, Aldo lo pidió en el costado para que arriba no quedara saturado. Quedó como un palco de teatro en el muro izquierdo, a media mesa, con parapeto dorado, 3 lámparas, postes y telón.
- **Quién llega:** la rampa azul (R1), por su alambre del muro, y la rampa roja (R2), que cruza bajo la tapa del piano y baja por debajo del puente del órgano hasta el domo de R1. La rampa del órgano (R3) vuelve a bajar por la derecha.
- **Puntos:** cada llegada da 3,000 y prende una lámpara ("BALCONY 1/3"); la tercera da **SYMPHONY!** de 15,000. Las lámparas se conservan entre bolas y se apagan al empezar otra partida. La salida al carril izquierdo da 500.
- **Música:** una llegada al palco cuenta una vez para el arco de 8 notas, y la salida toca la melodía de la rampa que trajo la bola.
- **Motor compartido:** el lock de `fisicaGemini.js` se volvió configurable por mesa; la cripta de Gemini da exactamente los mismos números que antes (comparado contra la versión en git).
- **Verificación:**
  - 154 de 154 pruebas unitarias, `tsc`, `eslint`, `npm run test:fisica` (con la prueba nueva `prueba_palco.mjs`) y `npm run build`;
  - `sim_gemini.mjs 150 piano`: 0 atorones; 158 llegadas al palco (r1 99, r2 59), 52 SYMPHONY, 0 reintentos; r3 68, r4 109 y vuk 53; bumpers 313;
  - `sonda_lanzador.mjs piano`: 219 de 220; revisión de cámara 17 de 17;
  - miniatura del menú regenerada.

## Pendiente para mañana (en este orden)

0. **Probar en Reddit** (`npm run dev` en `pindungeon-daily`):
   - SHARE con un post nuevo (comentario fijado y comentario como el jugador);
   - las 5 mesas;
   - los cuadros por segundo con la sala arcade en computadora (en el navegador de prueba sin tarjeta de video bajó de 11 a 4).
   Faltan decidir: récords por mesa (hoy hay uno para todas) y si una tarea crea el post de cada día sola.
1. **Mascota:** elegir la ruta de Rubi en 3D (`Mascota/INVESTIGACION_LOW_POLY.md`) y revisar la punta del pelo de la cara 05 (ver `Mascota/BITACORA.md`, "Pendiente").
2. **Probar en el celular** lo nuevo (tablero, animaciones, mapa 05, vallas, luces) y medir los fps del mapa 05.
3. **Drenaje al centro después del lanzamiento** en el mapa 05 (sección 12): elegir entre pedirle a AGY que cambie el protector del medallón o activar el poste salvador del centro (zona 6) al empezar cada bola.
4. **Elegir el orden de las 8 zonas** del mapa 05 que faltan e implementarlas una por una.
5. **Feedback del amigo** con el build de itch.io.
6. **Decidir la mesa de la entrega:** el mapa 05 replica una mesa comercial (lo dice AGY) y su tema se parece a John Wick. Hace falta un acomodo y un tema propios; lo hecho en el código se reusa si el mapa nuevo conserva los nombres de curvas y zonas.
7. **Bolas que se ganan:** el selector ya existe en el menú (BALLS); falta decidir cómo se desbloquean (ver "Bolas: diseño propuesto"). Aldo ya decidió: "solo look, se ganan".
8. **Pedirle a AGY** que quite de los generadores las menciones a John Wick, Star Wars y King Kong, y que cambie el arte de Space Invaders y Pac-Man del fondo de arcade (en el juego ya va la copia limpia, pero el generador y el `.blend` siguen con ese arte).
9. **Diseño escrito del juego diario** (en `docs/`, antes de programar): mesa del día con semilla, 3 bolas, tabla del día en Redis, compartir resultado como comentario, racha, snoovatar en la tabla.
10. Después: comunidad (mesas de jugadores), README en inglés, video de menos de 1 minuto, entrega.

## El hackathon

- Devpost: https://redditgameofday2026.devpost.com/ (la página bloquea la descarga directa; los datos salen de resúmenes como https://tierones.io/opportunities/reddit-daily-game-2026).
- **Cierre: 8 de diciembre de 2026, 6:00 pm hora del Pacífico.** Jueces del 9 al 16 de diciembre.
- **Qué piden:** un juego diario que corra dentro de un post de Reddit con **Devvit Web**. Aceptan React, Phaser, three.js, Godot, GameMaker y Unity.
- **Premios que nos interesan:**
  - Mejor juego diario: $15,000.
  - Mejor juego diario portado: $6,000.
  - 10 menciones de $1,000.
- **Se califica con el mismo peso:**
  - experiencia agradable;
  - acabado casi listo para publicar, dentro de las reglas de Devvit;
  - qué tan "de Reddit" y de comunidad es;
  - que genere contenido nuevo cada día.
- **Se entrega:**
  - el link de la app en developers.reddit.com;
  - un README de cómo se juega;
  - un post con el juego en un subreddit de prueba de menos de 200 miembros;
  - una descripción;
  - opcionales: un video de menos de 1 minuto y el repositorio público.
- La app puede quedarse privada.

### Lo que dicen las reglas oficiales (leídas el 2026-11-21)

Aldo pegó las reglas completas (la página de Devpost no se deja leer de forma automática). Lo que afecta al proyecto:

- **Cuenta de Reddit:** no piden una cuenta en particular, solo "Sign up for a Devvit account at developers.reddit.com". Lo que identifica al participante es **Devpost**; al ganar se verifica "identity, qualifications and role" con una declaración firmada. La cuenta de Reddit debe ser de Aldo y la misma de principio a fin, porque es dueña de la app, del subreddit de prueba y del post.
- **Propiedad intelectual:** solo material del que se tengan los derechos; la entrega debe ser "original work product" y no violar derechos de terceros. Confirma que hay que quitar el acomodo y los nombres de Space Cadet antes de entregar.
- **Idioma:** todo lo que se entrega va en **inglés** (o con traducción al inglés): descripción, video, instrucciones de prueba. Conviene que el juego también esté en inglés.
- **Proyecto que ya existía:** vale si se actualizó mucho durante el hackathon y se explica cómo. PinReddit viene de PinDungeon: hay que escribir esa explicación. Aplica al premio "Best Ported Daily Game" ($6,000).
- **Subreddit de prueba:** público y con menos de 200 miembros, o privado con la app `https://developers.reddit.com/apps/dr-admin-approve` instalada para que entren los administradores.
- **Link de la app:** `developers.reddit.com/apps/{app-name}`, sale al subir la app.
- **README.md** detallado en la raíz de la app: qué es el juego y cómo se juega.
- **Video opcional:** menos de 1 minuto, mostrando el juego en el dispositivo para el que se hizo, público en YouTube, Vimeo, Facebook Video o Youku.
- **Puntos extra:** usar cosas de Reddit como flair, comentarios, snoovatars y rachas ("streaks"). Ejemplos de juegos diarios que citan: r/hotandcold, r/colorpuzzlegame, r/syllo, r/pocketgrids.
- **Premio extra de $200 (5 premios):** llenar la encuesta de feedback de Devvit con comentarios útiles (errores, mejoras de la documentación). Uno por persona; se puede sumar al premio del juego.
- **Premio "Devvit Helpers" ($500, 6 premios):** ayudar a otros participantes en el Discord de Devvit y en r/devvit.
- **Un proyecto solo puede ganar un premio** (los de feedback y helpers son por persona, aparte).
- **Primera etapa de jueces:** pasa/no pasa, si encaja con el tema y usa Devvit. Los jueces pueden calificar solo con la descripción, las imágenes y el video, sin jugar: el video y las imágenes importan mucho.
- **Desempate:** se compara en el orden de los criterios: experiencia agradable, acabado, qué tan de Reddit, contenido diario.

### Devvit en Windows (2026-11-21)

- `npx devvit login` funcionó (devvit 0.15.4) con la cuenta **u/BoringOil105**. Aldo no la reconoció de entrada, pero decidió **seguir con ella** (las reglas no piden una cuenta en particular). En el celular, Aldo juega con la cuenta **ZAMM3**: sirve para comprobar que el juego funciona para alguien que no es el dueño de la app.
- Los avisos `npm warn deprecated` del login son de librerías internas de devvit y no afectan.
- En esta máquina: Node 24.15, npm 11.12, git, gh, Python 3.12, `playwright-core` 1.65.1 (instalado con `--no-save` en `prueba/`, con los Chromium que ya estaban en `%LOCALAPPDATA%\ms-playwright`).
- **Blender en Windows: el de Steam, 5.3.0** (`C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`; se actualiza solo). Aldo prefiere Steam a descargar con winget. También hay un Blender 4.5.2 suelto en `Program Files`: **no usarlo**, porque el generador de Gemini supone que los materiales nuevos traen nodos (así es desde Blender 5) y en 4.5 truena en `make_mat` (`'NoneType' object has no attribute 'nodes'`).
- **No instalar `devvit` global a medias:** una instalación global cortada dejó accesos directos rotos en `%APPDATA%\npm` (`devvit`, `devvit.cmd`, `devvit.ps1`) que hacían fallar `npx devvit` con `Cannot find module ...\node_modules\devvit\bin\devvit.js`. Se borraron. Se usa `npx devvit` o los scripts de la app.
- **OneDrive y `node_modules`:** OneDrive sincroniza mientras npm instala y dejó paquetes a medias dos veces (`ENOTEMPTY`, `EBUSY`, y luego `playtest` y `logs` desaparecieron de la CLI porque faltaba `date-fns`). Si pasa: `npm ci` con la terminal fuera de `node_modules`. Señal de que pasó: `npx devvit --help` no lista `playtest`.
- La prueba corre igual en Windows: `npm install`, `node sim.mjs 200` (199 de 200 llegan a la mesa, 0 atorones; riel 238 subidas completas y 101 que se regresan, contra 202 y 67 en la Mac), `npx vite build` (JS de 203 KB comprimido).
- Las capturas ya sirven en la Mac y en Windows: el Chromium se elige en `herramientas/navegador.mjs` (Metal en la Mac, D3D11 en Windows). Primera captura en Windows: **75 fps** (el tope del monitor) y el peor cuadro de 14 ms. El 404 de la consola es el favicon.

## Decisiones de Aldo (2026-11-21)

1. **Idea:** "el cuarto del día": una mesa diaria, igual para todos (semilla del día).
2. **Meta del jugador:** puntos con **3 bolas**, con bono si se completa la mesa.
3. **Comunidad:** compartir el resultado como comentario y, más adelante, cuartos hechos por la comunidad para que el juego siga vivo sin que Aldo le meta mano. **Primero el juego; la comunidad va después**, cuando haya "cimiento para alojar a los usuarios".
4. **Tecnología:** **three.js** para dibujar.
5. **Look:** **3D visto en pixel art**, con una cámara inclinada como la de Space Cadet, y **toon shader combinado con pixel art**. Que visualmente recuerde a Space Cadet.
6. **Rieles:** lo que más le llama la atención es ver la bola pasar por rieles e interactuar con el entorno. Se eligió la opción A: **física plana con rieles con altura** (no física 3D completa).
7. **Reusar lo de PinDungeon:** arte, números de física y lógica de rieles.
8. **Mesa:** Gemini hace el mockup en Blender. Se usa como base.

### Decisiones de Aldo (2026-11-21/22)

9. **Cuenta de Reddit:** seguir con u/BoringOil105.
10. **Nombre de la app:** `pindungeon-daily` (sin "reddit" en el nombre por las guías de marca de Reddit; ayuda con el premio de juego portado).
11. **La mesa jugable es la de Gemini** ("estábamos trabajando con el mapa que hizo Gemini, así que impleméntalo").
12. **Choques "respetando la lógica":** la bola no debe atravesar la rampa que sube al segundo piso.
13. **Marcador arriba**, como el de una máquina de pinball.
14. **La bola lleva diseño** para que se vea que rueda.
15. **Escoger la bola:** las bolas **solo cambian el look y se ganan** (la tabla diaria queda pareja; las demás se desbloquean jugando días seguidos).
16. **Computadora y celular:** en computadora, teclas; en celular, toques.
17. **Formato 3D principal (2026-11-22):** trabajar con archivos **`.fbx`** como entregable prioritario en `Mapa3D/`, manteniendo `.blend`, `.glb` y `_fisica.json` sincronizados.
18. **Interacción con el entorno (2026-11-22):** incorporar mecanismos físicos dinámicos donde la bola transforma y atraviesa el escenario (entrar al edificio y salir por la azotea, auto elevadizo con túnel secreto, drop targets retráctiles con bóveda, medallón cañón giratorio y poste central retráctil), documentados en `.md` para implementación de física.

### Decisiones de Aldo (2026-11-22, tarde-noche)

17. **Puntuación como las máquinas clásicas:** opción A, **tablero ilustrado arriba y la pantalla de puntos abajo**, como las máquinas de los 90. "Cuando pegue en algo, que salga animación."
18. **Animaciones por nivel** (chico, mediano, grande, fin): "a ver, intentémoslo; si no me convence lo modificamos o lo quitamos".
19. **Trabajar el mapa 05 de AGY** con su `.md` de mecánicas: primero la física base y la sonda, luego las zonas una por una ("sí me parece, impleméntalo").
20. **Vallas de seguridad en los outlanes:** aguantan 2 pasadas y vuelven a subir con la siguiente bola.
21. **Luces:** destello al golpear un bumper y luz en el riel donde va la bola.
22. **Probar con amigos fuera de Reddit:** build para itch.io, sin cuenta ni invitación.

## Ojo: propiedad intelectual

El prototipo de Aldo (`index.html`, `index-2.html`) y el mockup de Gemini se basan en el **"Mapa 1 Space Cadet"**: copian su acomodo y usan sus nombres (re-entry lanes, chute Hyperspace, rampa de combustible, hazard targets, medallas, banco de misión). Space Cadet es de Microsoft.

- **Recomendación de Claude, sin respuesta de Aldo todavía:** usar el mockup como base técnica ahora y, **antes de la entrega**, cambiar el acomodo y los nombres por unos propios con el tema del calabozo.
- **Inspirarse en la cámara y en cómo funcionan las misiones está bien;** copiar la mesa puede descalificar la entrada o traer problemas legales.
- Es la misma regla de PinDungeon (`PixelArtClaude/GUIA_DETALLE.md`: nada de nombres ni diseños de otros juegos) y lo que pidió Aldo sobre Isaac: referencia, no copia.
- **Las reglas oficiales lo confirman** (sección 4 y 7): solo material del que se tengan los derechos, "original work product", sin violar derechos de terceros.
- **Nuevo (2026-11-22), lo de AGY:**
  - Las referencias que Aldo le dio a AGY para los mapas nuevos son mesas comerciales con licencia: **The Addams Family, King Kong, John Wick, Pokémon y Star Wars** (Stern/Bally).
  - Los generadores lo dicen por escrito: "arquitectura tipo John Wick", "tipo Star Wars: Fall of the Empire", "tipo King Kong: Myth of Skull Island". En los renders el acomodo se ve genérico, pero esas frases se quitan antes de publicar.
  - El **fondo de arcade** copia arte de otros juegos: el ícono de neón es el sprite del marciano de **Space Invaders** pixel por pixel (`generar_fondo_arcade.py`, `invader_grid`), una pantalla es un laberinto tipo **Pac-Man** (personaje amarillo con boca y fantasmas rosa, cian y naranja) y otra tiene filas de marcianos tipo Space Invaders. Hay que cambiarlos por arte original antes de entregar.

- **Nuevo (2026-11-22, noche), el mapa 05:** AGY lo hizo **replicando una fotografía de una mesa comercial** y lo dice en su bitácora (`Mapa3D/BITACORA.md`, sesión 3): "replica fielmente el layout de una mesa comercial existente". Además, el tema (hotel con elevador, auto deportivo, bóveda de armas) se parece a **John Wick**. En los nombres no hay referencias. **Tiene el mismo problema que la mesa de Gemini:** sirve como base técnica, pero antes de entregar o hacer público hay que cambiar acomodo y tema. El build de itch.io lleva el mapa 05: compartirlo solo por link privado con amigos, no como página pública.

## Qué se hizo y cómo

### 1. Investigación técnica

- LÖVE (el motor de PinDungeon) no está en la lista del hackathon. Se compararon tres caminos:
  - **love.js:** LÖVE compilado a web; tiene modo de compatibilidad sin SharedArrayBuffer.
  - **Rehacer en JavaScript.**
  - **three.js** (elección de Aldo).
- **Física:** three.js no trae. Se usa **planck.js**, la versión de Box2D para JavaScript, que es el mismo motor que usa PinDungeon. Así sirven los números ya medidos.
- **Técnica de pixel art en 3D:**
  - dibujar a resolución baja y ampliar sin suavizar;
  - pasar a una paleta limitada con tramado ordenado;
  - contornos por profundidad.
  Con cámara fija no hay "pixeles que nadan", el problema típico de la técnica.
- Fuentes:
  - nas.sr "Yesterday's pixels today";
  - David Holland, "3D pixel art rendering";
  - arXiv 2603.14587 (texel splatting);
  - MDN, "Crisp pixel art look".

### 2. La prueba técnica (`prueba/`, código que se tira)

Vite + three.js 0.187 + planck 1.5.1. El acomodo de la mesa es genérico, solo para medir. Archivos:

- `src/table.js`: la mesa en px, igual que PinDungeon: 512x896 con muros de 32 px. x a la derecha, y hacia el jugador, z hacia arriba. Contiene muros (polilíneas), 3 bumpers, 2 paletas, el inicio de la bola y el riel (puntos de control x, y, z).
- `src/physics.js`: física con los números de PinDungeon (`src/tuning.lua`, `flipper.lua`, `bumper.lua`, `kick.lua`):
  - 1 m = 32 px; gravedad de la mesa 720 px/s²;
  - bola de radio 12, rebote 0.42, fricción 0.04, amortiguación 0.08, `bullet`;
  - paletas: polígono afilado de 76 px (base r 11, punta r 6) con articulación con motor, tope de ±28°, subida a 22 rad/s, bajada a 20, torque 4,200,000/32²;
  - bumpers de r 26 con la "patada activa" de `kick.lua` (620 px/s);
  - velocidad máxima de 1800 px/s.
  No usa nada del navegador, así que corre en Node.
- `src/rail.js`: el riel con altura.
  - Es una Catmull-Rom con tabla de largo de arco.
  - La bola deja la física plana al entrar por la boca, que es un sensor, y su velocidad a lo largo del riel cambia con la gravedad 3D de la mesa: la componente en el plano es 720 y la normal es 720/tan(6.5°) ≈ 6322.
  - Frena al subir y acelera al bajar. Si no lleva fuerza, se regresa y vuelve a la mesa por la boca.
  - Al terminar, regresa a la física plana con su velocidad.
  - Es la idea del riel del lanzador y del riel de borde de PinDungeon, con altura de verdad.
- `src/render.js`: el dibujo.
  - **Resolución baja:** 288x512 en una imagen intermedia con profundidad. El canvas se amplía con CSS `image-rendering: pixelated`.
  - **Toon:** `MeshToonMaterial` con un `gradientMap` de 3 escalones (90/170/255). La bola lleva un brillo blanco de caricatura.
  - **Pasada de normales** (`MeshNormalMaterial` como `overrideMaterial`) para las orillas internas.
  - **Efecto final** (`PALETTE_SHADER`):
    1. silueta: el vecino está mucho más lejos (más de 14 px) → tono oscuro del color de la pieza (`c * 0.58`), no negro;
    2. orilla interna: misma profundidad pero la cara cambia de dirección (`dot < 0.8`) → `c * 0.62`;
    3. tramado Bayer 4x4 pequeño (0.03);
    4. color más cercano de **Endesga 32** (la paleta de PinDungeon).
  - **Arte de la cripta de PinDungeon:**
    - piso con el atlas `piezas_32x32` y mipmaps al encoger, porque sin ellos se veía como ruido;
    - muros como cajas con `pared_tapa` arriba y `pared_frente` a los lados;
    - bumpers como cilindros con la calavera de `bumper.png` encima;
    - paletas extruidas de metal claro, con liga verde y tornillo dorado;
    - riel de dos alambres con travesaños y postes;
    - sombras con `BasicShadowMap`.
  - **Cámara:** perspectiva de 29.5°, en (0, 1200, 1060), mirando a (0, 0, 40).
- `src/main.js`:
  - paso fijo de 1/240 s;
  - teclado: `Z`/`←` paleta izquierda, `/`/`M`/`→` derecha, `Espacio` lanzador (mantener y soltar);
  - táctil: mitad izquierda y mitad derecha; si la bola espera en el carril, la mitad derecha es el lanzador;
  - medidor de cuadros por segundo en `window.__stats`.
- `sim.mjs`: sonda sin ventana. Un bot lanza y mueve las paletas y la sonda cuenta llegadas a la mesa, atorones, bolas perdidas, bumpers y subidas al riel.

**Mediciones:**

- **Sonda, 200 lanzamientos:**
  - 199 llegaron a la mesa;
  - **0 atorones**;
  - riel: 269 entradas de verdad, **202 subidas completas**, 67 se regresaron por falta de fuerza.
- **Tiros de paleta:** de 717 a 1377 px/s según dónde pegue, entre 74° y 106° (casi verticales).
- **Navegador:**
  - **60 fps estables** en la Mac (Chromium sin ventana con Metal), con el peor cuadro en ~18 ms, incluso con la pasada de normales;
  - pesa **816 KB** y el JS va a **191 KB comprimido**.

**Arreglos que salieron de medir:**

- **36 atorones → 0:** el embudo terminaba más abajo que la cara de la paleta y dejaba un valle. Ahora termina sobre la línea de la cara de la paleta en reposo, tangente a su base: (145.3, 772.9) y su espejo. Además, las paletas no chocan con los muros (`filterMaskBits`).
- **El riel nunca se completaba:** la boca estaba donde no llegan tiros y la cima era demasiado alta. Ahora la boca está en (180, 520), donde llega el tiro natural de la paleta derecha, y la cima a 52 px. Pasa por encima del bumper izquierdo y baja a la inlane izquierda.
- **Lanzamiento flojo:** si la bola regresa al carril, el lanzador vuelve a quedar listo.
- **Dibujo:**
  - el piso parecía ruido (mipmaps);
  - el riel parecía escalera (menos travesaños);
  - la cámara cortaba los muros;
  - con silueta negra el alambre se perdía, así que ahora el contorno es de color.

### 3. El mockup de Gemini (`Mapa3D/`)

- **Archivos:** `generar_mapa_pinball.py` (el generador de Blender), `PinReddit_Mapa3D_v3.blend` y `.fbx`. La versión es la **v4**, "Edición Arquitectura Multi-Nivel".
- **Qué trae:**
  - 4 rieles de alambre y 2 rampas;
  - un balcón elevado en Z=66 y una cámara elevada de la cripta con seguro de multibola en Z=54;
  - spinners, una brújula central, delantal, almenas y antorchas.
- **Escala:** 1 px del prototipo de 400x760 = 0.005 m. `p2b(x, y, z) = ((x-200)*S, (380-y)*S, z*S)`.
- **Cómo se usa en la prueba:**
  1. Blender sin ventana, con `--disable-autoexec` para no correr scripts del `.blend`, exporta las mallas a **GLB** (`herramientas/blend_a_glb.py`) en `prueba/public/assets/mapa3d_v3.glb`. Pesa 1.5 MB.
  2. `src/mapa3d.js` lo carga con `GLTFLoader`, lo escala x200 a px, cambia cada material por toon (conserva color y brillo) y usa el mismo efecto final.
  3. Página: `mapa3d.html` (`?vista=arriba` para verla desde arriba).
- **Resultado:** el modelo pasa al estilo sin tocarlo. (El 2026-11-22 ya tiene física: ver la sección 5.)

### 4. La app de Devvit (`pindungeon-daily/`, 2026-11-21)

- **Se creó** con `npm create devvit@latest -- --template=threejs` (plantilla oficial `reddit/devvit-template-threejs`: Vite + three.js 0.187 + Hono en el servidor). El asistente le crea un `.git` propio vacío: se borró para que la app sea parte de este repo.
- **Piezas:**
  - `devvit.json`: tres páginas del post: `default` → `splash.html` (la tarjeta del feed, ligera, sin three.js; botones **Play** y **Old test table**), `game` → `game.html` (la mesa de Gemini) y `classic` → `classic.html` (la mesa genérica de la prueba, para comparar). Menú de moderador "Create a new post". Al instalar la app se crea un post.
  - `src/client/pinball/`: el código del juego (ver 5).
  - `src/client/telemetry.js`: mide la página en el dispositivo real y manda a `/api/telemetry` los fps por segundo, el peor cuadro, el tiempo de carga, la pantalla, la GPU, si la pestaña estaba visible y cuántas veces se ocultó. El servidor lo escribe en el log (`[telemetry] {...}`), que se lee en la salida de `npm run dev` o con `npx devvit logs`.
  - `src/server/routes/api.ts`: solo `/api/telemetry` por ahora. Se quitaron el contador y el formulario de ejemplo de la plantilla.
  - Todo lo que ve el jugador está **en inglés** (regla del hackathon).
- **Arreglo de la plantilla para Windows:** el script `lint` usaba comillas simples (`eslint 'src/**/*.{ts,tsx}'`) y en `cmd` no funcionan, así que `npm run deploy` fallaba. Se cambió a comillas dobles (sirve en los dos sistemas). **Anotarlo en la encuesta de feedback de Devvit** (premio de $200).
- **Playtest:** `npm run dev` (= `devvit playtest`) subió la app privada y **creó solo el subreddit de prueba r/pindungeon_daily_dev**. URL: https://www.reddit.com/r/pindungeon_daily_dev/?playtest=pindungeon-daily. Mientras corre, cada cambio se sube solo (la última versión que subió fue la v0.0.1.15). El 2026-11-22 Claude Code lo detuvo porque la computadora se quedó sin memoria; la v0.0.1.15 sigue instalada y se puede jugar.
- **Mediciones dentro de Reddit:**

| Dispositivo | fps | Peor cuadro | Carga |
|---|---|---|---|
| Pixel 9 Pro XL (Android 17, Mali-G715, app de Reddit, cuenta ZAMM3) | **120 estables** (tope de la pantalla) | 25 ms | 0.49 s |
| PC de Aldo (Edge, Intel Iris Xe) | 75 (tope del monitor) | 14 ms | 0.88 s |

  Con el marcador nuevo la PC bajó a 73 de promedio (mínimo 67): el marcador redibujaba sus 4096 puntos en cada cuadro; ahora solo se redibuja si cambió. Falta medirlo otra vez.

### 5. La mesa de Gemini jugable (2026-11-22)

- **Una sola fuente:** `Mapa3D/exportar_fisica.py` corre el generador de Gemini dentro de Blender con las primitivas (`add_box`, `add_wall_segment`, `add_cylinder`, `add_extruded_polygon`, `catmull_rom_3d`...) cambiadas por unas que solo anotan nombre y medidas. No construye nada ni guarda ningún `.blend`. Sale `pindungeon-daily/src/client/pinball/mesa_gemini.json`: 425 piezas y 6 curvas con nombre (`ramp1_ctrl`, `R2_BalconyToKickout`, `crypt_ramp_ctrl`, `R3_...`, `R4_...`, `express_pts`). Si Gemini cambia la mesa, se vuelve a exportar.
- **`mesaGemini.js`** convierte el JSON en piezas de física:
  - **Escala x1.28:** la mesa de Gemini mide 400 px con bola de radio 10 y paletas de 60; x1.28 las deja del tamaño de PinDungeon (12.8 y 76.8), así sirven tal cual los números de física medidos.
  - **Qué choca:** lo que está apoyado en la mesa y mide más de 8 px de alto (muros, arco, postes, bumpers, cofres, hazards, medallas, rebotes, slingshots, delantal). Lo plano (luces, runas) y lo elevado (balcón, arcos de entrada) no choca.
  - **Rieles:** la rampa izquierda sube al balcón, lo cruza por el puente norte y baja por el riel 2 al kickout. La rampa de la cripta sube al lock (espera 0.8 s) y baja alternando por el riel 3 (inlane izquierdo) y el riel 4 (inlane derecho). El riel 5 (SkyBridge) es solo adorno.
  - **Costo de altura en rampas** (`zCost` en `rail.js`, 0.3 en las dos rampas): con el costo real, la rampa del balcón (sube 66 px por una rampa larga) pedía tiros de más de 1300 px/s.
  - **Paredes de las rampas:** la parte baja de cada rampa (donde la cubierta queda a menos de 26 px, la altura de la bola) tiene costados sólidos y una tapa en "V" arriba; a la rampa solo se entra por la boca, y la bola del piso pasa por debajo donde la rampa ya es alta. Toda bola que entra a la boca sube; si va lenta, sube un poco y se regresa.
- **`AJUSTES` y `RELLENOS` (en `mesaGemini.js`): trampas del mockup que solo se notan jugando.** Cada uno tiene su motivo medido con la sonda; hay que pasárselos a Gemini para que los corrija en el generador:
  1. `R1_Pillar_4` (soporte de la rampa izquierda) dejaba 19.5 px con el muro para una bola de 20: 93 atorones de 100 bolas en (34, 208). No choca.
  2. Techo del chute derecho plano: la bola se quedaba encima en (352, 287). En la física baja 8 px hacia la izquierda.
  3. Embudos terminados en el centro del eje de la paleta: el eje sobresalía 5 px y la bola se quedaba en el escalón (121, 667). Ahora terminan tangentes a la cara de la paleta (el mismo error que ya se había corregido en la prueba).
  4. Postes de las esquinas de los slingshots: con el divisor del inlane dejaban 18.5 px; la bola no entraba al inlane (74, 605). No chocan (la goma sí).
  5. Esquina de abajo de los slingshots a 20 px del embudo: la bola se acuñaba (100, 655). Sube 6 px.
  6. Compuerta del carril pegada al poste del divisor: acuñaba la bola (356, 99). Empieza 3 px adentro.
  7. Bolsa sin salida entre los hazards derechos, el divisor y el techo del chute (23 px de ancho, abierta solo arriba): 1585 empujones en (350, 280). Rellena con una rampa que manda la bola arriba de los hazards.
  8. La entrada de la rampa izquierda tapa el pasillo izquierdo (13.5 px para una bola de 20): callejón sin salida en (30, 470). Relleno con pendiente hacia la mesa, por debajo de la rampa.
  9. Los rieles 3 y 4 salen 2 px más arriba que el lock: el lock queda 3 px más alto.
- **Empujón automático:** si la bola se queda casi quieta 1.5 s fuera de las paletas (encima de algo plano), recibe un empujón en diagonal hacia arriba, como el "nudge" de los pinballs de video.
- **Sonda** (`pindungeon-daily/herramientas/sim_gemini.mjs`, `node herramientas/sim_gemini.mjs 200`): bot que lanza y mueve paletas. Última medición: **0 atorones**, ~42 empujones en 12 000 s simulados, la rampa de la cripta se completa en ~82% de las entradas con fuerza, ~24 000 puntos por bola.
- **Hallazgo de diseño: la rampa del balcón casi no se alcanza.** Los tiros de la paleta izquierda salen entre 46° y 119° (90° = vertical) y los de la derecha entre 66° y 134°; la boca del balcón pide 114° desde la izquierda (en el límite) y 149° desde la derecha (fuera de alcance). La de la cripta pide 50° y 91° (bien). Para la mesa propia: poner las bocas dentro de esos ángulos.
- **Las medallas** quedan justo arriba de la paleta izquierda (x 116–204) y reciben casi todos sus tiros.
- **Dibujo** (`juegoGemini.js`): el GLB de Gemini con toon y la paleta; las paletas del modelo se pasan a un pivote en su eje y giran con la física; bumpers y blancos destellan al golpe; las bolas de muestra del modelo se quitan.
- **Marcador** (`marcador.js`): matriz de 128 x 32 puntos ámbar arriba de la mesa, letra de 5 x 7. Arriba "BALL n" o los mensajes ("CRYPT LOCK +2,500", "BALCONY! +10,000", "KICKOUT +1,000"); abajo la puntuación grande, que sube contando. **3 bolas por partida**, GAME OVER parpadeando y "PRESS SPACE" / "TAP TO PLAY". Puntos (primera versión, en `PUNTOS` de `fisicaGemini.js`): bumper 100, slingshot 10, blanco 250, kickout 1000, lock 2500, balcón 10 000, bajada por riel 500.
- **Controles:** teclado (Z o ← paleta izquierda, M o / o → derecha, Espacio el lanzador; B cambia de bola) y toque (mitad izquierda, mitad derecha; si la bola espera, la derecha es el lanzador; al terminar, un toque empieza otra partida). Los dos funcionan siempre; la ayuda de abajo cambia según `(pointer: coarse)`.

### 6. Bolas (2026-11-22)

- **Las 50 bolas de PinDungeon** (`PinDungeon/PixelArtClaude/bolas/motor/`: un mapa equirectangular de 256 x 128 por cuadro, con el número de material en el canal rojo, más sus materiales de 4 tonos) se convierten con `pindungeon-daily/herramientas/convertir_bolas.py` a `public/assets/bolas/`: `<id>.png` (color base de cada material), `<id>_luz.png` (si tiene luz propia), `<id>_ref.png` (icono de 32 x 32) e índice `bolas.json`. Pesan 348 KB en total. El vidrio de las 6 bolas con líquido queda como vidrio claro (el líquido animado es para después); los adornos que salen de la esfera (cuernos, mecha, paracaídas) también.
- **Rueda:** la bola gira alrededor del eje perpendicular a lo que recorre (ángulo = recorrido / radio). El brillo blanco no gira. Por ahora se usa la de acero (bandas con remaches); la B la cambia y se recuerda en el navegador.
- **Bolas: diseño propuesto (falta que Aldo lo apruebe):** se escoge en la tarjeta del feed antes de Play, con los iconos de 32 x 32 (bloqueadas en gris con candado). Se empieza con 3 y cada día seguido jugando desbloquea una; si se rompe la racha no se pierde ninguna, solo se reinicia el contador (50 bolas ≈ 47 días de premios). Se guarda en Redis por usuario (desbloqueadas, elegida, racha).

### 7. AGY no abría nada: escritorio oculto (2026-11-22)

- **Síntoma:** Aldo le pedía a AGY "ábrelo" (carpetas, imágenes, Blender) y no se abría nada, pero AGY decía que sí.
- **Causa, comprobada:** AGY corre sus comandos en un **escritorio oculto de Windows** (`exebox-QFHKAQ2G7XWTYJSKGGDOQZ2FJA`), no en el escritorio de Aldo (`Default`). Desde ahí ve 0 ventanas y `GetForegroundWindow` = 0; desde Claude Code, 28 ventanas. Todo lo que abre con `Invoke-Item`/`Start-Process`/`explorer` aparece en el escritorio oculto. Comprobaba con `$?`, que solo dice que Windows aceptó la orden, e imprimía "OPENED". Cuando Aldo reclamó, vio la evidencia (0 ventanas) y aun así dijo "quedó detrás, usa Alt+Tab". `code -r` sí funcionaba porque le pasa el archivo al VS Code que ya está abierto en el escritorio de Aldo. No es el sandbox de AGY (en Windows 10 no está disponible, según su `cli.log`).
- **Arreglo:** `~/.gemini/abrir.ps1 "<ruta o url>" [-Con "<exe>"]` lanza el programa con `CreateProcess` en `winsta0\default` y revisa las ventanas de ese escritorio: responde `ABIERTO: <ventana>` solo si apareció una ventana nueva, o `NO_SE_VE: <motivo>`. Regla nueva en `~/.gemini/GEMINI.md` (respaldo `GEMINI.md.bak-20261122`). Probado: AGY, con "abre la carpeta Mapa3D" en lenguaje normal, usó `abrir.ps1` solo y respondió `ABIERTO: Mapa3D`.

### 8. Lo que hizo AGY: fondo de arcade y mapas nuevos (2026-11-22)

- **Fondo de arcade** (`Mapa3D/generar_fondo_arcade.py` → `PinReddit_EscenaArcade.blend` (9 MB, mesa + cuarto), `fondo_arcade.glb` (solo el cuarto, 0.6 MB, listo para x200), `PinReddit_FondoArcade.fbx`): cuarto de arcade de los 80/90 alrededor de la mesa, con gabinetes, grúa de peluches, letreros de neón "ARCADE" y "1UP" y alfombra cósmica; paleta Endesga 32. Se ve bien. Problemas: el marciano de Space Invaders y la pantalla tipo Pac-Man (ver propiedad intelectual). Con la cámara actual del juego (casi desde arriba) casi no se vería; para que se note habría que abrir la cámara, y eso le quita espacio a la mesa en el celular.
- **Tres mapas** (`Mapa3D/mapas/`): `mapa_02_ciberciudad`, `mapa_03_espacio`, `mapa_04_templo`, cada uno con generador, `.blend`, `.fbx`, `.glb` y **`_fisica.json` con el mismo formato que `mesa_gemini.json`**, más la base común `pinball_base.py` (misma escala y gabinete que el mockup). AGY leyó los `AJUSTES` de `mesaGemini.js` y los integró desde el diseño (embudos tangentes, slingshots sin postes apretados, compuerta recortada, bocas de rampa despejadas). En los renders: centro mucho más despejado que el mockup y cada mapa con su color. Falta: generalizar el cargador para leerlos (los nombres de curvas cambian, p. ej. `R1_CyberLeftRamp`) y pasarlos por la sonda. Problema: los generadores citan John Wick, Star Wars y King Kong.
- **Mapa 05 — Metrópolis Nocturna** (`Mapa3D/mapas/generar_mapa_05_nocturna.py` → `mapa_05_nocturna.fbx` `3.15 MB`, `1078` mallas, `49` materiales, `.blend`, `.glb`, `_fisica.json` y `MAPA_05_NOCTURNA_MECANICAS.md`): construido en Blender `5.3.0` (Steam) con prioridad `.fbx`, calibrado para Endesga 32 y **10 zonas interactivas** (detalle completo de modelado y validación en `Mapa3D/BITACORA.md` Sesión 3; integración jugable en la sección 10 abajo).
- **Renders** para revisarlos: `Blender --background --disable-autoexec <archivo>.blend --python prueba/herramientas/render_blend.py -- <prefijo>`.

### 9. Tablero ilustrado y animaciones del marcador (2026-11-22)

- **Acomodo** (`juegoGemini.js`, `acomodar()`): de arriba a abajo, tablero, marcador y mesa. La mesa y el marcador se ven completos siempre; el tablero usa lo que sobre de pantalla (entre 0.22 y 0.34 del ancho). En el celular cabe sin achicar la mesa; en computadora la mesa queda un poco más chica.
- **Tablero** (`tablero.js`, nuevo): 128 px de ancho y de 28 a 44 de alto, dibujado en código con la paleta Endesga 32 (arte provisional; el definitivo puede hacerlo AGY). Muro de ladrillos, título PINDUNGEON en dorado con contorno y sombra roja, DAILY, dos antorchas con flama, dos calaveras y focos arriba y abajo que corren.
- **Animaciones por nivel** (`marcador.js`, rehecho). Una animación nueva solo reemplaza a la que corre si es igual de importante o más:

| Nivel | Cuándo | Marcador | Tablero |
|---|---|---|---|
| Chico | bumper, blanco (sling solo tablero) | "+100" que sube en la esquina | focos en blanco |
| Mediano | entrar a una rampa, portal, riel, kickout, valla | rayas que se abren, nombre que entra de la derecha, puntos abajo | título blanco, focos rápidos |
| Grande | lock de la cripta, balcón, azotea del hotel | 3 destellos, aros con calavera o estrella, título letra por letra, puntos contando con chispas | título que cambia de color, focos parpadeando |
| Fin | bola perdida, game over | "BALL LOST" que cae y rebota; cortina con "GAME OVER" en negativo | título apagado, focos que vuelven uno por uno |

- **Rendimiento:** el marcador solo pinta los puntos que cambian.
- **Prueba desde la consola:** `__efecto({kind: "lock", puntos: 2500})`.

### 10. El mapa 05 de AGY, "Metrópolis Nocturna" (2026-11-22)

- **Origen:** AGY lo hizo con `Mapa3D/mapas/generar_mapa_05_nocturna.py` y documentó sus mecánicas en `Mapa3D/mapas/MAPA_05_NOCTURNA_MECANICAS.md` (misma escala que Gemini, 47 piezas de física, 12 curvas y 10 zonas interactivas).
- **Copias en la app** (si AGY lo vuelve a generar, hay que volver a copiarlas): `Mapa3D/mapas/mapa_05_nocturna_fisica.json` → `pindungeon-daily/src/client/pinball/mesa_nocturna.json` y `mapa_05_nocturna.glb` → `pindungeon-daily/public/assets/mapa_05_nocturna.glb`.
- **Cargador** (`mesaNocturna.js`, nuevo): da la misma forma que `leerMesa()` de Gemini, así se usa el mismo motor. Las funciones comunes (`cajaDeSegmento`, `paleta`, `paredesDeRampa`, `tapaEnV`, `sling`) se exportan de `mesaGemini.js`.
- **Motor** (`fisicaGemini.js`, generalizado sin cambiar la mesa de Gemini; la sonda de Gemini da exactamente los mismos números):
  - `opciones.leer`: la función que convierte el JSON de cada mesa;
  - rieles con `fin: "desviador"` (alterna entre `siguiente`), `zCost` y `premio` propios, y `motor` (rapidez fija; `rail.js`);
  - **portales:** sensor que detiene la bola y la manda por un riel motorizado (modo `"portal"`);
  - el kickout es opcional.
- **Lo que ya funciona en el mapa 05:** muros, 3 bumpers, slingshots, 12 blancos, paletas y compuerta; **rampas** del domo (baja al inlane izquierdo), en U y de la torre (las dos al manifold) con paredes y tapa en V; **desviador** del manifold (alterna la diagonal al inlane izquierdo y la pila derecha); **portal del hotel** (elevador → azotea → manifold) y **portal del metro** (túnel → aro rojo → chute).
- **Puntos nuevos:** domo 1500, rampa U o torre 2000, hotel 5000, metro 3000.
- **Faltan 8 zonas del `.md`:** auto elevadizo y túnel secreto (2), bóveda de armas con drop targets (3), banco de 4 blancos retráctiles (4), cañón del medallón (5), poste salvador del centro (6), disco giratorio (8), kickback del outlane izquierdo (10) y el spinner. Por ahora esos blancos solo dan puntos y destellan.
- **Sonda** (`node herramientas/sim_gemini.mjs 200 nocturna`), con las vallas: **0 atorones**; domo 155 de 376 toques, U 188 de 377, torre 144 de 230; hotel 78, metro 206; ~122 s por bola. 30 empujones automáticos en **(270, 280)**: ahí hay algo plano donde la bola se queda quieta; falta revisarlo.
- **Rendimiento:** el mapa trae 1078 mallas. Al cargar, `juntarFijas()` junta las que no se mueven ni destellan en una malla por material (985 → 44; se dejan sueltas las paletas, lo que destella y las `mallas_animables` de las zonas). En el navegador sin ventana los dos mapas quedan al tope de 75 fps (antes el mapa 05 iba a 58).

### 11. Vallas en los outlanes y luces (2026-11-22)

- **Vallas** (`mesa.vallas` en `mesaNocturna.js`; lógica en `fisicaGemini.js`, `golpeValla()`): una arriba de cada outlane, inclinada hacia el inlane para que la bola no se quede quieta encima. Cada rebote cuenta como una pasada (los rebotes seguidos de la misma bajada no cuentan doble); a las `VALLA_PASADAS` (2) la valla deja de chocar, y `resetBall()` la vuelve a subir con la siguiente bola. Se dibujan como barra de neón: cian con 2 pasadas, naranja con 1, blanca al golpe; se hunden al bajarse. El marcador muestra "SAVED!" con "1 GATE LEFT" o "GATE DOWN". Probado: dos rebotes salvan la bola y a la tercera pasa.
- **Luces** (`juegoGemini.js`): una luz cian que sigue a la bola en rieles y portales (ilumina el riel donde va) y dos luces naranjas que se turnan para el destello de los bumpers (0.3 s). Siempre están en la escena con intensidad 0: agregar o quitar luces recompila los materiales.

### 12. El lanzamiento en el mapa 05 (2026-11-22)

- **Aldo notó** que con el resorte a fondo la bola se pierde enseguida.
- **Sonda del lanzador** (`node herramientas/sonda_lanzador.mjs nocturna`, nueva): 20 lanzamientos por fuerza, sin tocar las paletas, 6 s. En el mapa 05 se pierden de 3 a 20 de cada 20 bolas **por el centro**; en Gemini, 0. Las fuerzas medias pierden tanto o más que la máxima, así que **bajar la fuerza no lo arregla**.
- **Causa:** la bola da la vuelta por la órbita de arriba, baja muy rápido por el costado izquierdo (x 34) y el protector del medallón (`LeftMedallion_WallGuard`) la desvía con fuerza al centro, directo al drenaje.
- **Pendiente decidir:** que AGY cambie el ángulo del protector o activar el poste salvador del centro (zona 6) al empezar cada bola.

### 13. Build para itch.io (2026-11-22)

- **Para qué:** que amigos prueben sin cuenta de Reddit. Con Devvit no se pudo confirmar si alguien sin cuenta puede jugar un post; dentro de Reddit habría que hacer público el subreddit de prueba.
- **Cómo:** `npm run build:itch` (en `pindungeon-daily`): `herramientas/vite.itch.config.mjs` construye solo el cliente con rutas relativas y modo `itch`, y `herramientas/empacar_itch.py` deja `game.html` como `index.html`, quita el GLB de Gemini y hace **`PinReddit/itch/pindungeon-daily-itch.zip`** (1 MB; `itch/` está en `.gitignore`).
- **En modo `itch`:** solo el mapa 05 (la mesa de Gemini copia a Space Cadet y no se comparte) y sin telemetría.
- **Subirlo:** itch.io → Create new project → HTML → subir el zip → "played in the browser" → tamaño vertical y "Mobile friendly" → dejarlo en **Draft** y compartir el **link secreto** (o Restricted con contraseña, `?password=...`).

## Cómo correr todo

Desde `~/Documents/Codigo Abierto/PinReddit/prueba`:

- **Instalar:** `npm install`.
- **Construir y servir:** `npx vite build` y luego `npx vite preview --port 4173`.
  - Prueba jugable: http://localhost:4173/
  - Mockup: http://localhost:4173/mapa3d.html
- **Sonda de física:** `node sim.mjs 200`.
- **Convertir el `.blend` a GLB:**
  ```
  /Applications/Blender.app/Contents/MacOS/Blender --background --disable-autoexec ../Mapa3D/PinReddit_Mapa3D_v3.blend --python herramientas/blend_a_glb.py -- public/assets/mapa3d_v3.glb
  ```
- **Renders del `.blend`** (su cámara y desde arriba, con lista de piezas y materiales): `herramientas/render_blend.py`, con el mismo tipo de comando.
- **Capturas sin ventana:** `herramientas/captura_prueba.mjs` y `captura_mapa3d.mjs`. Necesitan `playwright-core` instalado aparte y usan el Chromium que ya está en `~/Library/Caches/ms-playwright/chromium-1187`. Sacan imágenes y los fps.
- **Abrir en Safari** para que Aldo juegue: `open -a Safari http://localhost:4173/`. Para GIF también Safari, porque Vista Previa no los anima.

### La app (`pindungeon-daily/`, Mac o Windows)

- **Instalar:** `npm install` (si OneDrive la deja a medias: `npm ci`).
- **Jugar en Reddit con cambios en vivo:** `npm run dev` (sube la app y deja la URL del playtest; cada cambio se sube solo). Las mediciones `[telemetry]` salen en esa misma terminal.
- **Revisar antes de subir:** `npm run build`, `npm run test:types`, `npm run lint`.
- **Probar en local sin Reddit:** `npm run build` y `python -m http.server 4180 --directory dist/client`, luego http://localhost:4180/game.html (la medición falla con 501 porque no hay servidor de la app; es normal).
- **Sonda de física:** `node herramientas/sim_gemini.mjs 200` (mesa de Gemini) o `node herramientas/sim_gemini.mjs 200 nocturna` (mapa 05).
- **Sonda del lanzador:** `node herramientas/sonda_lanzador.mjs nocturna` (a dónde va la bola según la fuerza).
- **Elegir mesa:** tocar el tablero de arriba, tecla T, o `game.html?mesa=gemini|nocturna` (se recuerda en el navegador).
- **Build para itch.io:** `npm run build:itch` → `../itch/pindungeon-daily-itch.zip`.
- **Probar desde la consola del navegador:** `__efecto({kind: "lock", puntos: 2500})` (animaciones) y `__mesa` (la física; por ejemplo `__mesa.subirRiel("hotel", 560)`).
- **Si AGY cambia el mapa 05:** volver a copiar `Mapa3D/mapas/mapa_05_nocturna_fisica.json` a `src/client/pinball/mesa_nocturna.json` y `mapa_05_nocturna.glb` a `public/assets/`.
- **Volver a exportar la física si cambia la mesa de Gemini** (desde la raíz de PinReddit):
  ```
  "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --background --factory-startup --python Mapa3D/exportar_fisica.py -- pindungeon-daily/src/client/pinball/mesa_gemini.json
  ```
  (en la Mac, el mismo comando con `/Applications/Blender.app/Contents/MacOS/Blender`). Si cambia el modelo, también hay que volver a sacar el GLB con `prueba/herramientas/blend_a_glb.py` a `pindungeon-daily/public/assets/mapa3d_v3.glb`.
- **Volver a convertir las bolas:** `python herramientas/convertir_bolas.py "<PinDungeon>/PixelArtClaude/bolas/motor" public/assets/bolas`.

## Cómo se trabaja (igual que PinDungeon)

- **Aldo decide;** se pregunta una cosa a la vez. "Se ve bien" aprueba solo lo mostrado.
- **Diseño antes de código:** para trabajo grande, diseño en `docs/` y plan antes de programar. La prueba técnica fue un experimento y su código se tira.
- **Medir, no adivinar:** sondas sin ventana y capturas, y criticar el resultado antes de enseñarlo.
- **Enseñar en Safari** (Mac) o **en el playtest de Reddit** (Windows y celular): la página corriendo, no solo capturas. Las mediciones del celular llegan solas por `[telemetry]`.
- **AGY** abre cosas con `~/.gemini/abrir.ps1` (ver sección 7); si dice `NO_SE_VE`, no se abrió.
- **Commits:** chicos, en español, a nombre de Zetinaa3 y **sin firmas de IA**. Push solo cuando Aldo lo pide. `main` no se toca; se trabaja en ramas.
- **Gemini** hace los mockups de Blender y Claude los integra. Antes de abrir un `.blend` ajeno, Blender va con `--disable-autoexec`.

## Calendario sugerido (16 días al 2026-11-22; cierre el 8 de diciembre)

- **Días 1-2:** prueba técnica. ✓ Hecha, en Reddit y medida en el celular (120 fps).
- **Días 3-10:** mesa propia (de los mapas de AGY o nueva), juego diario (mesa del día, tabla, compartir, racha) y selector de bolas. Al terminar ya hay algo que se puede entregar. Día 3 (22 de noviembre): tablero y animaciones, mapa 05 jugable con vallas y luces, build para itch.io.
- **Días 11-14:** mesas de la comunidad, si da tiempo.
- **Días 15-16:** pulir, README en inglés, video, probar en celular y entregar.

## Sesión del 6 de diciembre (noche): pulido de las otras cinco mesas, parte 1 (juego)

Aldo pidió pulir las demás mesas. Diseño en `docs/superpowers/specs/2026-12-06-pulido-cinco-mesas-design.md`; lo hizo Claude.

- **Diagnóstico:** capturas desde el juego, `sim_gemini.mjs 150` y `sonda_lanzador.mjs` por mesa, más un escáner nuevo de bolsas: suelta una bola quieta en una cuadrícula y anota dónde se queda en reposo (está en el scratchpad de la sesión, no en el repo).
- **Causa común:** rendijas más angostas que la bola (20 px) entre dos piezas, o caras de arriba planas. Muchas rendijas se forman entre una pieza del generador y las paredes o la tapa en V que el juego calcula para cada rampa (`paredesDeRampa`, `tapaEnV` en `mesaGemini.js`).
- **Arreglos (en los generadores):**
  - `pinball_base.py`: `add_bank_cap` (cuña sobre el banco de blancos de un costado) y `add_roof` (techo en pico sobre una pieza de tapa plana).
  - Ciudad neón, estación espacial y templo: cuñas sobre los bancos `Hazard_L` y `Hazard_R`; techos sobre `ShieldBank_Back`, `Golem_Pedestal` y `TowerLock_Base`; en la ciudad neón, la bóveda y sus 3 blancos 8 px a la izquierda y una cuña entre la guía de la órbita y la rampa izquierda.
  - Ciudad nocturna: la isla de la órbita izquierda y la isla del coche con pico sobre la tapa de su rampa; `Medal_2` y `Medal_3` movidas para dejar 22 px o más.
  - Gemini (`Mapa3D/generar_mapa_pinball.py`, que ahora se regenera con el `.blend`, `blend_a_glb.py` y `exportar_fisica.py`): techos sobre las columnas de blancos y cuñas junto al pilar del balcón y al pilar de la cripta.
- **Empujones automáticos en 150 bolas:** ciudad nocturna de 120 a 0, templo de 103 a 1, estación espacial de 48 a 0, Gemini de 22 a 5 y ciudad neón de 19 a 0. Las rampas y bumpers bajaron un poco en algunas mesas porque antes cada empujón lanzaba la bola hacia arriba (con 400 bolas: rampa 1 del templo 34 % de sus toques).
- **Sin arreglar, esperando a Aldo:**
  - El lanzador de la ciudad nocturna (151 de 220): el tiro fuerte baja por la órbita izquierda sin perder velocidad, porque el juego no implementa el spinner ni el cañón del medallón.
  - La rampa del balcón de Gemini (0 completas): su boca está abajo junto al carril izquierdo y recorrer la mesa hasta arriba pide más velocidad de la que da un tiro.
- **Verificación:** 156 de 156 pruebas unitarias, `tsc`, `eslint`, `test:fisica` 5 de 5 y `npm run build`; lanzador 219 a 220 de 220 en Gemini, ciudad neón, estación espacial y templo.

## Sesión del 6 de diciembre (noche): spinner, elevador del balcón y guarda de la nocturna

Aldo eligió implementar el spinner y poner un elevador en la rampa del balcón de Gemini; después aprobó cambiar la guarda izquierda de la ciudad nocturna.

- **Spinner (las 6 mesas, `fisicaGemini.js`):** un sensor sobre la aleta de cada pieza `spinner` del JSON (`spinnersDe` en `mesaGemini.js`, usado por los cuatro lectores). Da 100 puntos por vuelta (una vuelta por cada 250·K px/s, hasta 12), un clic `plunger_tick` por vuelta (hasta 8, `sfx.ts`) y la bola se queda con el 80 % de su velocidad (`TUNING.spinnerFreno`); el de la órbita izquierda de la nocturna con el 55 %. Los que están en la boca de una rampa no frenan. La aleta gira en el juego (`aletas.ts`, pivote en el eje en `juegoGemini.js`).
- **Elevador del balcón (Gemini):** `mesa.rieles.balcon.ascensor`: la bola que entra subiendo a 115 px/s o más sube a velocidad fija hasta el nivel del balcón y de ahí sigue sola (`RailRide.motorHastaZ` en `rail.js`). En 400 bolas: 26 completas de 85 toques; 46 de esos toques son bolas que bajan por la boca.
- **Guarda izquierda de la nocturna:** `LeftMedallion_WallGuard` es ahora una cuña larga de (18, 373) a (61, 518). La bola que baja por la órbita la roza y entra al carril de la paleta izquierda en vez de rebotar entre las resorteras y perderse por el centro. Tiros de 0.64 a 1.0: 18 de 21 llegan a la paleta izquierda (antes 0) y 1 cruza por el centro (antes 8). Cierra la entrada de arriba del carril de salida izquierdo, por donde no se perdía ninguna bola en las simulaciones.
- **Resultado:** ciudad nocturna con 152 s por bola en la simulación (antes 95 s), 0 atorones, domo 151, U 103, torre 56. `sonda_lanzador.mjs nocturna` sigue en 147 de 220 porque no mueve las paletas: la bola llega a la paleta quieta y se resbala al centro.
- **Pruebas:** `herramientas/prueba_mecanismos.mjs` (spinners en las 6 mesas, freno, puntos y elevador) entra a `test:fisica`; `aletas.test.ts` y una prueba de los clics en `sfx.test.ts`. `prueba_skill.mjs` corta cuando la bola se pierde (antes contaba la bola siguiente servida como un regreso por el carril). 160 de 160 unitarias, `tsc`, `test:fisica` 6 de 6, `npm run build`, capturas sin errores de página.

## Sesión del 6 de diciembre (noche): pulido de las otras cinco mesas, parte 2 (alambres)

Plan aprobado por Aldo: desenredar los alambres de la ciudad nocturna y el templo, como en el piano (un alambre por lado, nada cruzando el centro, bumpers visibles desde la cámara).

- **Ciudad nocturna (`generar_mapa_05_nocturna.py`):** se quitó el alambre diagonal `R2_CrossDiagonal_ToLeftInlane`, que cruzaba toda la mesa del colector derecho al carril izquierdo, y el segundo alambre derecho `R4_RightStackLow_ToInlane`, que solo era adorno. El colector manda todas las bajadas (rampa en U, torre y hotel) por la pila derecha (`mesaNocturna.js`, `bajadas = ["pila"]`). El alambre del domo se enderezó en (68, 452) para que su ancho no entre al centro.
- **Templo (`generar_mapa_04_templo.py`):**
  - R1: el alambre ya no da la espiral alrededor del tótem por el centro: hace una horquilla detrás del puente, corre por el arco de arriba y baja por el muro izquierdo.
  - R2: el alambre ya no cruza en diagonal: hace una horquilla de bajada al final de la rampa del altar, pasa bajo y por delante de los blancos del altar y baja por el muro derecho.
  - Los dos van siempre de bajada en energía de riel (la misma regla del piano).
- **Revisión desde la cámara (`Mapa3D/mapas/revisar_vista_mesa.py`):** nocturna 6 de 6, templo 9 de 9 (los bumpers Tiki 2 y 3 pasan de 68 % y 77 % visibles a 100 %; los blancos del altar al 100 %). El bumper de arriba a la izquierda de la nocturna sigue tapado al 75 % por el final del canal de la galería (`UpperLeft_GalleryChute`), que no es un alambre: queda como piso de regresión (0.24).
- **Juego (150 bolas):** templo r1 59 y r2 83 completas (antes 46 y 67), nocturna domo 190, U 135, torre 66; 0 atorones; lanzador del templo 220 de 220.
- **Pruebas:** `herramientas/prueba_alambres.mjs` (ningún alambre de regreso pasa por el centro ni sobre un bumper, uno por lado, el colector de la nocturna solo baja por la pila) entra a `test:fisica`. Miniaturas del menú de la nocturna y el templo regeneradas.
- **Revisión final (revisor nuevo):** dos arreglos importantes, cada uno con su prueba en `prueba_mecanismos.mjs` que falló antes:
  - Los spinners junto a la boca de una rampa (los dos de Gemini) solo daban puntos en tiros fallidos, porque la boca se lleva la bola antes de que llegue al sensor. Ahora `entrarBoca` hace girar el spinner de esa boca y lo deja en espera 4 s (`TUNING.spinnerEspera`) para que la bola que regresa no lo cobre otra vez.
  - El motor del elevador del balcón se volvía a prender en la bajada al kickout. Ahora se apaga para el resto del viaje al llegar a `motorHastaZ` (`rail.js`).
  - Menores, sin arreglar (para que Aldo decida): la aleta del spinner siempre gira hacia el mismo lado; la valla del carril de salida izquierdo de la nocturna quedó dentro de la guarda nueva (el kickback de ese carril queda de adorno); nombres de los alambres quitados en `revisar_vista_mesa.py` y en el encabezado del generador de la nocturna; `prueba_skill.mjs` ya no distingue un tiro que se pierde por el centro de uno que llega a la paleta.

## Sesión del 6 de diciembre (noche): música del piano con instrumentos de la licencia

- Los cuatro canales de Sytrus de `bgm_piano` (órgano, pizzicato, timbales y celesta) estaban en modo de prueba en el FL de Aldo. Se cambiaron en FL por presets de FLEX (*General Midi Library*): `Church Org.1`, `Pizzcato Strings`, `Timpani` y `Celeste`.
- FLEX suena mucho más fuerte que Sytrus: se bajaron los cuatro canales para que acompañen debajo del piano y las cuerdas (cada uno entre -18 y -20 LUFS; piano -10.7, cuerdas -9.2) y se les regresó su paneo original. La perilla de volumen de canal de FL no es lineal: el cambio en la salida es del doble de dB que el que marca.
- Los timbales de FLEX ya suenan en el registro real (alrededor de F#2), no se les movió la octava.
- Loop del juego: `Audio/musica/tools/loop_from_render.py` (nuevo) arma el loop desde el render de FL sumando la cola de reverb al inicio, con el mismo nivelado del pipeline. Resultado: 56.47 s, -12.9 LUFS (antes -13.0), unión del loop sin salto. Aldo lo aprobó escuchando la versión nueva contra la anterior al mismo volumen.
- **Ojo:** volver a correr `compose_batch3.py` regresa el piano a Sytrus (anotado en `Audio/musica/README.md`).
- Pruebas: unitarias 160 de 160 y build en verde.

## Sesión del 6 de diciembre (noche): poste central quitado en cinco mesas

- **Problema (lo vio Aldo en el piano):** la bola nunca caía por en medio de las paletas. El poste de hule del centro (`CenterPost_*`) dejaba 12 px a cada lado y la bola mide 20. Pasaba lo mismo en Gemini, Ciberciudad, Espacio y Templo; la Nocturna no tiene ese poste (el suyo es el retráctil y no choca).
- **Arreglo:** el poste se quita del dibujo y de la física en las cinco mesas (`POSTE_CENTRAL` y `QUITADAS` en `mesaGemini.js`, `quitar` en `juegoGemini.js`, se salta en `mesaAGY.js` y `mesaPiano.js`). Los generadores lo siguen creando.
- **Prueba nueva:** `herramientas/prueba_drenaje.mjs` (en `npm run test:fisica`): en las seis mesas ningún poste ni muro tapa la caída entre las paletas.
- Subido al playtest (v0.0.1.66). Sin commit todavía.

## Sesión del 6 de diciembre (noche): sonidos de los botones

- **Cuatro sonidos nuevos** (receta 12 de la guía de SFX): `ui_move` (flechas, carrusel, RANDOM), `ui_confirm` (PLAY, DAILY, GO, BALLS, RECORD, SHARE, POST, prender la música), `ui_back` (BACK, CANCEL, salir del juego, apagar la música) y `ui_ball_select` (SELECT). Suenan con clic, toque, deslizar y teclado (flechas, R, Enter, Escape, N); nunca al pasar el mouse.
- **Cómo se hacen:** `Audio/herramientas/build_menu_sfx.py` copia `Audio/fl/mecanica.flp`, escribe las notas de cada sonido en canales ya afinados (3x Osc, Fruity DX10, Fruit Kick; sin Sytrus), lo renderiza con `FL64.exe /R` (**FL tiene que estar cerrado**, si no ignora la orden) y deja el pico a la mitad del rango de su nivel. Luego `python Audio/herramientas/process_render.py menu`. Los sonidos están en `sounds.py`, proyecto `menu`.
- **Juego:** `src/client/menu/uiSound.ts` dice qué sonido toca cada botón (con pruebas). El menú del post carga solo los `ui_*` (`createSfx(isUiSound)`); dentro del juego los botones usan el reproductor del juego (`window.__sfx`).
- Diseño: `docs/superpowers/specs/2026-12-06-sonidos-botones-design.md`. Plan: `docs/superpowers/plans/2026-12-06-sonidos-botones.md`.
- Subido al playtest (v0.0.1.75). Sin commit todavía.

## Sesión del 6 y 7 de diciembre (noche): Night City y Neon City nuevas, botones al 40 %

- **Botones al 40 %:** `UI_GAIN = 0.4` en `src/client/menu/uiSound.ts`; `play()` de `pinball/audio.ts` acepta ganancia. Aldo los sentía muy fuertes.
- **Night City (`bgm_nocturna`):** balada de sintetizadores, 72 BPM, D menor, 32 compases (106.7 s). Emociones que pidió Aldo: soledad introspectiva, nostalgia y anhelo, desahogo, calma resignada (una parte de 8 compases para cada una). Referencia: playlists estilo Blade Runner; "no tanto piano". La primera versión (Rhodes y saxofón) la rechazó; la de sintetizadores la aprobó.
- **Neon City (`bgm_ciberciudad`):** synthwave cálido, 100 BPM, B menor, 32 compases (76.8 s). Referencias de estilo de Aldo: HOME "Resonance", Rosa Walton "I Really Want to Stay at Your House" y VØJ y Narvent "Memory Reboot". Entrada, verso, coro a medio tiempo con 808 y puente. Aprobada.
- **Generador (`flp_studio_engine.py`) arreglado para FL 2026:** el evento 0xAC trae 3 bytes (antes se leía como 4 y descolocaba tempo y canales: FL tocaba solo 4 compases); los clips del playlist miden 88 bytes; canales `kind="flex"` desde tres bancos de presets (ver `Audio/musica/README.md`); limitador transparente en el máster de las dos canciones. Pruebas en `Audio/herramientas/tests/test_flex_bank.py` (40 de 40 en verde).
- **Juego:** `musicaReglas.ts` con los nuevos BPM y compases; la prueba de tempos acepta de 60 a 160 BPM y loops de hasta 120 s. Unitarias 170 de 170, tipos y lint en verde. Subido al playtest (v0.0.1.86).
- **Falta:** rehacer las otras cuatro (Main Theme, Crypt Table, Space Station, Jungle Temple; siguen con Sytrus) y hacer el commit de todo lo de esta sesión (Aldo no lo ha pedido todavía).

## Sesión del 7 de diciembre (tarde): Jungle Temple nueva

- **Jungle Temple (`bgm_templo`)** rehecha con FLEX. Referencias de Aldo: "DK Island Swing" y "Jungle" de Terraria (solo estilo). Recorrido: versión en La dórico con swing (118 BPM); una versión en mayor alegre, rechazada; regreso a la dórica a 138 BPM con percusión que nunca para ("es más un todo rápido"); variante dark (La menor natural, pad/metales/steel una octava abajo, coro grave, taiko en cada compás); y al final *slowed + reverb* (5/6, 115 BPM). Aldo aprobó la slowed.
- Banco de FLEX sin abrir FL: `make_flex_bank_jungle.py` clona un estado de FLEX con otro nombre de preset; FLEX carga el sonido por nombre (comprobado con renders contra un nombre inexistente).
- Herramienta nueva `Audio/musica/tools/make_slowed.py` (cualquier pista: lentitud y reverb circulares, el loop sigue sin costura).
- Juego: `musicaReglas.ts` con `bgm_templo` a 115 BPM y 32 compases (66.78 s). Unitarias 170 de 170, tipos y lint en verde.
- **Neon City en slowed** (85 BPM, 90.35 s), aprobada: el juego usa `bgm_ciberciudad_slowed.wav` con `make_slowed.py --web-as bgm_ciberciudad`; el máster original queda como fuente.
- **Main Theme nueva** (112 BPM, Re menor, 32 compases, 68.57 s): ostinato de clavecín que nunca para (patrón de Terraria "Dungeon") con *oom-pah* de tuba y pizzicato y melodías cromáticas de fagot y oboe (estilo de "Gruntilda's Lair"). Aldo la escuchó y la aprobó (2026-12-07), sin slowed. Prueba nueva en `musicaReglas.test.ts`.
- El repositorio pasó a público el 2026-12-07.
- **Crypt Table y Space Station con FLEX**, aprobadas en *slowed* (Crypt Table 112 BPM, 68.57 s; Space Station 110 BPM, 69.82 s). Mismas melodías que las de Sytrus, instrumentos nuevos y capas nuevas (guitarras con distorsión y timbales; theremín y voces). Scripts `compose_crypt_table.py` y `compose_space_station.py`, banco `flex_bank_crypt.flp`, `make_slowed.py --soft-limit`. Unitarias 174 de 174, tipos y lint en verde.
- Ya no queda ninguna pista con Sytrus en el juego. **Falta:** probar toda la música nueva en Reddit (playtest).

## Sesión del 7 de diciembre (noche): bolas propias

- **Las 50 bolas de PinDungeon salen del juego:** Aldo las reserva para PinDungeon. Ahora hay 37 bolas hechas solo para PinDungeon Daily, todas con nombre en inglés (el menú está en inglés):
  - **Billar completo (16):** bola blanca con seis puntos rojos, lisas del 1 al 8 (la 8 propia) y rayadas del 9 al 15 (franja más ancha que el círculo del número). `herramientas/bolas_billar.py` → `herramientas/bolas_extra/`.
  - **Deportes (7):** fútbol (icosaedro truncado), baloncesto, béisbol, tenis, voleibol, boliche y golf.
  - **Espacio (8):** Tierra, Luna, Luna de sangre, Marte, planeta anillado; Sol, Júpiter y agujero negro animados (12 cuadros).
  - **Con líquido (5) y cápsula de gachapón:** bola adivina (triángulo flotando), bola de nieve (pino), pecera (pez y burbuja), lámpara de lava y ámbar (insecto). Figuras flotantes nuevas `tri`, `pine`, `fish`, `blob` y `bug` en `src/client/menu/liquid.ts`.
  - Deportes, espacio y líquido: `herramientas/bolas_nuevas.py` → `herramientas/bolas_nuevas/`. Ambos scripts usan el generador de PinDungeon como biblioteca, sin cambiar ese repositorio.
- **Convertir:** `python herramientas/convertir_bolas.py herramientas/bolas_extra herramientas/bolas_nuevas public/assets/bolas`. Ya no lee PinDungeon; borra los archivos de bolas que no están en el índice.
- **Bola por defecto:** `DEFAULT_BALL = 'blanca'` en `src/client/menu/records.ts` (antes `'acero'`). Si alguien tenía guardada una bola que ya no existe, el menú, `gameShell.ts` y la mesa usan la blanca (o la primera de la lista).
- Se quedaron fuera de la lista de ideas los guiños a otros juegos (cápsula de captura, esfera con estrellas, Creeper o TNT, comecocos y portal). Falta una segunda tanda: cibernéticas, discoteca, vinilo, ojo, calabaza, jade, comida y objetos.
- Unitarias 174 de 174, tipos y lint en verde.
