# Menú v2 de PinDungeon Daily: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** que el menú use la fuente arcade de PinDungeon, tenga RANDOM y un flujo para publicar la mejor puntuación como comentario del jugador, y que las bolas animadas, con brillo y con líquido se vean igual en el menú y en la mesa 3D.

**Architecture:** la física del líquido se traduce de `liquid.lua` a un módulo TS puro que comparten el menú (sombreado 2D por software) y el juego (esfera interior de three.js recortada por un plano). La fuente arcade se corta de las tiras PNG de PinDungeon con un módulo puro y se dibuja en canvas. Publicar pasa por un endpoint Hono que responde al comentario fijado del post con `runAs: 'USER'`.

**Tech Stack:** Devvit Web 0.15.4 (Hono, `@devvit/web/server` con `reddit` y `redis`), three 0.187, canvas 2D, `node --test` con strip-types, Python + Pillow para el convertidor.

**Spec:** `D:\Codigo Abierto\PinReddit\MenuInicio\DISENO_MENU_V2.md` (y `DISENO_MENU.md`, el menú v1).

Todas las rutas son relativas a `D:\Codigo Abierto\PinReddit\pindungeon-daily\` salvo que se diga otra cosa.

## Global Constraints

- Código en inglés, comentarios `//` breves. Sin casts de tipos (`as X`), alias `type` y exportaciones con nombre (AGENTS.md). Para leer propiedades de `window` usar `Reflect.get`, como ya hace `gameShell.ts`.
- Los módulos puros que importan las pruebas no tienen imports relativos. Las pruebas importan con extensión `.ts` y van como `void test(...)`. Cada módulo puro nuevo se agrega al `include` de `tools/tsconfig.test.json`.
- Comprobaciones: `npm run test:unit`, `npm run test:types`, `npm run lint` y `npm run build`, todas limpias al cerrar cada tarea.
- **Sin commits.** Aldo aprueba los commits al final; nunca se agrega Co-Authored-By ni firma de IA. Otro agente puede compartir el índice de git: no se hace `git add` en este plan.
- Paleta Endesga 32 (las constantes `C` de `menu/draw.ts`).
- Textos visibles en inglés. Comentario fijado: `Share your best PinDungeon Daily score here: open RECORD in the game and tap SHARE MY BEST.` Comentario del jugador: `I scored ${score.toLocaleString('en-US')} points in PinDungeon Daily!`
- Claves: `pdd_shared` (navegador, mejor puntuación ya publicada); `sticky:<postId>` y `shared:<postId>:<username>` (Redis).
- Fuente de PinDungeon: `D:\Codigo Abierto\PinDungeon\juego\assets\ui\` (`fuente_arcade.png`, `fuente_titulo.png`, `fuente_glifos.txt`). La tira mide 964×15, la columna separadora es magenta `(255,0,255)` en el renglón 0, hay 102 glifos y el espaciado es −2.
- Bolas de PinDungeon: `D:\Codigo Abierto\PinDungeon\PixelArtClaude\bolas\motor\`. No correr `export_all.py`.

## Review Focus

1. **Doble toque en POST AS ME** (o red lenta): debe salir un solo comentario. El cliente bloquea el botón mientras envía y el servidor rechaza una puntuación ≤ la ya publicada → prueba `shouldShare` en la Tarea 6.
2. **Post viejo sin comentario fijado:** el primer SHARE lo crea y luego responde → `ensureSticky` en la Tarea 6, revisado en el playtest de la Tarea 9.
3. **Espectador sin sesión** (sin `context.username`): el botón SHARE no aparece y el servidor responde 401 → caso `anonymous` en la prueba de `shareMessage` (Tarea 7).
4. **Pestaña oculta y vuelta** (dt de varios segundos): el líquido no explota → prueba "a huge dt stays stable" en la Tarea 2.
5. **La fuente o `bolas.json` no cargan o vienen viejos** (sin `liquido`): el menú dibuja con la letra 5×7 y la bola sin líquido → prueba `buildGlyphs` con conteo distinto en la Tarea 4, y `liquido` opcional en el tipo (Tarea 3).

---

### Task 1: Convertidor con datos del líquido y vidrio translúcido

**Files:**
- Modify: `herramientas/convertir_bolas.py`
- Regenera: `public/assets/bolas/*.png`, `public/assets/bolas/bolas.json`

**Interfaces:**
- Produces: en `bolas.json`, cada bola con líquido tiene `"liquido": {"fill": number, "ramp": [4 hex sin #], "floaters": [{"shape": str, "cols": [2 hex], "off": number, "pos": number}]}`. En `<id>.png` de esas 6 bolas, el vidrio es RGBA con alfa 96; las demás texturas siguen RGB.

- [ ] **Step 1:** En `leer_lua`, leer la línea `liquid = { fill = ..., ramp = {...}, floaters = { ... } }` (formato de `PinDungeon/juego/assets/bolas/gelatina.lua`, línea 8) y regresarla como el dict de arriba, o `None`. Marcar en `materiales` cuál es el vidrio (`"vidrio": True`).
- [ ] **Step 2:** Si la bola tiene líquido, guardar `<id>.png` en RGBA con alfa 96 en los píxeles de vidrio y 255 en el resto. Agregar `liquido` a la entrada de `bolas.json` solo cuando exista. Actualizar el comentario de cabecera (quitar "el líquido animado es para después").
- [ ] **Step 3:** Correr `python herramientas/convertir_bolas.py "D:/Codigo Abierto/PinDungeon/PixelArtClaude/bolas/motor" public/assets/bolas`.
  Expected: `BOLAS: 50 -> public/assets/bolas`.
- [ ] **Step 4:** Comprobar con un script de Python en el scratchpad que `bolas.json` tiene exactamente 6 entradas con `liquido` (fantasma, gelatina, limo, nigromante, pocion, santuario), que gelatina tiene `fill == 0.75` y 2 floaters, que `pocion.png` es RGBA con algún alfa 96, y que `acero.png` sigue igual píxel a píxel a la versión de git (`git show HEAD:pindungeon-daily/public/assets/bolas/acero.png`).
  Expected: todo verdadero.

### Task 2: Física del líquido (`liquid.ts`)

**Files:**
- Create: `src/client/menu/liquid.ts`, `src/client/menu/liquid.test.ts`
- Modify: `tools/tsconfig.test.json` (include)

**Interfaces:**
- Produces:
  - `type Bubble = { x: number; y: number; v: number }`
  - `type Floater = { shape: string; cols: [string, string]; off: number; pos: number }`
  - `type LiquidSpec = { fill: number; ramp: [string, string, string, string]; floaters: Floater[] }`
  - `type Liquid = { spec: LiquidSpec; theta: number; omega: number; amp: number; phase: number; d0: number; seed: number; bubbles: Bubble[]; fl: number }`
  - `level(fill: number): number`, `createLiquid(spec: LiquidSpec, seed?: number): Liquid`
  - `stepLiquid(l: Liquid, ax: number, ay: number, dt: number, g: number, kick?: number): void` (muta `l`)
  - `dirs(l: Liquid): [gx: number, gy: number, px: number, py: number]`
  - `look(l: Liquid, qx: number, qy: number): { kind: 'body' | 'top'; depth: number } | null`
  - `floaterPos(l: Liquid, f: Floater): [x: number, y: number]` (en unidades de la bola)
  - `SHAPES: Record<string, readonly string[]>` (las 6 de `ballrender.lua`: skull, dagger, coin, pearl, wisp, soul)
  - `liquidDots(l: Liquid): { x: number; y: number; color: string }[]`: burbujas (`ramp[0]`) y píxeles de las cosas que flotan (`#` es el color 1, `o` el color 2), en unidades de la bola. Un píxel de forma mide 1/16 del radio, como en la bola de 32 px de PinDungeon.
  - `surfaceNormal(l: Liquid): [x: number, y: number, z: number]` (ejes del mundo de three: X = x de la mesa, Y = arriba, Z = y de la mesa)
  - `capRadius(d: number): number`

Traducción directa de `D:\Codigo Abierto\PinDungeon\juego\src\liquid.lua`, con sus constantes (`K = 70`, `C = 5.5`, `WAVE_DECAY = 2.6`, `WAVE_K = 4.5`, `WAVE_W = 11`, `TILT_Z = 0.55`, `ACC_SHARE = 0.6`, amplitud máxima 0.22, xorshift para el azar). Cambios: `stepLiquid` limita `dt` a 0.05, y la posición de los floaters (que en Lua está dentro de `overlay_liquid`) pasa a `floaterPos`.

- [ ] **Step 1: Escribir las pruebas que fallan** en `liquid.test.ts`:
  - `level(0.5)` ≈ 0 (±1e-6); `level(0.75) < level(0.42)`.
  - En reposo (`ax = ay = 0`, `g = 720`, 120 pasos de 1/60) con `theta` inicial 0.8, `|theta| < 0.02`.
  - Una aceleración lateral positiva sostenida (`ax = 2000`) deja `theta < 0`; con `ax = -2000`, `theta > 0`.
  - `amp <= 0.22` tras 200 pasos con `kick = 0.12` en cada uno.
  - "a huge dt stays stable": un paso con `dt = 5` deja `theta` finito y `|theta| < Math.PI`.
  - Burbujas: tras 300 pasos, todas cumplen `x² + y² < 0.9`.
  - `look`: con `fill 0.5` en reposo, `look(l, 0, 0.6)?.kind === 'body'`, `look(l, 0, -0.6) === null` y `look(l, 2, 0) === null`.
  - `surfaceNormal` en reposo con `amp = 0` ≈ `[0, -0.55, 0.835]` (±1e-3); `capRadius(0) === 1`, `capRadius(1) === 0`, `capRadius(1.2) === 0`.
  - `liquidDots` de gelatina (2 floaters: dagger y coin) sin burbujas tiene tantos puntos como `#` + `o` en las dos formas, todos con `x² + y² < 1`.
- [ ] **Step 2:** `npm run test:unit`. Expected: FAIL (no existe `liquid.ts`).
- [ ] **Step 3:** Implementar `liquid.ts`. `surfaceNormal` = normalizar `(gx·k, −TILT_Z, gy·k)` con `k = √(1 − TILT_Z²)`, más `(px, 0, py)·amp·sin(phase)·0.5`.
- [ ] **Step 4:** `npm run test:unit` y `npm run test:types`. Expected: PASS.

### Task 3: Sombreado del menú con cuadros, brillo y líquido

**Files:**
- Modify: `src/client/menu/ballShade.ts`, `src/client/menu/ballShade.test.ts`, `src/client/menu/draw.ts` (`drawBall`, `loadBallTexture`)

**Interfaces:**
- Consumes: nada de la Tarea 2 directamente. `ballShade.ts` sigue sin imports relativos, porque el proyecto del cliente no acepta imports con extensión `.ts` y las pruebas sí la necesitan. Quien llama (`draw.ts`) arma el líquido con `look` y `liquidDots` de la Tarea 2.
- Produces:
  - `type BallInfo = { id: string; nombre: string; frames: number; frameMs: number; luz: boolean; liquido?: { fill: number; ramp: string[]; floaters: unknown[] } }` en `draw.ts`; `splash.ts` deja de definir el suyo. `splash.ts` convierte `liquido` en `LiquidSpec` al crear el `Liquid`.
  - `type LiquidView = { look: (qx: number, qy: number) => { kind: 'body' | 'top'; depth: number } | null; ramp: readonly string[]; dots: { x: number; y: number; color: string }[] }`
  - `type ShadeOpts = { frame?: number; glow?: BallTexture | null; liquid?: LiquidView | null }`
  - `shadeBall(tex, r, spin, opts?: ShadeOpts)`
  - `drawBall(g, tex, cx, cy, r, spin, sx?, sy?, opts?: ShadeOpts)`
  - `liquidView(l: Liquid): LiquidView` en `draw.ts` (usa `look` y `liquidDots`)
  - `loadBallTextures(info: BallInfo): Promise<{ tex: BallTexture; glow: BallTexture | null }>` reemplaza a `loadBallTexture` (carga `<id>_luz.png` si `info.luz`).

Reglas, copiadas de `ballrender.lua`:
- `frame` muestrea en `frame · frameW`.
- Un píxel con brillo (`glow` no negro en ese punto) usa el color del brillo sin bandas de luz.
- Un píxel de vidrio es uno con alfa < 255 en `tex`. Con `liquid`, usa `liquid.look(nx, ny)`:
  - `top`: `ramp[0]` si `depth < 0.5`, si no `ramp[1]`;
  - `body`: `ramp[1]` si `depth < 0.3`, si no `ramp[2]`; un tono más oscuro (máximo `ramp[3]`) donde la luz es < 0.05.
  - Sin `liquid` o con `look` nulo, el color de la textura con las bandas.
- Encima van los `dots` (burbujas y cosas que flotan): cada uno es un cuadro de `max(1, round(r / 16))` px y solo se pinta sobre vidrio con líquido.

- [ ] **Step 1: Pruebas que fallan** en `ballShade.test.ts`, con texturas sintéticas de 8×4:
  - `frame: 1` sobre una tira de 2 cuadros (cuadro 0 rojo, cuadro 1 azul): el centro sale azul.
  - Con `glow` blanco en todo, el centro sale `255,255,255` aunque la banda de luz lo oscurezca.
  - Textura toda de vidrio (alfa 96) y un `LiquidView` falso cuyo `look` devuelve `body` con `depth 0.1` cuando `qy > 0` y `null` si no, con `ramp` de 4 colores distintos: el píxel de abajo sale de `ramp[1]` y el de arriba no.
  - Un `dot` en `(0, 0)` pinta el centro con su color.
  - Sin `opts`, el resultado es idéntico al de antes (la prueba vieja sigue pasando).
- [ ] **Step 2:** `npm run test:unit`. Expected: FAIL.
- [ ] **Step 3:** Implementar en `ballShade.ts` y adaptar `drawBall` y `loadBallTextures` en `draw.ts`.
- [ ] **Step 4:** Las cuatro comprobaciones. Expected: limpias.

### Task 4: Fuente arcade

**Files:**
- Create: `public/assets/fuente/fuente_arcade.png`, `public/assets/fuente/fuente_titulo.png`, `public/assets/fuente/fuente_glifos.txt` (copias de PinDungeon), `src/client/menu/font.ts`, `src/client/menu/font.test.ts`
- Modify: `src/client/menu/draw.ts`, `src/client/splash.ts`, `src/client/gameShell.ts`, `tools/tsconfig.test.json`

**Interfaces:**
- Produces (en `font.ts`, puro):
  - `type GlyphBox = { x: number; w: number }`
  - `GLYPH_H = 15`, `SPACING = -2`
  - `sliceStrip(width: number, isSep: (x: number) => boolean): GlyphBox[]`: tramos de columnas que no son separador.
  - `buildGlyphs(chars: string, boxes: GlyphBox[]): Map<string, GlyphBox> | null`: `null` si los conteos no coinciden.
  - `layoutText(s: string, glyphs: Map<string, GlyphBox>): { box: GlyphBox; x: number }[]`: un carácter que falta se dibuja como `?`.
  - `textWidth(s: string, glyphs: Map<string, GlyphBox>): number`
- Produces (en `draw.ts`):
  - `type FontStyle = 'arcade' | 'titulo'`
  - `loadArcadeFont(): Promise<void>`
  - `atext(g, s, x, y, k, style?: FontStyle, tint?: string): void`
  - `awidth(s, k): number`
  - `acentered(g, s, cx, y, k, style?, tint?): void`
  - Mientras la fuente no carga, o si falla, `atext` usa `shadowText` con `2·k`. `button` y `glyph` pasan a usar la fuente arcade.
  - El tinte para `arcade` es una copia de la tira por color: `multiply` con el color y después `destination-in` con la tira original, guardada en caché.

- [ ] **Step 1: Pruebas que fallan** en `font.test.ts`:
  - `sliceStrip(10, x => x === 0 || x === 4 || x === 9)` → `[{x:1,w:3},{x:5,w:4}]`.
  - `buildGlyphs('AB', dos cajas)` da un mapa de 2 entradas; `buildGlyphs('ABC', dos cajas) === null`.
  - `textWidth('AB', glyphs)` = `wA + wB + SPACING`; `textWidth('', glyphs) === 0`.
  - `layoutText('A€', glyphs)` con `?` en el mapa: el segundo elemento usa la caja de `?`.
  - `fuente_glifos.txt` leído con `node:fs` tiene 102 caracteres (`[...texto].length`).
- [ ] **Step 2:** `npm run test:unit`. Expected: FAIL.
- [ ] **Step 3:** Copiar los tres archivos de la fuente e implementar `font.ts` y la parte de `draw.ts`. Al terminar `loadArcadeFont`, comprobar que haya 102 cajas; si no, `console.warn` y quedarse con la letra 5×7.
- [ ] **Step 4:** Cambiar los textos:
  - **Logo:** PINDUNGEON con `titulo` a `k = 3`. La "O" es la bola, con `r = round(4.5·k)` centrada en la caja de la `O`; se conservan la ola de las letras y el polvo del impacto.
  - **Títulos de pantalla:** `titulo` a `k = 2`.
  - **El resto:** `arcade` a `k = 1`, teñido como antes.
  - **Botones:** PLAY a `k = 2`; los demás a `k = 1`.
  - **Intro (`gameShell.ts`):** LOADING a `k = 1`. El botón MENU pasa a 44×24 dibujado y 88×48 en CSS (actualizar `game.css`).
  - Ajustar las alturas de las pantallas donde se encimen: los glifos miden 15 px, no 7.
- [ ] **Step 5:** Comprobaciones y capturas con Playwright a 400×320 y 390×700 (`?at=3`, `?screen=balls`, `?screen=record`). Expected: ningún texto se sale ni se encima; sin errores en consola.

### Task 5: Bolas vivas en el menú y la intro, y RANDOM

**Files:**
- Modify: `src/client/splash.ts`, `src/client/gameShell.ts`

**Interfaces:**
- Consumes: `BallInfo`, `loadBallTextures`, `drawBall(..., opts)`, `liquidView` (Tarea 3); `createLiquid`, `stepLiquid` (Tarea 2); `pickBall` (`motion.ts`).

- [ ] **Step 1:** El caché de texturas guarda `{ tex, glow }` por bola. Cada bola en pantalla (logo, carrusel, intro) usa:
  - `frame = floor(now·1000 / frameMs) % frames`;
  - su propio `Liquid` si `liquido` existe, creado de nuevo cuando cambia la bola.
- [ ] **Step 2:** Cada cuadro, avanzar el líquido con `stepLiquid(l, 0, ay, dt, 720, kick)`:
  - `ay` es la segunda diferencia de `pose.y` entre cuadros;
  - `kick = 0.12` en el primer cuadro con `pose.impact`, y 0 en los demás.
- [ ] **Step 3:** RANDOM en BALLS: tres botones abajo de 96 px de ancho en `x = W/2 − 154`, `W/2 − 48` y `W/2 + 58` (BACK pizarra, RANDOM azul, SELECT verde). RANDOM hace `pickBall(ids, Math.random, chosen)`: mueve `idx`, reinicia `carouselStart` y guarda con `saveChosenBall`. La tecla `R` hace lo mismo.
- [ ] **Step 4:** Comprobaciones y capturas con Playwright:
  - `?screen=balls&ball=gelatina`: el carrusel muestra el líquido;
  - un clic en RANDOM cambia la bola y `pdd_bola`;
  - logo con `?ball=craneo` (animada) en dos tiempos distintos: los cuadros cambian;
  - `game.html` con `pdd_bola = pocion`: la intro muestra el líquido.

  Expected: lo descrito, sin errores en consola.

### Task 6: Servidor para publicar la puntuación

**Files:**
- Create: `src/server/core/share.ts` (puro), `src/server/core/share.test.ts`, `src/server/core/sticky.ts`
- Modify: `src/server/routes/api.ts`, `src/server/core/post.ts`, `src/shared/api.ts`, `devvit.json`, `tools/tsconfig.server.json` (excluir `../src/server/**/*.test.ts`), `tools/tsconfig.test.json` (incluir `share.ts`), `eslint.config.js` (el bloque del servidor ignora `src/**/*.test.ts`)

**Interfaces:**
- Produces:
  - `share.ts`:
    - `MAX_SCORE = 999_999_999`
    - `validScore(n: unknown): number | null` (entero, de 1 a `MAX_SCORE`)
    - `shouldShare(prev: number, score: number): boolean`
    - `scoreComment(score: number): string`
    - `STICKY_TEXT: string`
    - los textos son los de Global Constraints.
  - `sticky.ts`: `ensureSticky(postId: string): Promise<string>` lee `sticky:<postId>`. Si no existe, publica `STICKY_TEXT` como la app, llama a `distinguish(true)` y guarda el id.
  - `api.ts` (shared):
    - `type ShareScoreRequest = { score: number }`
    - `type ShareScoreResponse = { type: 'share'; ok: true } | { type: 'share'; ok: false; reason: 'invalid' | 'already' | 'anonymous' | 'error' }`
  - Ruta `POST /api/share-score`:
    - puntuación inválida o sin `context.postId` → 400 `invalid`;
    - sin usuario (`reddit.getCurrentUsername()`) → 401 `anonymous`;
    - `!shouldShare(prev, score)` → 409 `already`;
    - si no, `ensureSticky`, luego `reddit.submitComment({ id: stickyId, text: scoreComment(score), runAs: 'USER' })`, luego guarda `shared:<postId>:<username>` y responde 200 `ok`;
    - una excepción → 500 `error`, con `console.error`.
  - `createPost` llama a `ensureSticky(post.id)` después de crear el post. Si falla, solo registra el error y el post queda igual.
  - `devvit.json`: `"permissions": { "redis": true, "reddit": { "asUser": ["SUBMIT_COMMENT"] } }`. Comprobar las claves exactas contra el `$schema` del archivo antes de dejarlas.

- [ ] **Step 1: Pruebas que fallan** en `share.test.ts`:
  - `validScore(48250) === 48250`;
  - `validScore` regresa `null` con `0`, `-5`, `1.5`, `'100'`, `NaN` y `MAX_SCORE + 1`;
  - `shouldShare(0, 10) === true`, `shouldShare(10, 10) === false`, `shouldShare(10, 9) === false`;
  - `scoreComment(48250) === 'I scored 48,250 points in PinDungeon Daily!'`.
- [ ] **Step 2:** `npm run test:unit`. Expected: FAIL.
- [ ] **Step 3:** Implementar `share.ts`, `sticky.ts`, la ruta, `createPost`, los tipos y la configuración.
- [ ] **Step 4:** Las cuatro comprobaciones. Expected: limpias.

### Task 7: Pantalla para publicar en el menú

**Files:**
- Create: `src/client/menu/share.ts` (puro), `src/client/menu/share.test.ts`
- Modify: `src/client/menu/nav.ts` (`Screen` suma `'share'`), `src/client/menu/nav.test.ts`, `src/client/menu/records.ts`, `src/client/menu/records.test.ts`, `src/client/splash.ts`, `tools/tsconfig.test.json`

**Interfaces:**
- Consumes: `ShareScoreRequest`, `ShareScoreResponse` (Tarea 6). Se importan como `type` desde `../../shared/api`. Si el proyecto del cliente no alcanza `shared`, se declara un tipo igual en `menu/share.ts` y se anota la decisión.
- Produces:
  - `records.ts`: `readShared(store: KeyStore): number` y `saveShared(store: KeyStore, score: number): void`, con la clave `pdd_shared` y los mismos try/catch que el resto.
  - `menu/share.ts`:
    - `type ShareState = 'confirm' | 'sending' | 'done' | 'already' | 'anonymous' | 'error'`
    - `shareMessage(s: ShareState): string`, con los mensajes `''`, `POSTING...`, `POSTED!`, `ALREADY SHARED`, `LOG IN TO SHARE` y `COULD NOT POST`;
    - `stateFrom(res: ShareScoreResponse | null): ShareState` (`null` = falló la red → `error`);
    - `canShare(best: number, shared: number, user: string | null, postId: string | null): boolean`.

Pantallas:
- **RECORD:** BACK y SHARE MY BEST, que solo aparece si `canShare(...)`. Si `best <= shared`, el botón dice SHARED y no hace nada.
- **SHARE:**
  - título SHARE YOUR BEST;
  - `u/<username> WILL REPLY:`;
  - un recuadro con `scoreComment(best)`, con el mismo texto que el servidor (copiar la función o compartirla; si se copia, una prueba compara los dos textos);
  - `UNDER THE PINNED COMMENT OF THIS POST.` y `EVERYONE WILL SEE YOUR USERNAME.`;
  - botones CANCEL y POST AS ME.

Comportamiento:
- POST AS ME pasa a `sending` y se bloquea hasta la respuesta.
- `done`:
  - guarda `saveShared(best)`;
  - muestra POSTED!;
  - después de 1.2 s vuelve a RECORD con la transición.
- Cualquier otro estado muestra su mensaje y deja solo BACK.

- [ ] **Step 1: Pruebas que fallan:**
  - `stateFrom`: `ok` → `done`; las cuatro razones → su estado; `null` → `error`.
  - `shareMessage`: cada estado da su texto.
  - `canShare`:
    - `(100, 0, 'aldo', 't3_x')` → `true`;
    - con `user` nulo o `postId` nulo → `false`;
    - `(0, 0, …)` → `false`;
    - `(100, 100, …)` → `true`, porque se muestra como SHARED aunque no se pueda publicar.
  - `readShared`/`saveShared`: guardar y leer; un valor basura da 0.
  - `navigate(createNav('record'), 'share')` pasa a `closing`.
- [ ] **Step 2:** `npm run test:unit`. Expected: FAIL.
- [ ] **Step 3:** Implementar y conectar en `splash.ts`. El POST va a `fetch('/api/share-score', { method: 'POST', headers: {'Content-Type': 'application/json'}, body })`.
- [ ] **Step 4:** Comprobaciones y Playwright con el host falso (`window.devvit` con `username` y `postId`, como en `wipes.py`) y `page.route('**/api/share-score')`, que responde una vez `ok` y otra vez `already`. Expected:
  - con `ok`: confirmar, ver POSTED!, regresar a RECORD con SHARED;
  - con `already`: ver ALREADY SHARED;
  - un solo POST aunque se haga doble clic.

### Task 8: Líquido en la mesa 3D

**Files:**
- Modify: `src/client/pinball/juegoGemini.js`

**Interfaces:**
- Consumes: `createLiquid`, `stepLiquid`, `surfaceNormal`, `capRadius`, `dirs`, `floaterPos`, `SHAPES` (Tarea 2), importados como `../menu/liquid.ts` (igual que `records.ts`).

- [ ] **Step 1:** `r.localClippingEnabled = true` (el renderizador de la línea 102).
- [ ] **Step 2:** Crear un `THREE.Group` hijo de la escena (no de `ball`, porque el líquido no rueda) que siga a `ball.position`. Lleva:
  - una esfera de radio `0.86·R_BOLA` con `toon({ color: ramp[1] })` y `clippingPlanes: [plane]`;
  - un disco (`CircleGeometry` de radio 1, escalado cada cuadro) con `ramp[0]`;
  - 6 bolitas de `0.07·R_BOLA` con `ramp[0]` para las burbujas;
  - un `THREE.Sprite` por cosa que flota, con un `CanvasTexture` dibujado de `SHAPES` (`NearestFilter`), de `0.35·R_BOLA` de alto.
- [ ] **Step 3:** En `ponerBola`:
  - con `info.liquido`: crear el `Liquid`, poner los colores, mostrar el grupo y dejar `ballMat.transparent = true`;
  - sin líquido: ocultar el grupo y dejar `ballMat.transparent = false`;
  - en los dos casos, `ballMat.needsUpdate = true`.
- [ ] **Step 4:** Cada cuadro, con el `dt` del ciclo:
  - Velocidad y aceleración de la bola en coordenadas de la mesa, a partir de `table.ballPos()`. `kick = min(0.12, dv/5000)` cuando `dv > 150` (como `ball.lua`).
  - `stepLiquid(l, ax, ay, dt, 720, kick)`.
  - `n = surfaceNormal(l)` y `plane.set(n, −n·centro − d0·rIn)`.
  - El disco va en `centro + n·d0·rIn·0.98`, mira hacia `−n` y su escala es `capRadius(d0)·rIn·0.98`.
  - Burbujas en `centro + rIn·(b.x, −0.35, b.y)`; se ocultan las que sobran.
  - Cosas que flotan en `centro + rIn·(fx, −0.2, fy)`, con `floaterPos`.
  - Saltarse todo si la bola no tiene líquido.
- [ ] **Step 5:** Comprobaciones y Playwright en `game.html`, con `pdd_bola` en `pocion` y en `gelatina`:
  - captura de la bola quieta en el lanzador;
  - captura justo después de un golpe (`__efecto` no mueve la bola: usar la tecla de lanzar y capturar a los 300 ms).

  Expected: el líquido se ve dentro del vidrio, inclinado hacia las paletas en reposo, se mueve tras el lanzamiento y no hay errores. Con `acero`, la bola se ve igual que antes (comparar con una captura previa).

### Task 9: Cierre

**Files:**
- Modify: `D:\Codigo Abierto\PinReddit\MenuInicio\DISENO_MENU.md` (sección v2), `D:\Codigo Abierto\PinReddit\MenuInicio\DISENO_MENU_V2.md` (estado)

- [ ] **Step 1:** Las cuatro comprobaciones completas.
  Expected: todas limpias. Anotar el número de pruebas.
- [ ] **Step 2:** Reconstruir `dist/client`, recorrer en Playwright el flujo completo (portada → BALLS → RANDOM → SELECT → RECORD → SHARE con la ruta falsa → PLAY) y abrir `splash.html` en Edge para Aldo.
- [ ] **Step 3:** Documentar lo hecho y lo que solo se puede probar en Reddit:
  - el comentario fijado real;
  - publicar con `runAs: 'USER'`;
  - el permiso `asUser` en el playtest.

  Pedir a Aldo que corra `npm run dev` y probarlo con él. Después, preguntar por el commit.
