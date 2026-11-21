# Bitácora de PinReddit

## Estado actual (2026-11-21)

PinReddit es la entrada de Aldo al hackathon **Reddit's Game of the Day 2026** (Devpost). Es un juego diario de pinball hecho a partir de **PinDungeon** (repositorio aparte: `AldoZM/PinDungeon`), y se trabaja en un repositorio aparte "para no tener todo revuelto" (Aldo).

- **Repositorio:** https://github.com/AldoZM/PinReddit (privado). Local en `~/Documents/Codigo Abierto/PinReddit`. Aldo pidió hacerlo público, y al ver que se publicarían el arte de PinDungeon (`prueba/public/assets`) y el mockup con el "Mapa 1 Space Cadet", decidió **dejarlo privado por ahora** y hacerlo público cerca de la entrega, cuando la mesa sea propia. Antes de publicarlo hay que quitar del historial el arte de PinDungeon (o confirmar con Aldo que se puede publicar) y las referencias a Space Cadet.
- **Ramas:**
  - `main`: solo el README y el `.gitignore`.
  - `prueba-tecnica`: todo lo de esta sesión. **La siguiente sesión empieza aquí.**
- **Ya está hecho:**
  - una prueba técnica jugable: mesa en 3D dibujada como pixel art con toon, con la física de PinDungeon y un riel de alambre con altura;
  - un visor del mockup 3D de Gemini (Blender) con el mismo estilo.
- **Todavía no se ha hecho:**
  - nada dentro de Reddit (falta `devvit login`);
  - la física de la mesa de Gemini;
  - el juego diario: semilla del día, tabla, compartir.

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

## Decisiones de Aldo (2026-11-21)

1. **Idea:** "el cuarto del día": una mesa diaria, igual para todos (semilla del día).
2. **Meta del jugador:** puntos con **3 bolas**, con bono si se completa la mesa.
3. **Comunidad:** compartir el resultado como comentario y, más adelante, cuartos hechos por la comunidad para que el juego siga vivo sin que Aldo le meta mano. **Primero el juego; la comunidad va después**, cuando haya "cimiento para alojar a los usuarios".
4. **Tecnología:** **three.js** para dibujar.
5. **Look:** **3D visto en pixel art**, con una cámara inclinada como la de Space Cadet, y **toon shader combinado con pixel art**. Que visualmente recuerde a Space Cadet.
6. **Rieles:** lo que más le llama la atención es ver la bola pasar por rieles e interactuar con el entorno. Se eligió la opción A: **física plana con rieles con altura** (no física 3D completa).
7. **Reusar lo de PinDungeon:** arte, números de física y lógica de rieles.
8. **Mesa:** Gemini hace el mockup en Blender. Se usa como base.

## Ojo: propiedad intelectual

El prototipo de Aldo (`index.html`, `index-2.html`) y el mockup de Gemini se basan en el **"Mapa 1 Space Cadet"**: copian su acomodo y usan sus nombres (re-entry lanes, chute Hyperspace, rampa de combustible, hazard targets, medallas, banco de misión). Space Cadet es de Microsoft.

- **Recomendación de Claude, sin respuesta de Aldo todavía:** usar el mockup como base técnica ahora y, **antes de la entrega**, cambiar el acomodo y los nombres por unos propios con el tema del calabozo.
- **Inspirarse en la cámara y en cómo funcionan las misiones está bien;** copiar la mesa puede descalificar la entrada o traer problemas legales.
- Es la misma regla de PinDungeon (`PixelArtClaude/GUIA_DETALLE.md`: nada de nombres ni diseños de otros juegos) y lo que pidió Aldo sobre Isaac: referencia, no copia.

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
- **Resultado:** el modelo pasa al estilo sin tocarlo. Es solo lo que se ve: **todavía no tiene física.**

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

## Cómo se trabaja (igual que PinDungeon)

- **Aldo decide;** se pregunta una cosa a la vez. "Se ve bien" aprueba solo lo mostrado.
- **Diseño antes de código:** para trabajo grande, diseño en `docs/` y plan antes de programar. La prueba técnica fue un experimento y su código se tira.
- **Medir, no adivinar:** sondas sin ventana y capturas, y criticar el resultado antes de enseñarlo.
- **Enseñar en Safari:** la página corriendo, no solo capturas.
- **Commits:** chicos, en español, a nombre de Zetinaa3 y **sin firmas de IA**. Push solo cuando Aldo lo pide. `main` no se toca; se trabaja en ramas.
- **Gemini** hace los mockups de Blender y Claude los integra. Antes de abrir un `.blend` ajeno, Blender va con `--disable-autoexec`.

## Pendiente para la siguiente sesión

1. **Devvit:** Aldo corre `! npx devvit login`. Después:
   - crear la app de Devvit Web con la plantilla oficial;
   - meter la prueba en un post de un subreddit de prueba;
   - medir en el celular de Aldo: fps, carga, táctil y sonido. Es la prueba de rendimiento que más importa: la escena se dibuja dos veces por cuadro.
2. **Física de la mesa de Gemini:** que `generar_mapa_pinball.py` también exporte un JSON con muros, bumpers, blancos y las curvas de las rampas, los rieles y los niveles elevados. Así la física y el dibujo salen de la misma fuente. Las rampas y los rieles usan `rail.js`; el balcón y la cámara elevada pueden ser "pisos" con su propia física plana a otra altura.
3. **Acomodo propio:** decidir con Aldo cuándo se cambia el "Mapa 1 Space Cadet" por una mesa propia del calabozo (nombres y acomodo). Recomendación: antes de pulir arte.
4. **El juego diario** (diseño escrito antes de programar):
   - mesa del día con semilla;
   - 3 bolas y puntos;
   - tabla del día en Redis;
   - tarjeta para compartir como comentario.
5. **Después,** cuando el juego esté firme: la comunidad (cuartos hechos por jugadores, que se eligen con votos de Reddit) y la entrega (README, video, subreddit de prueba).

## Calendario sugerido (17 días al 2026-11-21)

- **Días 1-2:** prueba técnica. ✓ Parte local hecha; falta Reddit y el celular.
- **Días 3-10:** juego del cuarto, mesa del día, tabla y compartir. Al terminar ya hay algo que se puede entregar.
- **Días 11-14:** editor y cuartos de la comunidad, si da tiempo.
- **Días 15-17:** pulir, probar en celular y entregar.
