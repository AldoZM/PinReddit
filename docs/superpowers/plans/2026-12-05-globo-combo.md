# Globo de combo con contorno-medidor y pop — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reemplazar la insignia de combo de `#fx` por un globo con forma de cómic cuyo contorno se vacía como medidor, que cambia de forma por nivel y revienta con un pop (imagen y sonido) al mostrar el total.

**Architecture:** La geometría y el estilo del globo viven en un módulo TypeScript puro nuevo (`globoCombo.ts`, probado con `node --test`): formas precalculadas por nivel y fase de giro (máscara de relleno + anillo de contorno ordenado en sentido del reloj desde las 12). `overlay2d.js` solo pinta esas formas cada cuadro con la fuente arcade (`atext` de `menu/draw.ts`). `efectos.ts` avisa el instante en que se cierra un combo de 3+ (`comboCerrado`) y `juegoGemini.js` toca `combo_pop`. El sonido se produce en un proyecto nuevo de FL, `interfaz.flp`, con el mismo flujo de `mecanica.flp`.

**Tech Stack:** Canvas 2D (`#fx` 288×512), TypeScript 6 (`node --experimental-strip-types --test`), Web Audio (`audio.ts` ya existente), Python 3 + pytest (`Audio/herramientas`), FL Studio 2025 + MCP `fl-studio`, Playwright (Python) para capturas.

**Spec:** `docs/superpowers/specs/2026-12-05-globo-combo-design.md`

## Global Constraints

- Rama `feat/pulido-efectos`; código del juego en `pindungeon-daily/`. Sin push hasta que Aldo lo pida.
- Capa `#fx` de `288×512`, pixeles enteros, sin suavizado (`imageSmoothingEnabled = false`).
- Solo la fuente arcade del juego (`fuente_arcade.png`, vía `atext`/`awidth` de `src/client/menu/draw.ts`) y colores Endesga 32.
- Colores: oro `#feae34`, naranja `#f77622`, rojo `#e43b44`, cian `#2ce8f5`, blanco `#ffffff`, tinta `#262b44`, apagado `#3a4466`, borde `#181425`.
- Textos visibles en inglés: `NICE`, `HOT!`, `FEVER!`, `HIT`, `N HIT`, `+PUNTOS` con comas (`conComas`).
- Globo en `fever` no más grande que ~120×60 px lógicos ni fuera del borde izquierdo (x ≥ 0) ni superior (y ≥ 0) de `#fx`.
- Contorno-medidor de 3 px, 1 px `#181425` por fuera, sombra de 2 px `#181425` abajo a la derecha.
- Nada de alocaciones por cuadro en `dibujar()` (ni arreglos, ni objetos, ni canvas nuevos).
- No cambia la lógica del combo (`COMBO_VENTANA = 2.4`, niveles de `nivelCombo`, `sling` solo refresca).
- Código en inglés con comentarios breves `//`; commits en español, sin `Co-Authored-By` ni firma de IA.

## Review Focus

1. Combo que llega directo de 2 a cerrarse (sin resumen): el globo debe desaparecer sin pop ni esquirlas. Prueba en Task 2.
2. Un golpe nuevo mientras el resumen o las esquirlas están en pantalla: el resumen se corta y vuelve el globo vivo (hoy `registrarEvento` pone `resumen = null`). Prueba en Task 2.
3. `comboTimer` exactamente en `COMBO_VENTANA` (recién rellenado) y en `0`: anillo 100 % encendido y 0 % encendido, sin índices fuera de rango. Prueba en Task 1.
4. Combos de 3 dígitos (`100 HIT`) en `fever`: el número no se sale del globo (baja de zoom). Prueba en Task 1 (`zoomNumero`).
5. Fuente arcade todavía sin cargar en el primer cuadro: `atext` cae a su letra de respaldo y no truena. Revisión visual en Task 3 (primer cuadro de la captura).

---

### Task 1: Geometría y estilo del globo (`globoCombo.ts`)

**Files:**
- Create: `pindungeon-daily/src/client/pinball/globoCombo.ts`
- Create: `pindungeon-daily/src/client/pinball/globoCombo.test.ts`
- Modify: `pindungeon-daily/tools/tsconfig.test.json` (agregar `"../src/client/pinball/globoCombo.ts"` a `files`)

**Interfaces:**
- Consumes: `NivelCombo` y `nivelCombo(hits)` de `efectos.ts` (`'none' | 'warm' | 'hot' | 'fever'`).
- Produces:
  - `export type FormaGlobo = { w: number; h: number; ox: number; oy: number; relleno: Uint8Array; anillo: Int16Array; n: number }` — caja `w×h` con esquina en `(ox, oy)` de `#fx`; `relleno[y*w+x]` = 1 dentro; `anillo` = pares `x,y` (relativos a la caja) del contorno de 3 px ordenado en sentido del reloj desde las 12; `n` = cantidad de pixeles del anillo.
  - `export const CENTRO_GLOBO = { x: 70, y: 40 }`, `export const RADIOS_GLOBO = { x: 52, y: 26 }`.
  - `export const FASES_GLOBO = 6` (cuadros de giro precalculados por nivel).
  - `export function crearFormasGlobo(): Record<NivelCombo, FormaGlobo[]>` — `FASES_GLOBO` formas por nivel; `'none'` es la redonda (combo de 2 y globo del resumen).
  - `export function encendidos(n: number, comboTimer: number): number` — pixeles del anillo encendidos: `round(n * clamp(comboTimer / COMBO_VENTANA, 0, 1))`.
  - `export type EstiloGlobo = { contorno: string; numero: string; etiqueta: string; temblor: number }`.
  - `export function estiloGlobo(combo: number, comboTimer: number, ahoraMs: number): EstiloGlobo`.
  - `export function zoomNumero(anchoNumeroZoom1: number, anchoHit: number, pulso: boolean): 2 | 3 | 4` — zoom del número: 4 durante el pulso, 3 normal, bajando un paso si `ancho·zoom + 3 + anchoHit > 2·RADIOS_GLOBO.x − 8`. El juego mide los anchos con `awidth`.

- [ ] **Step 1: Write the failing tests** en `globoCombo.test.ts`:

```ts
void test('every shape stays inside #fx and its filled area under 126x64', () => {
  const formas = crearFormasGlobo();
  for (const nivel of ['none', 'warm', 'hot', 'fever'] as const) {
    assert.equal(formas[nivel].length, FASES_GLOBO);
    for (const f of formas[nivel]) {
      assert.ok(f.ox >= 0 && f.oy >= 0, nivel);
      let x0 = f.w, x1 = -1, y0 = f.h, y1 = -1;
      for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) if (f.relleno[y * f.w + x]) {
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      }
      assert.ok(x1 - x0 + 1 <= 126 && y1 - y0 + 1 <= 64, `${nivel} ${x1 - x0 + 1}x${y1 - y0 + 1}`);
      assert.equal(f.anillo.length, f.n * 2);
    }
  }
});

void test('ring starts at 12 o clock and runs clockwise', () => {
  const f = crearFormasGlobo().warm[0];
  const ang = (i: number) => Math.atan2(f.anillo[i * 2] + f.ox - CENTRO_GLOBO.x, -(f.anillo[i * 2 + 1] + f.oy - CENTRO_GLOBO.y));
  const norm = (a: number) => (a / (2 * Math.PI) + 1) % 1;
  assert.ok(norm(ang(0)) < 0.02);                 // first pixel near the top
  assert.ok(norm(ang(Math.floor(f.n / 4))) > 0.15 && norm(ang(Math.floor(f.n / 4))) < 0.35); // a quarter in: right side
  for (let i = 1; i < f.n; i++) assert.ok(norm(ang(i)) >= norm(ang(i - 1)) - 1e-9);
});

void test('round shape has no spikes, fever has the most', () => {
  const f = crearFormasGlobo();
  const area = (s: FormaGlobo) => s.relleno.reduce((a, v) => a + v, 0);
  assert.ok(f.fever[0].n > f.hot[0].n && f.hot[0].n > f.none[0].n); // spikier = longer outline
  assert.ok(area(f.none[0]) > 0);
});

void test('lit pixels follow the timer, clamped', () => {
  assert.equal(encendidos(300, COMBO_VENTANA), 300);
  assert.equal(encendidos(300, COMBO_VENTANA + 1), 300);
  assert.equal(encendidos(300, COMBO_VENTANA / 2), 150);
  assert.equal(encendidos(300, 0), 0);
  assert.equal(encendidos(300, -1), 0);
});

void test('style per level and the red blink in the last quarter', () => {
  assert.deepEqual(estiloGlobo(2, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: '', temblor: 0 });
  assert.deepEqual(estiloGlobo(3, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: 'NICE', temblor: 0 });
  assert.deepEqual(estiloGlobo(6, 2.4, 0), { contorno: '#f77622', numero: '#e43b44', etiqueta: 'HOT!', temblor: 1 });
  assert.equal(estiloGlobo(10, 2.4, 0).etiqueta, 'FEVER!');
  assert.equal(estiloGlobo(10, 2.4, 0).temblor, 2);
  const fever = new Set([0, 36, 72, 108].map((t) => estiloGlobo(10, 2.4, t).contorno));
  assert.deepEqual(fever, new Set(['#2ce8f5', '#ffffff']));           // cyan blinking white
  const bajo = new Set([0, 50, 100, 150].map((t) => estiloGlobo(6, 0.5, t).contorno));
  assert.ok(bajo.has('#e43b44'));                                       // under 25 %: blinks red
});

void test('number zoom: 4 on the beat, 3 normally, smaller when it would not fit', () => {
  // widths at zoom 1; the box is 2*52 - 8 = 96 px
  assert.equal(zoomNumero(8, 22, true), 4);    // "8": 32 + 3 + 22 = 57
  assert.equal(zoomNumero(16, 22, false), 3);  // "11": 48 + 3 + 22 = 73
  assert.equal(zoomNumero(16, 22, true), 4);   // "11" on the beat: 64 + 25 = 89 <= 96
  assert.equal(zoomNumero(24, 22, true), 2);   // "100" on the beat: 96 + 25 and 72 + 25 do not fit
  assert.equal(zoomNumero(24, 22, false), 2);  // "100": 72 + 25 = 97 > 96
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd pindungeon-daily && node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/pinball/globoCombo.test.ts`
Expected: FAIL (no se encuentra `globoCombo.ts`).

- [ ] **Step 3: Implement `globoCombo.ts`**

Forma polar (la de la maqueta aprobada): para `i` en `0..159`, `θ = i/160·2π`, `r(θ) = 1 + amp·(tri(θ·picos/2π + fase·0.8/FASES_GLOBO) − 0.5)·2`, con `tri(u) = |frac(u) − 0.5|·2`; punto `(CENTRO.x + RADIOS.x·r·cosθ, CENTRO.y + RADIOS.y·r·sinθ)`. Valores por nivel: `none` 0 picos / amp 0, `warm` 9 / 0.05, `hot` 11 / 0.10, `fever` 14 / 0.20. Rellenar el polígono con la regla par-impar por fila (centro de pixel) en una caja con 3 px de margen; el anillo son los pixeles del relleno con algún vecino fuera a distancia Manhattan ≤ 3, ordenados por `ang = frac(atan2(x − cx, −(y − cy)) / 2π)`. Recortar la caja a `x ≥ 0`, `y ≥ 0`. `estiloGlobo`: el parpadeo de `fever` alterna cian/blanco cada 36 ms (`floor(ahora/36) % 2`), y con `comboTimer/COMBO_VENTANA < 0.25` el contorno alterna con rojo cada 50 ms. `zoomNumero`: empezar en 4 (pulso) o 3 y bajar mientras no quepa, mínimo 2.

- [ ] **Step 4: Run to verify they pass**

Run: el mismo comando del Step 2, luego `npm run test:types`.
Expected: PASS, y `tsc --build` sin errores.

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/globoCombo.ts pindungeon-daily/src/client/pinball/globoCombo.test.ts pindungeon-daily/tools/tsconfig.test.json
git commit -m "Combo: geometria y estilo del globo de comic (formas por nivel, anillo medidor) con pruebas"
```

---

### Task 2: Aviso de combo cerrado, resumen de 1.5 s y gancho del pop en el juego

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/efectos.ts` (`DUR_RESUMEN`, `cerrarCombo`, `avanzarEfectos`)
- Modify: `pindungeon-daily/src/client/pinball/efectos.test.ts:62-78`
- Modify: `pindungeon-daily/src/client/pinball/juegoGemini.js` (la línea de `avanzarEfectos(efectos, dt, table.score)`)

**Interfaces:**
- Produces: `avanzarEfectos(s, dt, score): { nuevoRecord: boolean; comboCerrado: boolean }` — `comboCerrado` es `true` solo en el paso en que un combo de 3+ expira y crea `resumen`. `DUR_RESUMEN = 1.5`.
- Consumes: `sfx.play(name, rate?, delay?)` de `audio.ts` (lo que no está en el manifiesto no suena).

- [ ] **Step 1: Write the failing tests** en `efectos.test.ts`: en la prueba existente de expiración cambiar `tick(s, 1.1, 400)` por `tick(s, 1.6, 400)` y agregar:

```ts
void test('comboCerrado fires once, only for 3+ combos', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 3; i++) registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let veces = 0;
  for (let t = 0; t < COMBO_VENTANA + 1; t += 0.05) if (avanzarEfectos(s, 0.05, 0).comboCerrado) veces++;
  assert.equal(veces, 1);
  assert.ok(s.resumen && s.resumen.dur === 1.5);

  const d = crearEfectos(0);
  for (let i = 0; i < 2; i++) registrarEvento(d, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let cerrado = false;
  for (let t = 0; t < COMBO_VENTANA + 1; t += 0.05) cerrado ||= avanzarEfectos(d, 0.05, 0).comboCerrado;
  assert.equal(cerrado, false);
  assert.equal(d.resumen, null);
});

void test('a new hit during the summary brings the live bubble back', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 3; i++) registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  tick(s, COMBO_VENTANA + 0.1, 0);
  assert.ok(s.resumen);
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  assert.equal(s.resumen, null);
  assert.equal(s.combo, 1);
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd pindungeon-daily && node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/pinball/efectos.test.ts`
Expected: FAIL en `comboCerrado` (no existe) y en `dur === 1.5`.

- [ ] **Step 3: Implement**

`cerrarCombo` regresa `boolean` (si creó resumen); `avanzarEfectos` lo propaga como `comboCerrado`. `DUR_RESUMEN = 1.5`. En `juegoGemini.js`: `const { nuevoRecord, comboCerrado } = avanzarEfectos(...)` y `if (comboCerrado) sfx.play("combo_pop");`.

- [ ] **Step 4: Run to verify they pass**

Run: `npm run test:unit && npm run test:types && npm run lint`
Expected: todo en verde.

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/efectos.ts pindungeon-daily/src/client/pinball/efectos.test.ts pindungeon-daily/src/client/pinball/juegoGemini.js
git commit -m "Combo: aviso comboCerrado, resumen de 1.5 s y combo_pop en el juego"
```

---

### Task 3: Dibujar el globo en `#fx` (vivo, resumen y esquirlas)

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/overlay2d.js` (encabezado, import y el bloque 4 completo, hoy `// 4) live combo badge ...` hasta el cierre de `estado.resumen`)
- Create: `pindungeon-daily/herramientas/captura_combo.py`

**Interfaces:**
- Consumes: todo lo de Task 1 (`crearFormasGlobo`, `encendidos`, `estiloGlobo`, `CENTRO_GLOBO`), `estado.combo`, `estado.comboTimer`, `estado.comboPulso` (0.16 s tras cada golpe), `estado.resumen` (`{ hits, puntos, t, dur }`) de `efectos.ts`; `atext(g, s, x, y, k, 'arcade', tint)` y `awidth(s, k)` de `../menu/draw.ts`.
- Produces: nada nuevo hacia afuera; `overlay.dibujar(estado, ahora, dt)` conserva su firma.

- [ ] **Step 1: Precalcular al crear el overlay**

En `crearOverlay2d`: llamar `crearFormasGlobo()` una vez y, por cada forma, crear un canvas de `w×h` con el cuerpo ya pintado (sombra 2 px `#181425`, borde exterior 1 px `#181425`, relleno blanco). Guardar también 12 esquirlas fijas (ángulos `k·30°`).

- [ ] **Step 2: Reemplazar el bloque 4 por el globo vivo** (`estado.combo >= 2`)

Nivel con `nivelCombo(combo)`; fase de giro `floor(ahora / 120) % FASES_GLOBO`; temblor de `estiloGlobo` con `round(sin(ahora·0.053)·temblor)`, `round(cos(ahora·0.041)·temblor)` y ±1 px extra en x mientras `comboPulso > 0`. Pintar el canvas del cuerpo; luego el anillo: los primeros `encendidos(n, comboTimer)` pixeles en `estilo.contorno` y el resto en `#3a4466`, con dos `fillStyle` por cuadro. Número centrado en el globo con `atext`, al zoom de `zoomNumero(awidth(String(combo), 1), awidth('HIT', 1), comboPulso > 0.1)`, subido 2 px durante el pulso; `HIT` a zoom 1 en `#262b44` a su derecha; `estilo.etiqueta` a zoom 1 debajo, en `estilo.numero`.

- [ ] **Step 3: Resumen con pop** (`estado.resumen`)

`r.t < 0.25`: las 12 esquirlas blancas de 3×3 salen del centro hasta `(0.6 + u)·RADIOS` con `u = r.t/0.25`, y el globo redondo (`none`, fase 0) crece de zoom 0.5 a 1 dibujado con `drawImage` al tamaño entero más cercano. Después, el globo redondo con `${hits} HIT` (zoom 2, `#feae34`) y `+${conComas(puntos)}` (zoom 1, `#262b44`); en los últimos 0.25 s parpadea y se va. Sin sonido aquí (el pop ya sonó en Task 2).

- [ ] **Step 4: Herramienta de captura** `herramientas/captura_combo.py <salida> <mesa> [movil|ancho]`

Sirve `dist/client` dentro del mismo proceso (puerto libre, sin servidor en segundo plano), abre `game.html?mesa=<mesa>`, espera `window.__ready`, dispara con `window.__efecto` 11 golpes de bumper (`kind: 'bumper', puntos: 100`, en las posiciones de `window.__mesa.bumpers`) cada 0.42 s, deja expirar el combo, graba video con Playwright y lo convierte con ffmpeg a GIF recortado a la esquina del globo, ampliado ×4 con `neighbor`. Imprime errores de página y `window.__stats.fps`.

- [ ] **Step 5: Verificar**

Run: `npm run build` y `python herramientas/captura_combo.py <scratchpad>/combo nocturna movil`
Expected: 0 errores de página; en el GIF se ven los 4 niveles, el contorno vaciándose en sentido del reloj desde las 12, el parpadeo rojo al final, las esquirlas y el resumen; el primer cuadro no truena aunque la fuente no haya cargado. Comparar contra la maqueta aprobada (`globo_v2.gif`).

- [ ] **Step 6: Commit**

```bash
git add pindungeon-daily/src/client/pinball/overlay2d.js pindungeon-daily/herramientas/captura_combo.py
git commit -m "Combo: globo de comic en #fx con contorno-medidor, resumen y esquirlas del pop"
```

---

### Task 4: Catálogo y `.mid` del sonido `combo_pop` (proyecto `interfaz`)

**Files:**
- Modify: `Audio/herramientas/sounds.py` (entrada nueva al final de `SOUNDS`)
- Modify: `Audio/herramientas/tests/test_sounds.py`
- Create: `Audio/midi/interfaz/*.mid` y `Audio/midi/interfaz/posiciones.txt` (salen de `gen_midi.py`)

**Interfaces:**
- Produces: `Sound("combo_pop", "interfaz", 1, 3, False, 3, 1, 0.08, (...))` con dos capas: `Layer("cuerpo", "Fruit Kick", (Note(C5 + 3, 0, 45, 1.0),), (0, 0, 0), (1.0, 0.9, 0.95))` y `Layer("clic", "3x Osc", (Note(C5, 0, 6, 0.7),), (0, 0, 0), (1.0, 0.85, 0.95))`.

- [ ] **Step 1: Write the failing test**

```python
def test_interfaz_has_only_combo_pop():
    from sounds import by_project
    ui = by_project("interfaz")
    assert [s.name for s in ui] == ["combo_pop"]
    pop = ui[0]
    assert (pop.variations, pop.level, pop.stereo, pop.loop) == (3, 3, False, False)
    assert [l.plugin for l in pop.layers] == ["Fruit Kick", "3x Osc"]
    assert pop.max_s <= 0.08
```

- [ ] **Step 2: Run to verify it fails**

Run: `cd Audio/herramientas && python -m pytest tests/test_sounds.py -q`
Expected: FAIL en `test_interfaz_has_only_combo_pop`; las demás siguen pasando.

- [ ] **Step 3: Agregar la entrada a `SOUNDS`** con el comentario `# UI: comic pop when the combo bubble bursts`.

- [ ] **Step 4: Run tests y generar los `.mid`**

Run: `python -m pytest tests/test_sounds.py -q && python gen_midi.py interfaz`
Expected: PASS y la lista de `.mid` en `Audio/midi/interfaz/` más `posiciones.txt`.

- [ ] **Step 5: Commit**

```bash
git add Audio/herramientas/sounds.py Audio/herramientas/tests/test_sounds.py Audio/midi/interfaz
git commit -m "Audio: catalogo y .mid de combo_pop (proyecto interfaz)"
```

---

### Task 5: Producir `combo_pop` en FL, procesarlo y que Aldo lo apruebe de oído

**Files:**
- Create: `Audio/fl/interfaz.flp`
- Create: `Audio/recetas/interfaz.md`
- Modify: `pindungeon-daily/public/assets/sfx/sfx_manifest.json` y `sfx_combo_pop_0{1,2,3}.m4a`, `Audio/masters_wav/sfx_combo_pop_0{1,2,3}.wav` (salen de `process_render.py`)

**Interfaces:**
- Consumes: los `.mid` y `posiciones.txt` de Task 4; el flujo de `Audio/recetas/mecanica.md` (secciones Proyecto y Exportar).
- Produces: `"combo_pop"` en el manifiesto con 3 archivos, lo que hace sonar el gancho de Task 2.

- [ ] **Step 1: Montar `interfaz.flp`** a 120 BPM igual que `mecanica.flp`: canales `combo_pop · cuerpo` (Fruit Kick) y `combo_pop · clic` (3x Osc, OSC 1 Noise), cada uno en su insert mandado al bus `sfx_combo_pop` → Master; patrón y pista `combo_pop`; importar los `.mid`. `fl_ping` primero; si no está `READY`, decirle a Aldo el paso que indica y esperar.

- [ ] **Step 2: Perillas de partida** (normalizadas, por MCP): Fruit Kick MAX ≈ 1,200 Hz y MIN ≈ 300 Hz (escala medida en `mecanica.md`: MAX 0 % ≈ 1,020 Hz con C5; la nota C5+3 sube 3 semitonos), caída de tono rápida (~40 ms); 3x Osc con envolvente de VOL DEC ≈ 0.05, SUS 0 (clic de ~6 ms, −10 dB respecto al cuerpo).

- [ ] **Step 3: Exportar y procesar**

Exportar como dice `mecanica.md` (Split mixer tracks ON, Full song, transporte en SONG) a `Audio/render/interfaz/`; luego `python Audio/herramientas/process_render.py interfaz`.
Expected: 3 archivos `sfx_combo_pop_0N.m4a` de ≤ 80 ms con pico entre −6 y −3 dBFS impresos por el script.

- [ ] **Step 4: Oído de Aldo**

Abrir el juego (`npm run build`, captura o Edge) y dejarle oír el pop al cerrar un combo, comparado con el video de referencia. Ajustar perillas y repetir el Step 3 hasta que lo apruebe. Anotar los valores finales medidos en `Audio/recetas/interfaz.md` con el formato de `mecanica.md`.

- [ ] **Step 5: Commit**

```bash
git add Audio/fl/interfaz.flp Audio/recetas/interfaz.md Audio/masters_wav/sfx_combo_pop_0*.wav pindungeon-daily/public/assets/sfx/sfx_combo_pop_0*.m4a pindungeon-daily/public/assets/sfx/sfx_manifest.json
git commit -m "Audio: combo_pop producido en FL (interfaz.flp) y aprobado de oido"
```

---

### Task 6: Verificación en las 6 mesas, cuadros por segundo y bitácora

**Files:**
- Modify: `BITACORA.md` (sección nueva "Sesión del 5 de diciembre: globo de combo")

- [ ] **Step 1: Pruebas completas**

Run: `cd pindungeon-daily && npm run test:unit && npm run test:types && npm run lint && npm run test:fisica && npm run build`
Expected: todo en verde.

- [ ] **Step 2: Capturas en las 6 mesas**

Run: `python herramientas/captura_combo.py <scratchpad>/combo <mesa> movil` para `nocturna gemini ciberciudad espacio templo piano`, y `ancho` en `nocturna`.
Expected: 0 errores de página, el globo dentro de `#fx` en todas, alineado igual en pantalla ancha; fps de cada una no más de 5 por debajo de los anotados en la bitácora del 4-dic (nocturna 82, gemini 76, ciberciudad 85, espacio 86, templo 87).

- [ ] **Step 3: Enseñarle a Aldo el resultado final** (GIF grande en Edge) y anotar en `BITACORA.md` lo hecho, las mediciones y lo pendiente (pulidos de la lista de "Siguiente" del spec).

- [ ] **Step 4: Commit**

```bash
git add BITACORA.md
git commit -m "Bitacora: globo de combo con contorno-medidor y pop"
```

---

### Task 7: Rangos con palabras y frenesí en el globo (ampliación aprobada)

Spec: sección "Ampliación aprobada (2026-12-05)" del spec. Maqueta: `.superpowers/sdd/2026-12-05-globo-combo/maqueta_globo6.py` y `globo_v6.gif`.

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/globoCombo.ts` (formas y estilo por rango en lugar de por `NivelCombo`)
- Modify: `pindungeon-daily/src/client/pinball/globoCombo.test.ts`
- Modify: `pindungeon-daily/src/client/pinball/overlay2d.js` (bloque del globo vivo: frenesí)

**Interfaces:**
- Produces (reemplaza a los de Task 1 que dependían de `NivelCombo`):
  - `export type RangoGlobo = { desde: number; palabra: string; familia: 'oro' | 'naranja' | 'cian' | 'magenta' | 'arcoiris'; picos: number; amp: number; temblor: number }`
  - `export const RANGOS_GLOBO: readonly RangoGlobo[]` — la tabla del spec, en orden.
  - `export function indiceRango(combo: number): number` — índice del último rango con `desde <= combo` (combo < 2 → 0).
  - `export function frenesi(combo: number): number` — `clamp((combo − 12) / 18, 0, 1)`.
  - `export function crearFormasGlobo(): FormaGlobo[][]` — `[indiceRango][fase]`; para rangos con frenesí posible (desde ≥ 13) también la versión "inflada" (+5 % de radios): `crearFormasGlobo()` regresa `{ normal: FormaGlobo[][]; inflada: FormaGlobo[][] }`.
  - `export function estiloGlobo(combo: number, comboTimer: number, ahoraMs: number): EstiloGlobo` — mismo tipo, con `etiqueta` = palabra del rango y colores por familia del spec.
  - `zoomNumero`, `encendidos`, `CENTRO_GLOBO`, `RADIOS_GLOBO`, `FASES_GLOBO` sin cambio.
- Consumes: `COMBO_VENTANA` de `efectos.ts`. `nivelCombo` ya no se usa en `globoCombo.ts` (los demás módulos lo siguen usando).

- [ ] **Step 1: Actualizar las pruebas** (`globoCombo.test.ts`): las de tamaño, orden del anillo y fases recorren todos los rangos y fases de `normal` e `inflada` (relleno ≤ 126×64 en `normal`, ≤ 132×68 en `inflada`, siempre `ox ≥ 0`, `oy ≥ 0`). Nuevas:

```ts
void test('ranks follow the approved table', () => {
  const p = (c: number) => RANGOS_GLOBO[indiceRango(c)]?.palabra;
  assert.equal(p(2), ''); assert.equal(p(3), 'meh...'); assert.equal(p(6), 'okay i guess');
  assert.equal(p(8), 'lucky shot?'); assert.equal(p(9), 'NOT BAD'); assert.equal(p(15), 'STYLISH!');
  assert.equal(p(29), 'MONSTROUS'); assert.equal(p(30), 'FREAK!!!'); assert.equal(p(99), 'FREAK!!!');
  for (const r of RANGOS_GLOBO) {
    if (r.desde < 9) assert.equal(r.palabra, r.palabra.toLowerCase());
    else assert.equal(r.palabra, r.palabra.toUpperCase());
  }
});

void test('frenzy starts after 12 and peaks at 30', () => {
  assert.equal(frenesi(12), 0); assert.ok(frenesi(13) > 0); assert.equal(frenesi(30), 1); assert.equal(frenesi(50), 1);
});

void test('colors per family', () => {
  assert.equal(estiloGlobo(5, 2.4, 0).numero, '#feae34');
  assert.deepEqual([estiloGlobo(9, 2.4, 0).contorno, estiloGlobo(9, 2.4, 0).numero], ['#f77622', '#e43b44']);
  assert.equal(estiloGlobo(13, 2.4, 0).numero, '#2ce8f5');
  assert.equal(estiloGlobo(18, 2.4, 0).numero, '#ff0044');
  const arco = new Set([0, 80, 160, 240, 320].map((t) => estiloGlobo(30, 2.4, t).numero));
  assert.ok(arco.size >= 4);                       // rainbow cycles
  assert.ok(new Set([0, 50, 100, 150].map((t) => estiloGlobo(30, 0.4, t).contorno)).has('#e43b44')); // red blink still wins
});
```

- [ ] **Step 2: Run to verify they fail** — `cd pindungeon-daily && node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/pinball/globoCombo.test.ts` → FAIL (no existen `RANGOS_GLOBO`, `indiceRango`, `frenesi`).

- [ ] **Step 3: Implementar en `globoCombo.ts`** con la tabla y colores del spec (arcoíris: cambia cada 70 ms; magenta alterna cada 80 ms; cian cada 36 ms). La forma polar es la de Task 1 con `picos`/`amp` del rango; `inflada` multiplica los radios por 1.05.

- [ ] **Step 4: Frenesí en `overlay2d.js`** (bloque del globo vivo), con `f = frenesi(combo)` y sin alocar canvases/arreglos por cuadro:
  - fase de giro: `floor(ahora · (1 + 4f) / 120) % FASES_GLOBO`;
  - respiración: con `f > 0`, usar la forma `inflada` cuando `sin(ahora · 0.038) · f > 0.5`;
  - franjas: entre los pixeles encendidos del anillo, los de `floor(i/2 − ahora · 0.006 · (1 + 3f)) % 3 === 0` van en blanco (o `#fee761` si el contorno es blanco);
  - chispas: `2 + round(6f)` pixeles blanco/`#fee761` alrededor del pixel del anillo en el índice `encendidos − 1`, con desplazamiento pseudoaleatorio determinista de `ahora` (±4 px en x, −6..+2 en y);
  - palabra: cada letra con `atext` por separado, desplazada `round(sin(ahora · 0.047 + i · 1.7) · 2f)` px en y;
  - el ±1 px del tirón por golpe se calcula con `floor(ahora / 33) % 2` (no por cuadro).
  La palabra debe caber dentro del globo: si `awidth(palabra, 1)` es mayor que `2·RADIOS_GLOBO.x − 12`, reportarlo (no recortar en silencio).

- [ ] **Step 5: Verificar** — `npm run test:unit && npm run test:types && npm run lint && npm run build`; `python herramientas/captura_combo.py <salida> nocturna movil` con **32 golpes** (agregar al script un argumento opcional de golpes, por defecto 11) y revisar cuadros de 5, 9, 13, 18, 24 y 31 golpes contra `globo_v6.gif`.

- [ ] **Step 6: Commit**

```bash
git add pindungeon-daily/src/client/pinball/globoCombo.ts pindungeon-daily/src/client/pinball/globoCombo.test.ts pindungeon-daily/src/client/pinball/overlay2d.js pindungeon-daily/herramientas/captura_combo.py
git commit -m "Combo: rangos con palabras (burla, cool, freak) y frenesí del globo"
```

---

### Task 8: Rango hasta 60 con 29 palabras y muchos colores (segunda ampliación aprobada)

Spec: sección "Segunda ampliación aprobada (2026-12-05)" del spec (tabla de 30 rangos, `PAL`, `nc`, reglas de color). Maqueta: `.superpowers/sdd/2026-12-05-globo-combo/maqueta_globo8.py` y `globo_v8.gif`.

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/globoCombo.ts`, `globoCombo.test.ts`
- Modify: `pindungeon-daily/src/client/pinball/overlay2d.js` (globo vivo: colores múltiples)
- Modify: `pindungeon-daily/herramientas/captura_combo.py` (si hace falta para 62 golpes)

**Interfaces:**
- Produces (además de lo de Task 7, que sigue igual):
  - `RANGOS_GLOBO` con los 30 rangos del spec; `frenesi(c) = clamp((c − 12) / 33, 0, 1)`.
  - `export const PALETA_FRENESI: readonly string[]` — los 10 colores del spec, en orden.
  - `export function coloresEnUso(combo: number): number` — `0` abajo de 23; si no `min(10, 4 + round(6 · (combo − 23) / 22))`.
  - `export function colorFrenesi(combo: number, k: number): string` — `PALETA_FRENESI[k mod coloresEnUso(combo)]` con `k` posiblemente negativo (módulo positivo); solo se llama con `coloresEnUso > 0`.
  - `estiloGlobo` igual; desde 23 su `contorno`/`numero` son los de la familia (el overlay pinta encima los colores múltiples).
- Consumes: todo lo de Task 7.

**Decisión del controlador (costo de arranque):** con 30 rangos el precálculo crecería a ~250 ms. Las formas se comparten por `(picos, amp, escala)` (los rangos de 44 a 60 son la misma forma), y no se precalculan todas al iniciar: al iniciar se construyen los rangos con `desde < 13`; los demás, uno por cuadro en los primeros cuadros del juego (antes de que un combo pueda llegar a 13). Si el globo necesita una forma que aún no existe, se construye en ese momento (respaldo). Reportar ms al iniciar y ms máximos por cuadro.

- [ ] **Step 1: Pruebas** (`globoCombo.test.ts`): actualizar `ranks follow the approved table` a la tabla nueva (p. ej. `p(4) = 'cute.'`, `p(8) = 'kinda ok?'`, `p(16) = 'STYLISH!'`, `p(22) = 'UNSTOPPABLE'`, `p(30) = 'MONSTROUS'`, `p(55) = 'WHAT ARE YOU'`, `p(60) = 'FREAK!!!'`, `p(99) = 'FREAK!!!'`; regla minúsculas/mayúsculas en todos), `frenzy` a 13 → >0, 45 → 1, y nuevas:

```ts
void test('frenzy colors grow from 4 at 23 to 10 at 45', () => {
  assert.equal(coloresEnUso(22), 0); assert.equal(coloresEnUso(23), 4);
  assert.equal(coloresEnUso(45), 10); assert.equal(coloresEnUso(80), 10);
  assert.ok(coloresEnUso(34) > 4 && coloresEnUso(34) < 10);
  assert.deepEqual(PALETA_FRENESI, ['#ff0044', '#f77622', '#fee761', '#63c74d', '#2ce8f5', '#0099db', '#b55088', '#f6757a', '#feae34', '#e43b44']);
  assert.equal(colorFrenesi(23, 4), '#ff0044');   // wraps at nc = 4
  assert.equal(colorFrenesi(23, -1), '#63c74d');  // negative k wraps positive
  assert.equal(colorFrenesi(45, 9), '#e43b44');
});
```
  Las pruebas de tamaño, anillo y fases siguen recorriendo todas las formas (ya construidas todas para la prueba).

- [ ] **Step 2: Correr y ver que fallan.**

- [ ] **Step 3: Implementar en `globoCombo.ts`** (tabla, frenesí, paleta, `coloresEnUso`, `colorFrenesi`, formas compartidas y construcción por partes; la API de construcción por partes la decide el implementador y la documenta en el reporte).

- [ ] **Step 4: Overlay** (bloque del globo vivo), solo con `coloresEnUso(combo) > 0`, sin alocar canvases/arreglos por cuadro, siguiendo las reglas de color del spec: bandas que corren en el contorno encendido con destello blanco, dígitos y letras de colores, chispas `2 + floor(6f) + nc` de colores, sombra de color con `nc ≥ 6`. El parpadeo rojo sigue ganando en el contorno. Abajo de 23 nada cambia. Agrupar los `fillRect` del anillo por tramos del mismo color (no un `fillStyle` por pixel).

- [ ] **Step 5: Verificar** — `npm run test:unit && npm run test:types && npm run lint && npm run test:fisica && npm run build`; captura de **62 golpes** en `nocturna movil` y revisar cuadros de 8, 12, 17, 24, 32, 42, 52 y 61 golpes contra `globo_v8.gif`; fps sin tope (`--disable-gpu-vsync --disable-frame-rate-limit`) en 50+ golpes contra la medición de Task 6 (nocturna fever 244 fps).

- [ ] **Step 6: Commit**

```bash
git add pindungeon-daily/src/client/pinball/globoCombo.ts pindungeon-daily/src/client/pinball/globoCombo.test.ts pindungeon-daily/src/client/pinball/overlay2d.js pindungeon-daily/herramientas/captura_combo.py
git commit -m "Combo: rango hasta 60 con 29 palabras y muchos colores en lo alto"
```
