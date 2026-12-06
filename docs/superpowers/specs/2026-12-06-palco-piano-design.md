# Palco del Gran Piano: segundo piso de la mesa GRAND PIANO

Fecha: 2026-12-06. Rama: `feat/pulido-efectos`. Entrega del hackathon: 2026-12-08.
Base: el pulido del mismo día (`2026-12-06-pulido-mesa-piano-design.md`), todavía sin commit.

## Intención

Aldo quiere que la mesa del piano tenga un **segundo piso** como el de Space Cadet: algo llamativo, elevado, donde pasen cosas que **suman puntos**. Se toma la idea (una estructura elevada grande con una meta propia), no la mesa de Space Cadet: el acomodo, las piezas y el arte siguen siendo nuestros y con tema de piano.

- **Meta:** un palco elevado sobre el Gran Piano al que llegan dos rampas, donde la bola se detiene, prende luces y, con tres visitas, da un bono grande ("SINFONÍA"). Que se vea desde la cámara del juego y que el jugador entienda qué tiene que hacer.
- **No meta:** una mesa pequeña arriba con su propia paleta (segunda capa de física, opción descartada por riesgo antes del 8 de diciembre); cambiar las otras cinco mesas.
- **Anti-meta:** que el palco rompa lo que ya funciona: atorones, rampas que dejan de entrar, un lanzador que falla más, la cripta de la mesa de Gemini que deja de funcionar, o que vuelva la maraña de alambres que se quitó en el pulido.

## Enfoques considerados

- **A. Palco con lock (elegido por Aldo).** Usa el lock que ya tiene el motor (la cripta de la mesa de Gemini: la bola sube, se detiene en una cámara elevada, suma y baja por uno de dos rieles alternando). Cabe en un día.
- **B. Palco de paso (respaldo).** La bola cruza el palco por un riel sin detenerse y prende luces al pasar. Más sencillo, menos llamativo. Aldo: "si no me llama la atención vamos con la B". Se decide viendo las capturas de A.
- **C. Mesa pequeña con paleta.** Descartada: segunda capa de física en el motor de las 6 mesas, no alcanza.

## Qué se construye

### 1. El palco (generador `Mapa3D/mapas/generar_mapa_06_piano.py`)

- Una plataforma elevada sobre el Gran Piano, en la esquina superior derecha, donde hoy termina la rampa roja (`R2_GrandHarpCenterRamp`, en 290, 96, z 60). Es el lugar que el generador ya llama `grand_piano_symphony_lock` en `zonas_interactivas`.
- Debe leerse como "otro piso": barandal dorado, piso de otro color que la mesa y **3 lámparas grandes** (apagadas, encendidas) que el juego prende una por visita. La tapa del piano se queda como techo del palco y se sigue animando.
- El **punto del lock** queda sobre la plataforma, a la altura del final de R2 (z ≈ 60), para que R2 llegue sin subir más que hoy.
- La plataforma cubre el arpa y las cuerdas del piano (quedan debajo del palco) y llega hasta debajo de la tapa, que queda como su techo. Las teclas del frente del piano siguen visibles.

### 2. Rampas y salidas (curvas del JSON)

- **R2 (rampa roja)** termina en el lock del palco.
- **R3 (puente del órgano)** también termina en el lock: su alambre baja del puente (222, 66, z 66) hasta el palco. Con eso R3 deja de tener bajada propia y el costado derecho tiene un alambre menos.
- **Dos salidas del lock, alternando** (como la cripta):
  - **derecha:** el alambre que hoy usa R2 (por detrás de las teclas hasta el colector, luego el tramo de R4 al carril derecho);
  - **izquierda:** un alambre nuevo que cruza **por la parte de arriba de la mesa**, por detrás del puente del órgano y de los bumpers, y se une al alambre de R1 (`R1_LeftStaffWireform`) para bajar al carril izquierdo. Al salir de z 60 siempre va de bajada, así que no se repite el problema de la ruta vieja por arriba (que subía y frenaba la bola).
- **R1, R4 y el VUK** no cambian.
- **Respaldo para la salida izquierda:** si no cabe limpia (choca con el puente del órgano o la rampa R3, o tapa los bumpers en la revisión de cámara), las dos salidas van por la derecha y el palco conserva el lock y las luces. Se avisa a Aldo.

### 3. Reglas y puntos (juego, `pindungeon-daily`)

- Cada vez que la bola llega al lock del palco: **3 000 puntos**, se detiene unos 0.8 s (como la cripta) y se prende la siguiente lámpara.
- Con la tercera lámpara: **bono "SINFONÍA" de 15 000** y las lámparas se apagan para empezar otra vez.
- Las lámparas encendidas se conservan entre bolas y se reinician al empezar una partida.
- Las rampas R2 y R3 ya no dan su premio de bajada (`pianoR2`, `pianoR3`); sus puntos pasan al palco. El arranque de cada rampa (`rail_in`) se avisa igual que hoy.
- **Avisos en pantalla (en inglés, como todo el juego):** al llegar, "BALCONY 1/3", "BALCONY 2/3"; en la tercera, aviso grande "SYMPHONY!" con los puntos. Si la fuente del marcador no tiene "/", se escribe "BALCONY 1 OF 3". La tapa del piano se levanta y brilla en cada llegada (la animación que ya existe).
- **Las salidas del lock dan 500 puntos** (`rielBajada`, igual que en la cripta).
- **Música (`src/client/audio/pianoReglas.ts`):** una llegada al palco cuenta como rampa completa para el acorde y para el arco de 8 notas (Octave Bonus), así el arco se llena igual que hoy. La salida del palco toca la melodía de bajada de la rampa que trajo la bola (la de R2 o la de R3), con las mismas rotaciones de hoy. Las lámparas del órgano siguen prendiéndose al subir R3.

### 4. Motor compartido (`fisicaGemini.js`)

- Hoy el lock está fijo para la mesa de Gemini: alterna entre los rieles `r3` y `r4` y da siempre el premio `lock`. Se vuelve configurable por mesa (rieles de salida, premio y contador de lámparas). **La cripta de Gemini sigue igual** y sus pruebas lo cuidan.
- El aviso "CRYPT LOCK" de `juegoGemini.js` sale solo en la mesa de Gemini; en el piano sale el del palco.

## Lo que no se toca

- R1, R4, el VUK, los bumpers, la parte de abajo y todo lo que dejó el pulido.
- Los nombres de mallas que anima `interaccionPiano.js` (incluida la tapa `GrandPiano_Lid_*`).
- Las otras cinco mesas.

## Cómo se verifica

**Base (pulido de hoy):** `sim_gemini.mjs 150 piano`: 0 atorones; r1 117, r2 60, r3 65, r4 124, vuk 53; bumpers 329; 1 empujón. `sonda_lanzador.mjs piano`: 219 de 220. Revisión de cámara: 12 de 12.

**Para aceptar:**
- 0 atorones y lanzador ≥ 214 de 220.
- El palco recibe la bola: en la simulación de 150 bolas, al menos 60 llegadas al lock (R2 + R3 de hoy suman 125), al menos un bono SINFONÍA, y las dos salidas se usan.
- R1, R4 y VUK con al menos la mitad de sus entradas de la base.
- Ninguna bola se queda en el lock ni en sus salidas (una salida sin fuerza regresa al lock y vuelve a salir, como en la cripta).
- La revisión de cámara (`revisar_vista_piano.py`) sigue en verde con bumpers ≥ 0.9 y teclas ≥ 0.6 (el chequeo del arpa se cambia por el del palco), y suma: el palco y sus 3 lámparas visibles; las salidas del lock siempre de bajada; nada de alambres en el centro.
- Pruebas: `npm test`, `npm run test:fisica` (incluida la cripta de Gemini) y `npm run build` en verde, con pruebas nuevas para el lock configurable y para SINFONÍA.
- Capturas de celular y computadora sin errores de página, y una captura con la bola en el palco y las lámparas encendidas.
- Miniatura del menú regenerada.
- Aldo ve las capturas y decide: A se queda, o se cambia a B. Commit solo con su visto bueno.

## Lo que se deja al constructor

- La forma exacta de la plataforma, el barandal y las lámparas, mientras se lean desde la cámara y no tapen bumpers ni teclas.
- La ruta exacta de la salida izquierda dentro de las reglas de arriba.
- Los colores, dentro de la paleta E32 que ya usa la mesa.

## Decisiones de Claude (para revisar)

- Lo implementa Claude, como el pulido.
- El palco va sobre el Gran Piano porque ahí ya termina R2 y el generador ya tiene la zona `grand_piano_symphony_lock`; poner el palco en otro lado obliga a rehacer R2.
- R3 se une al palco (era "quito una rampa" en la propuesta): sigue siendo rampa, pero su bajada propia desaparece.
- Puntos: 3 000 por visita y 15 000 por SINFONÍA, por encima de la rampa más cara de hoy (R2, 2 500), para que el palco sea la meta de la mesa.
- Las lámparas se conservan entre bolas (en Space Cadet el progreso tampoco se pierde al perder una bola).
- El palco tapa el arpa del piano: lo llamativo pasa a ser el palco y el arpa era la parte más enredada.
- Los avisos van en inglés ("BALCONY", "SYMPHONY!"), como el resto del juego.
- La música trata la llegada al palco como rampa completa, para que el Octave Bonus no se vuelva más difícil.
- La opción B no se prepara por adelantado: si Aldo la elige, es un plan corto aparte.

## Revisión: palco lateral izquierdo (aprobado por Aldo el 6 de diciembre)

Al ver las capturas, Aldo pidió sacar el palco del fondo ("para que no esté tan saturado arriba") y ponerlo a media mesa en el costado izquierdo. Esta sección reemplaza los puntos 1 y 2 de "Qué se construye"; las reglas y puntos (3) y el motor (4) no cambian.

- **Dónde:** un palco de teatro pegado al muro izquierdo, de `y ≈ 286` a `404` y de `x ≈ 18` a `54`, con piso a `z ≈ 40`. Queda a la izquierda de la boca de la rampa azul y del banco de 4 teclas, que siguen a la vista (la cámara mira hacia la derecha desde ahí).
- **Cómo se ve:** piso carmesí, parapeto dorado mirando a la mesa con las 3 lámparas encima, postes dorados y un telón carmesí con remate dorado en el borde de atrás. Sin techo, para que la cámara vea la bola en el lock.
- **Quién llega:**
  - **R1 (rampa azul):** su alambre ya baja por ese muro; ahora entra al lock `(36, 318, 42)`.
  - **R2 (rampa roja):** sigue subiendo al piano; desde ahí su alambre baja por debajo del puente del órgano (la ruta ya probada), entra al domo de R1 y comparte su alambre hasta el lock.
- **Salida:** una sola, el resto del alambre de R1 hasta el carril izquierdo.
- **R3** vuelve a bajar por la derecha hasta el colector y comparte el alambre de R4, como en el pulido. **Se quita el palco de arriba**: la esquina del piano vuelve a como quedó con el pulido, con un alambre menos (el de R2 ya no baja por la derecha).
- **Música:** la salida toca la melodía de la rampa que llegó (R1 o R2), como antes.
- **Para aceptar** cambia solo esto: al menos 60 llegadas al lock en 150 bolas (R1 + R2), la salida sin reintentos, y la revisión de cámara con el palco ≥ 0.6, sus lámparas ≥ 0.8, el arpa ≥ 0.45 y los chequeos de alambres por zona.

**Decisión de Claude (para revisar):** la propuesta decía que la rampa roja giraría a la izquierda para subir al palco. Se cambió porque para llegar tendría que cruzar por encima de la rampa azul arriba a la izquierda, y eso vuelve a saturar la parte de arriba. Con R1 y R2 llegando por alambres que ya existen no se agrega ningún cruce.
