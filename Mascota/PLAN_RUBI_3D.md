# Rubi en 3D low poly: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Meta:** un modelo low poly de Rubi con esqueleto y tres animaciones (`reposo`, `risa` y `enojo`), en `.glb`, que en el juego sale como busto en el tablero del celular y de cuerpo entero junto a la mesa en la computadora. Se ríe al perder la bola y se enoja al pasar el récord, que se guarda en el servidor.

**Arquitectura:**
- **El modelo:** se construye en Blender 5.2 con scripts por fase, siguiendo las fases y las comprobaciones de la skill `blender-image-to-3d`.
- **La cara:** un parche con su propia textura. En el juego, la cara se cambia moviendo `offset` sobre un atlas de caras sacado 1 a 1 de los pixeles de Aldo.
- **En el juego:** un módulo `rubi.js` con su propio canvas, renderer, escena, cámara y `AnimationMixer`. Las decisiones (modo, récord, parpadeo, cara) van en un módulo puro, `rubiLogic.js`, con pruebas.
- **El récord:** vive en el Redis de Devvit.

**Tecnologías:**
- Blender 5.2 (`"/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"`) y Aseprite 1.3.18 (`E:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe`);
- Python con Pillow y numpy;
- three.js 0.187, Vite 8, Devvit Web 0.15.4 con Hono;
- pruebas con `node --test` (`npm run test:unit`).

**Diseño:** `Mascota/DISENO_RUBI_3D.md` (commit 61e04bc). Quien implemente lee los dos documentos.

## Reglas globales

- **Código en inglés,** con comentarios breves en `//` (o `#` en Python). Los textos para Aldo (bitácoras y documentos) van en español, sin jergas.
- **Nombres de animación** exactos: `reposo`, `risa` y `enojo`.
- **Presupuesto:** de 2,000 a 4,000 triángulos, máximo 4 huesos por vértice, unos 20 huesos, el `.glb` en menos de 300 KB y la textura del cuerpo de 256×256.
- **Texturas:** `NearestFilter`, sin mipmaps, `MeshBasicMaterial` y la paleta de `Mascota/Rubi/pixel/rubi_caras_paleta.gpl`.
- **La cara se recorta 1 a 1 de los pixeles de Aldo,** sin escalar. Solo se cubren con piel (índice 29) los mechones de pelo que crucen el recorte.
- **Caras:** la 04 en `reposo` (con parpadeo de 45, 90 y 45 ms, cada 2 a 5 s al azar), la 12 en `risa` y la 07 en `enojo` (con parpadeo).
- **Modo:** cuerpo entero si a un lado de la mesa sobran al menos 160 px reales; si no, busto.
- **Récord:** se enoja una sola vez por partida, cuando `score > best` y `best > 0`. Al perder la última bola se ríe una sola vez (`drain` sí, `game_over` no).
- **Commits:** sin `Co-Authored-By` ni ninguna firma de IA. Antes de cada commit hay que revisar `git diff --cached`, porque otro agente puede compartir el índice, y agregar solo los archivos propios. Rama `prueba-tecnica`. El push solo con permiso de Aldo.
- **No tocar:**
  - no correr `Mascota/herramientas/animacion/export_all.py`, porque borra los retoques;
  - no tocar los generadores de `Mapa3D/` ni sus `.md`.
- **Revisiones de Aldo:** hay cuatro (tareas 2, 4, 5 y 9). Entre una y otra no se le pide aprobación. Las imágenes se le muestran grandes (x3 o más), una por fila y centradas en la pieza, y los videos se abren en Edge.

## Puntos a vigilar en la revisión

1. **Pantalla muy baja** (Reddit en el celular, 375×560): el busto no debe tapar el marcador ni la mesa. Prueba: captura a 375×560 en la tarea 9.
2. **Cambio de tamaño o de orientación a media partida:** pasa de busto a cuerpo entero sin recargar y sin perder la animación que va. Prueba: captura después de un `resize` en la tarea 9.
3. **El `.glb` no carga** (404 o sin red): el juego sigue sin Rubi y sin errores en el ciclo. Prueba: URL mala en la tarea 8.
4. **Reacciones encimadas** (dos `drain` seguidos, o récord y `drain` en el mismo segundo): gana la última y siempre vuelve a `reposo`. Prueba: `faceFor` y `nextClip` en la tarea 6.
5. **Sin servidor o sin `localStorage`** (build de itch.io, modo privado o usuario anónimo): el récord vale 0 y nada truena. Prueba: `loadBest` con `fetch` y `storage` falsos en la tarea 7.

---

## Archivos

- `Mascota/Rubi/3d/`: `ref/`, `asset-brief.md`, `CH_Rubi_master.blend`, `build/NN_*.py` (copiados de `assets/build_template.py` de la skill), `review/`, `textures/`, `export/rubi.glb`.
- `Mascota/herramientas/3d/face_atlas.py` y `test_face_atlas.py`: el atlas de caras.
- `pindungeon-daily/public/assets/personajes/rubi.glb` y `rubi_caras_atlas.png`: las copias que usa el juego.
- `pindungeon-daily/src/client/pinball/rubiLogic.js` y `rubiLogic.test.ts`: decisiones puras.
- `pindungeon-daily/src/client/pinball/best.js` y `best.test.ts`: el récord del lado del cliente.
- `pindungeon-daily/src/server/core/best.ts` y `best.test.ts`, más `src/server/routes/api.ts` y `src/shared/api.ts`: el récord del lado del servidor.
- `pindungeon-daily/src/client/pinball/rubi.js`: el visor 3D.
- `pindungeon-daily/src/client/pinball/rubiGlb.test.ts`: lee el `.glb` y comprueba el contrato.
- **Se modifican:** `src/client/game.html`, `src/client/game.css`, `src/client/pinball/juegoGemini.js` (`acomodar`, `efecto` y `loop`) y `src/client/pinball/tablero.js` (`medir` y `dibujar`, para el acomodo A).

`SKILL` = `C:/Users/aldo-/.claude/skills/blender-image-to-3d`. `$BLENDER` = la ruta de Blender de arriba.

---

### Task 1: Brief, referencias y archivo maestro

**Archivos:** crear `Mascota/Rubi/3d/asset-brief.md`, `ref/front_t.png`, `ref/front_a.png` y `CH_Rubi_master.blend`.

**Produce:** las colecciones de la skill (REF, HIGH, LOW, RIG_DEF y EXPORT), la escala (1 unidad = 1 m, Z arriba, viendo hacia -Y y origen en el piso) y la altura de 1.0 m (inferida, porque es chibi y solo vive en el juego).

- [ ] **Paso 1:** leer `SKILL/SKILL.md`, `references/categories.md` (sección de personajes) y `references/delivery-and-acceptance.md`.
- [ ] **Paso 2:** recortar de `Mascota/Rubi/ilustraciones/rubi_pose_t_y_a.webp` las dos vistas (la T a la izquierda y la A a la derecha) a `ref/front_t.png` y `ref/front_a.png`, con la misma escala y la misma línea de piso y con el fondo blanco hecho transparente.
- [ ] **Paso 3:** escribir `asset-brief.md` con la estructura exacta de la Fase 0 de la skill.
  - `ASSET CH_Rubi`, `TARGET` three.js `.glb`.
  - Altura en pantalla: unos 60 px (busto en el celular) y unos 200 px (cuerpo entero).
  - En `INFERRED` van el lado, la espalda y la profundidad de todo.
- [ ] **Paso 4:** correr `"$BLENDER" --background --python SKILL/scripts/init_master.py -- --out Mascota/Rubi/3d/CH_Rubi_master.blend --name CH_Rubi --height 1.0 --ref-front Mascota/Rubi/3d/ref/front_t.png --ref-extra Mascota/Rubi/3d/ref/front_a.png --cam-elev 0 --cam-az 0 --cam-lens 50`.
  - Esperado: termina sin error y el `.blend` existe.
- [ ] **Paso 5:** commit de `Mascota/Rubi/3d/` con el mensaje "Mascota 3D: brief, referencias y archivo maestro de Rubi".

### Task 2: Bloque gris y silueta (revisión 1 de Aldo)

**Archivos:** crear `build/02_blockout.py` y `review/02_blockout/`.

**Consume:** el maestro de la tarea 1. **Produce:** los centros de las articulaciones en sus posiciones finales: `hips`, `spine`, `chest`, `neck` y `head`, y por lado `shoulder`, `upper_arm`, `forearm`, `hand`, `thigh`, `shin` y `foot`. Se guardan como constantes en `build/joints.py` y las importan las tareas 3 y 5.

- [ ] **Paso 1:** escribir `02_blockout.py`. Lleva solo las masas principales en LOW:
  - cabeza con el volumen del pelo, torso, cadera y extremidades;
  - las botas, la bolsa y las manos, como objetos aparte;
  - cada constante con un comentario de la vista de donde salió, o `# inferred`.
- [ ] **Paso 2:** sacar los renders con `review_render.py --blend ... --out .../review/02_blockout --collections LOW --views front,side,back --ref-cam 0 0 50 --mode silhouette --gameplay-px 128`.
- [ ] **Paso 3:** medir con `python SKILL/scripts/compose_review.py --ref ref/front_t.png --render review/02_blockout/silhouette_front.png --out review/02_blockout/compare_front.png --measure --gameplay-px 128`.
  - Esperado: IoU ≥ 0.85, cada banda de ancho dentro de 0.05 y las proporciones del brief dentro del 5%. Si no, se ajustan las constantes y se repite.
- [ ] **Paso 4: revisión 1.** Mostrarle a Aldo la hoja de comparación de frente y los renders de lado y de espalda (en modo clay), con la lista de lo inferido. Lo que corrija se aplica y se repiten los pasos 2 y 3.
- [ ] **Paso 5:** commit con el mensaje "Mascota 3D: bloque gris de Rubi aprobado".

### Task 3: Formas low poly

**Archivos:** crear `build/03_forms.py`.

**Consume:** `build/joints.py`. **Produce:** las mallas LOW finales:
- `CH_Rubi_Body_LOD0`, `CH_Rubi_Hair_LOD0`, `CH_Rubi_Jacket_LOD0`, `CH_Rubi_Boots_LOD0`, `CH_Rubi_Bag_LOD0` y `CH_Rubi_HairClip_LOD0`;
- `CH_Rubi_Face_LOD0`: el parche plano de la cara, que el fleco tapa por arriba.

- [ ] **Paso 1:** escribir `03_forms.py`:
  - pelo de 12 a 16 picos;
  - chamarra abierta con el cuello levantado;
  - botas con plataforma;
  - bolsa de candado;
  - broche de cerradura;
  - el parche de la cara al frente de la cabeza, entre las cejas y la barbilla.
- [ ] **Paso 2:** comprobar con `"$BLENDER" --background --python SKILL/scripts/validate.py -- --blend Mascota/Rubi/3d/CH_Rubi_master.blend --collections LOW --budget-tris 4000`.
  - Esperado: sin FAIL y con 4,000 triángulos o menos.
- [ ] **Paso 3:** repetir los pasos 2 y 3 de la tarea 2 en modo `clay`.
  - Esperado: IoU ≥ 0.90, bandas dentro de 0.03 y proporciones dentro del 2%.
- [ ] **Paso 4:** commit con el mensaje "Mascota 3D: formas low poly de Rubi".

### Task 4: Atlas de caras y texturas (revisión 2 de Aldo)

**Espera a que Aldo termine de retocar `Mascota/Rubi/animacion/rubi_04_neutral.aseprite` y `rubi_07_molesta.aseprite`.** Si no ha terminado, los pasos 1 y 2 se hacen después de la tarea 5.

**Archivos:**
- crear `Mascota/herramientas/3d/face_atlas.py` y `test_face_atlas.py`;
- crear `Mascota/Rubi/3d/textures/rubi_caras_atlas.png`, `rubi_cara_neutral.png` y `rubi_body.png`;
- crear `build/04_uv_texture.py`.

**Produce el atlas:**
- es una rejilla de 4×2 celdas del mismo tamaño, indexada con la paleta de las caras;
- **orden fijo de las celdas:** 0 = 04 abierta, 1 = 04 medio, 2 = 04 cerrada, 3 = 12 riendo, 4 = 07 abierta, 5 = 07 medio, 6 = 07 cerrada, 7 = vacía;
- `rubi_cara_neutral.png` es la celda 0 sola y es la que lleva el `.glb`.

- [ ] **Paso 1:** escribir el test `test_face_atlas.py::test_cells_are_1_to_1`:
  - para cada celda, cada pixel que no sea piel de relleno es idéntico al pixel de origen en `(crop_x + x, crop_y + y)`;
  - el atlas mide `(4 * cell_w, 2 * cell_h)`;
  - la paleta es la de `rubi_caras_paleta.gpl`.

  Correr `python Mascota/herramientas/3d/test_face_atlas.py`. Esperado: FAIL (no existe `face_atlas`).
- [ ] **Paso 2:** escribir `face_atlas.py` con `build_atlas(sources: dict[str, list[Image]], crops: dict[str, tuple[int, int, int, int]]) -> tuple[Image, int, int]`.
  - Los cuadros 1 a 4 de cada `.aseprite` se exportan con `Aseprite.exe -b rubi_XX.aseprite --save-as frame{frame}.png`. La 12 sale de `Rubi/pixel/caras/rubi_cara_12_riendo.png`.
  - Los recortes se miden por cara para que entren piel, ojos, cejas, nariz, boca y rubor.
  - Los índices de pelo (`HAIR` en `Mascota/herramientas/animacion/caras.py`) dentro del recorte se pintan con el índice 29.
  - Correr el test. Esperado: PASS.
- [ ] **Paso 3:** escribir `04_uv_texture.py`:
  - UV del cuerpo y textura de 256×256 pintada en pixel con la paleta: top con llave, cinturón de llaves, gargantilla, rayas de las medias, hebillas, cierres y aretes, con las sombras pintadas;
  - material `M_Rubi_Body` para el cuerpo y `M_Rubi_Face` para el parche, con `rubi_cara_neutral.png` y UV de 0 a 1;
  - las dos imágenes con interpolación `Closest`.
- [ ] **Paso 4:** `review_render.py ... --mode material --views front,side,back,threequarter --gameplay-px 128` y `validate.py ... --require-uv`. Esperado: sin FAIL.
- [ ] **Paso 5: revisión 2.** Mostrarle a Aldo el modelo pintado y el atlas a x6, y abrirle el atlas en Aseprite. Sus retoques se comparan contra una copia guardada antes y se anotan en `Mascota/GUIA_ANIMACION.md`. El test del paso 1 debe seguir pasando, salvo en los pixeles que él cambió a propósito (se anotan).
- [ ] **Paso 6:** commit con el mensaje "Mascota 3D: atlas de caras 1 a 1 y texturas de Rubi".

### Task 5: Esqueleto, pesos y animaciones (revisión 3 de Aldo)

**Archivos:** crear `build/05_rig.py` y `build/06_anim.py`.

**Consume:** `build/joints.py` y las mallas de la tarea 3. **Produce:**
- la armadura `CH_Rubi_Armature`, con huesos `DEF-<nombre>` (los de la tarea 2 más `root`);
- las acciones `reposo` (de 2 a 4 s, en ciclo, con el último cuadro igual al primero), `risa` (cerca de 1.2 s) y `enojo` (cerca de 1.2 s), las dos últimas terminando en la pose de `reposo`.

- [ ] **Paso 1:** leer `SKILL/references/rigging-animation.md` y las skills `timing-principle-mastery`, `anticipation-mastery` y `slow-in-out-mastery`.
- [ ] **Paso 2:** escribir `05_rig.py`:
  - las piezas rígidas van con un solo hueso: botas a `foot`, bolsa a `hips` y broche y parche de cara a `head`;
  - la piel y la ropa van por cercanía, con 4 influencias como máximo.
- [ ] **Paso 3:** escribir `06_anim.py` con los movimientos del diseño, poco y claro:
  - `reposo`: respiración y balanceo apenas visibles;
  - `risa`: cabeza un poco atrás y rebote de hombros;
  - `enojo`: anticipación corta, brazos cruzados o puños, y cabeza ladeada.
- [ ] **Paso 4:** `validate.py ... --budget-tris 4000 --max-influences 4 --require-uv`. Esperado: sin FAIL y todos los vértices con peso.
- [ ] **Paso 5: revisión 3.** Sacar un video de cada acción con `review_render.py ... --action <nombre> --mode material`, a cuerpo entero y en busto, y abrirlos en Edge para Aldo. Sus correcciones se aplican en `06_anim.py`.
- [ ] **Paso 6:** commit con el mensaje "Mascota 3D: esqueleto y animaciones reposo, risa y enojo".

### Task 6: Exportar el `.glb`, comprobar su contrato y la lógica pura

**Archivos:**
- crear `Mascota/Rubi/3d/export/rubi.glb` y copiarlo a `pindungeon-daily/public/assets/personajes/rubi.glb`;
- copiar `rubi_caras_atlas.png` a `public/assets/personajes/`;
- crear `src/client/pinball/rubiGlb.test.ts`, `rubiLogic.js` y `rubiLogic.test.ts`.

**Produce (`rubiLogic.js`):**
- `chooseMode(viewportW: number, tableCssW: number): "bust" | "full"`: devuelve `"full"` si `(viewportW - tableCssW) / 2 >= 160`;
- `FACE_CELLS = { neutral: [0, 1, 2], laugh: [3], angry: [4, 5, 6] }`, `ATLAS = { cols: 4, rows: 2 }`;
- `faceFor(clip: "reposo" | "risa" | "enojo"): "neutral" | "laugh" | "angry"`;
- `nextClip(current, requested: "risa" | "enojo" | null, finished: boolean): "reposo" | "risa" | "enojo"`: lo pedido reemplaza a lo que va, y si lo que va terminó, vuelve a `reposo`;
- `reactionFor(evKind: string): "risa" | null`: `drain` da `"risa"`; todo lo demás, incluido `game_over`, da `null`;
- `shouldGetAngry(score: number, best: number, alreadyAngry: boolean): boolean`;
- `blinkDelay(rand: () => number): number` en [2000, 5000] y `BLINK = [{ cell: 1, ms: 45 }, { cell: 2, ms: 90 }, { cell: 1, ms: 45 }]`. El índice de celda es relativo a la cara.

- [ ] **Paso 1:** correr `"$BLENDER" --background --python SKILL/scripts/export_delivery.py -- --blend Mascota/Rubi/3d/CH_Rubi_master.blend --out Mascota/Rubi/3d/export --name rubi --format GLB --collections LOW,RIG_DEF --engine three.js --inferred "side,back,depth"`.
  - Después, `roundtrip.py -- --file .../export/rubi.glb --out .../review/roundtrip --expect-height 1.0`. Esperado: llegan las 3 acciones y la altura es 1.0 ± 0.02.
- [ ] **Paso 2:** escribir `rubiGlb.test.ts`. Lee el chunk JSON de `public/assets/personajes/rubi.glb` y comprueba:
  - `animations` se llama exactamente `["enojo", "reposo", "risa"]` (ordenado);
  - todos los `samplers` tienen `magFilter === 9728` (NEAREST);
  - existen los materiales `M_Rubi_Body` y `M_Rubi_Face`;
  - la suma de triángulos de las primitivas es de 4,000 o menos;
  - el archivo pesa menos de 300 KB.

  Correr `npm run test:unit` dentro de `pindungeon-daily`. Esperado: PASS (o FAIL con el dato que hay que corregir en Blender).
- [ ] **Paso 3:** escribir `rubiLogic.test.ts` con estos casos:
  - `chooseMode(375, 375) === "bust"`, `chooseMode(1280, 380) === "full"` y `chooseMode(700, 380) === "full"` (sobran justo 160);
  - `shouldGetAngry(100, 0, false) === false` (primera partida), `shouldGetAngry(100, 100, false) === false` (empate), `shouldGetAngry(101, 100, false) === true` y `shouldGetAngry(101, 100, true) === false`;
  - `reactionFor("drain") === "risa"` y `reactionFor("game_over") === null`;
  - `nextClip("risa", "enojo", false) === "enojo"`, `nextClip("risa", null, true) === "reposo"`, `nextClip("reposo", "risa", false) === "risa"`;
  - `faceFor("risa") === "laugh"`;
  - `blinkDelay(() => 0) === 2000` y `blinkDelay(() => 0.999) <= 5000`.

  Correr `npm run test:unit`. Esperado: FAIL.
- [ ] **Paso 4:** escribir `rubiLogic.js` con esas firmas. Correr `npm run test:unit`. Esperado: PASS.
- [ ] **Paso 5:** commit con el mensaje "Rubi: glb exportado, contrato del glb y logica de reacciones con pruebas".

### Task 7: El récord en el servidor y en el cliente

**Archivos:**
- crear `src/server/core/best.ts`, `src/server/core/best.test.ts`, `src/client/pinball/best.js` y `src/client/pinball/best.test.ts`;
- modificar `src/server/routes/api.ts` y `src/shared/api.ts` (y `devvit.json` si Redis pide permiso).

**Produce:**
- `src/shared/api.ts`: `BestResponse = { type: 'best'; best: number }` y `BestRequest = { score: number }`;
- servidor:
  - `nextBest(current: number, score: unknown): number | null`: devuelve `null` si `score` no es un entero finito ≥ 0, y si no, `Math.max(current, score)`;
  - `GET /api/best` y `POST /api/best` con la clave de Redis `best:<username>`;
  - un usuario anónimo recibe `best: 0` y no se guarda;
  - un `POST` inválido responde 400;
- cliente:
  - `loadBest({ fetchFn, storage }): Promise<number>` y `saveBest(score, { fetchFn, storage }): Promise<void>`;
  - si la API falla, usa `storage` con la clave `"pindungeon.best"`;
  - si `storage` truena, devuelve 0 o no hace nada;
  - en el juego se llaman con `fetch` y `localStorage`.

- [ ] **Paso 1:** escribir `best.test.ts` del servidor:
  - `nextBest(50, 80) === 80`, `nextBest(80, 50) === 80`;
  - `nextBest(0, -1) === null`, `nextBest(0, 1.5) === null`, `nextBest(0, "9") === null`, `nextBest(0, Infinity) === null`.
- [ ] **Paso 2:** escribir `best.test.ts` del cliente:
  - `fetchFn` que responde `{ best: 120 }` da 120;
  - `fetchFn` que lanza y `storage` con `"pindungeon.best" = "90"` da 90;
  - `fetchFn` que lanza y `storage` cuyo `getItem` lanza da 0;
  - `saveBest` con `fetchFn` que lanza escribe en `storage`.
- [ ] **Paso 3:** correr `npm run test:unit`. Esperado: FAIL.
- [ ] **Paso 4:** implementar.
  - Antes de tocar `devvit.json`, consultar en context7 (`/reddit/devvit`) cómo se usa `redis` de `@devvit/web/server` y si hace falta declarar un permiso.
  - Correr `npm run test:unit`, `npm run test:types` y `npm run lint`. Esperado: todo PASS.
- [ ] **Paso 5:** commit con el mensaje "Record personal por jugador en Redis con respaldo en localStorage".

### Task 8: Visor 3D de Rubi

**Archivos:** crear `src/client/pinball/rubi.js` y modificar `src/client/game.html` (agregar `<canvas id="rubi"></canvas>` después de `#dmd`) y `src/client/game.css` (`#rubi` con `position: absolute`, `image-rendering: pixelated` y `pointer-events: none`).

**Consume:** `rubiLogic.js` (tarea 6), `assets/personajes/rubi.glb` y `assets/personajes/rubi_caras_atlas.png`.

**Produce:** `class Rubi` con:
- `constructor(canvas: HTMLCanvasElement)`;
- `load(glbUrl: string, atlasUrl: string): Promise<boolean>`: devuelve `false` sin lanzar error si algo falla, y desde ahí los demás métodos no hacen nada;
- `layout(mode: "bust" | "full", box: { left, top, width, height }, cssPerPixel: number)`;
- `react(clip: "risa" | "enojo")`;
- `update(dt: number)`.

- [ ] **Paso 1:** implementar `Rubi`:
  - **renderer:** su propio `WebGLRenderer({ canvas, alpha: true, antialias: false })`. El canvas mide `round(box / cssPerPixel)` pixeles y se estira con CSS al tamaño de `box`;
  - **cara:** el atlas va con `NearestFilter`, `generateMipmaps = false`, `flipY = false`, `SRGBColorSpace` y `repeat = (1/4, 1/2)`, y reemplaza el `map` de `M_Rubi_Face`. La celda se elige con `offset`;
  - **cámaras:** una en busto (cabeza y hombros, con la cabeza ocupando cerca de dos tercios del alto) y otra en cuerpo entero, las dos fijas y de frente;
  - **animación:** `reposo` en ciclo; `risa` y `enojo` con `LoopOnce` y `clampWhenFinished`, con un cruce de 0.15 s, y las transiciones según `nextClip`;
  - **cara durante la animación:** según `faceFor`, con parpadeo (`blinkDelay` y `BLINK`) en `neutral` y en `angry`.
- [ ] **Paso 2:** crear una página de prueba temporal `src/client/rubi_test.html` que solo monte `Rubi` y tenga botones de `risa` y `enojo`, y probarla con `npx vite build` y Edge sin ventana en los dos modos. No va en el commit.
  - Esperado: se ve Rubi, la cara cambia y parpadea, cada reacción vuelve a `reposo`, y con una URL mala `load` devuelve `false` sin errores en la consola.
- [ ] **Paso 3:** commit con el mensaje "Rubi: visor 3D con animaciones, cambio de cara y parpadeo".

### Task 9: Rubi en el juego y el tablero con acomodo A (revisión 4 de Aldo)

**Archivos:** modificar `src/client/pinball/juegoGemini.js` (`acomodar`, `efecto` y `loop`) y `src/client/pinball/tablero.js` (`medir` y `dibujar`).

**Consume:** `Rubi` (tarea 8), `chooseMode`, `reactionFor` y `shouldGetAngry` (tarea 6), y `loadBest` y `saveBest` (tarea 7).

**Produce:** `tablero.medir(H, { rubiBox: boolean })`. Con `rubiBox: true`, deja libre un cuadro de `H × H` a la izquierda y acomoda el título y DAILY en los `128 - H` pixeles de la derecha.

- [ ] **Paso 1:** antes de tocar nada, medir los cuadros por segundo: `window.__stats` después de 20 s de partida, a 375×667 y a 1280×800, con Edge sin ventana.
- [ ] **Paso 2:** cambiar `acomodar()`:
  - el modo sale de `chooseMode(innerWidth, w)`;
  - **en busto:** `tablero.medir(H, { rubiBox: true })` y `rubi.layout("bust", <el cuadro izquierdo del tablero en px reales>, w / 288)`;
  - **en cuerpo entero:** `tablero.medir(H, { rubiBox: false })` y `rubi.layout("full", { left: left - 8 - 0.6 * h, top: <bottom de la mesa> - h, width: 0.6 * h, height: h }, w / 288)`, con `h = 0.55 * hMesa`;
  - también se llama en cada `resize`.
- [ ] **Paso 3:** cambiar `tablero.js` para el acomodo A con `rubiBox`. El título y DAILY usan la letra de 5×7 a la escala que quepa. El acomodo sin `rubiBox` queda exactamente como hoy.
- [ ] **Paso 4:** conectar el juego:
  - en `efecto(ev)`, `reactionFor(ev.kind)` llama a `rubi.react(...)`;
  - en `loop`, `shouldGetAngry(table.score, best, angry)` llama a `rubi.react("enojo")` y marca `angry = true`;
  - `rubi.update(dt)` corre en cada cuadro;
  - `best = await loadBest(...)` al cargar;
  - al terminar la partida, `saveBest(table.score)` y se actualiza `best` si subió;
  - al empezar otra partida, `angry = false`.
- [ ] **Paso 5:** comprobar con `npx vite build`, `npm run test:unit`, `npm run test:types` y `npm run lint`. Después, capturas con Edge sin ventana:
  - a 375×560, 375×667 y 1280×800;
  - después de un `resize` de 1280×800 a 375×667;
  - después de `window.__efecto({ kind: "drain" })`;
  - con un récord falso (`best` = 1 y algunos puntos).

  Esperado: el busto no tapa ni el marcador ni la mesa, el cambio de modo no recarga, ríe y se enoja, y los cuadros por segundo quedan dentro de ±2 de lo medido en el paso 1.
- [ ] **Paso 6: revisión 4.** Mostrarle a Aldo las capturas grandes del celular (busto y tablero nuevo) y de la computadora (cuerpo entero), con los cuadros por segundo de antes y después.
- [ ] **Paso 7:** anotar la sesión en `Mascota/BITACORA.md` y en `BITACORA.md`, y hacer commit con el mensaje "Rubi en el juego: busto en el tablero del celular, cuerpo entero en la computadora, risa y enojo".
