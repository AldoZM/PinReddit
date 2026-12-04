# Efectos Visuales, Pop-ups de Puntos y Sistema de Combos — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar el sistema completo de feedback visual y combos en las 5 mesas diarias de PinDungeon Daily: números flotantes (`+100`, `+250`, `+2,500`) proyectados sobre el punto exacto de impacto, contador de combos con barra de tiempo y resumen final, 20 LEDs físicos de combo en el riel izquierdo del gabinete, chispas 3D pre-alocadas (`InstancedMesh`), ondas expansivas y aros de carga en portales/locks, pop elástico (*squash & stretch*) en bumpers, estela pixelada de bola y barrido de paletas, hitstop + micro-shake determinista + flash/pulso en `PALETTE_SHADER`, calor reactivo en el tablero superior y micro-barra de récord personal en el DMD.

**Architecture:** Toda la lógica determinista (racha de combos, pool de 20 pop-ups con anti-solapamiento, jerarquía de 4 tiers, hitstop, trauma de cámara, flash/pulso y detección de nuevo récord) vive en un módulo TypeScript puro `efectos.ts` probado con `node --test`. `fisicaGemini.js` enriquece `table.events` con coordenadas `(x, y, z)` en píxeles de física, `timerTotal` y evento de impacto de paleta sin modificar ninguna trayectoria física. El renderizado se divide en cuatro capas sin alocaciones por cuadro: capa 2D pixel art `<canvas id="fx">` a `288×512` (`overlay2d.js`, proyectada con `camMesa`), capa 3D pre-alocada (`efectos3d.js`), tira física de 20 LEDs en `Cabinet_SideRail_L` (`leds.ts` + `ledsRiel.js`) y post-proceso/displays (`render.js`, `tablero.js`, `marcador.js`), orquestados desde `juegoGemini.js`.

**Tech Stack:** Three.js `0.187.0` (`MeshToonMaterial`, `InstancedMesh`, `RingGeometry`, `ShaderMaterial` Endesga 32), Canvas 2D (`image-rendering: pixelated`), Planck.js `1.5.1`, TypeScript `6.0` (`node --experimental-strip-types --test`), ESLint `10`, Vite `8.3.7`, Python HTTP server + Playwright/Chromium headless.

**Referencias:** `docs/DISENO_FEEDBACK_VISUAL_Y_LANZADOR.md` (Parte 2), `docs/superpowers/plans/2026-11-28-lanzador-0-100.md`, `docs/superpowers/plans/2026-11-28-leds-riel.md`.

---

## 1. Herramientas, Entorno y Verificación

Todas las herramientas ya están instaladas en el proyecto (cero dependencias npm nuevas):

| Categoría | Herramienta / Script | Para qué se usa en este plan |
|---|---|---|
| **Render 3D y Post-proceso** | `three` (`0.187.0`) + `PALETTE_SHADER` (`render.js`) | `InstancedMesh` de 64 chispas (1 draw call), pool de 8 `RingGeometry` en piso, pivotes `THREE.Group` para *squash & stretch* de bumpers, 20 LEDs domo en `Cabinet_SideRail_L`, y 4 uniforms (`flash`, `flashColor`, `drainPulso`, `feverPulso`) cuantizados a Endesga 32. |
| **Overlay 2D Pixel Art** | Canvas 2D nativo (`<canvas id="fx">` `288×512`) + `LETRA` (`marcador.js`) | Dibujo de pop-ups pixel art 1:1 nítidos sin pasar por `PALETTE_SHADER` (evita contornos falsos y distorsión de `THREE.Sprite`), badge de combo con barra de tiempo, estela pixelada de bola y arco de paleta. |
| **Motor de Física** | `planck` (`1.5.1`) en `fisicaGemini.js` | Emisión de coordenadas `(x, y, z)` en píxeles de física (`× K = 1.28`), helper `ballSpeed()`, `timerTotal` en paradas (`lock`/`kickout`/`portal`) y detección pasiva de golpe fuerte en paletas. |
| **Pruebas Unitarias (TDD)** | `node --experimental-strip-types --test` (`npm run test:unit`) | Pruebas rápidas en Node 24+ sobre los módulos puros `efectos.ts` y `leds.ts` sin navegador ni Three.js. |
| **Pruebas de Física y Regresión** | `npm run test:fisica` + `herramientas/sim_gemini.mjs 200 <mesa>` | Ejecuta `prueba_skill.mjs`, `prueba_piezas.mjs` y el nuevo `prueba_eventos.mjs` en las 5 mesas; `sim_gemini.mjs` garantiza 0 cambios en rebotes, rieles, atorones y drenajes. |
| **Chequeo Estático** | `tsc --build` (`npm run test:types`) + `eslint` (`npm run lint`) | Valida `strict`, `exactOptionalPropertyTypes`, `noUncheckedIndexedAccess`, `noUnusedLocals` y `@typescript-eslint/no-floating-promises`. |
| **Empaquetado** | `vite build` (`npm run build` y `npm run build:itch`) | Genera `dist/client` (Reddit/Devvit) y el paquete para itch.io (sin mesa `gemini`). |
| **Inspección Visual y Profiling** | `python -m http.server 4180 --directory dist/client` + Chromium / Playwright MCP | Verifica alineación en vista móvil (`390×844`) y escritorio con sala arcade (`1280×800`) en las 5 mesas (`?mesa=...`), disparando eventos con `window.__efecto(...)` y midiendo `window.__stats` (`fps`, `worstMs`) y `window.__mallas`. |
| **Playtest Reddit** | `devvit playtest` (`npm run dev`) | Prueba final dentro del iframe de Reddit en `r/pindungeon_daily_dev` (escritorio y celular). |

### Flujo de Datos y Capas

```mermaid
flowchart LR
    PHYS["fisicaGemini.js\nevents + (x,y,z)\nballSpeed() / timerTotal"] --> JUEGO["juegoGemini.js\nproyectar(camMesa)\nhitstop / loop"]
    JUEGO --> EFX["efectos.ts (puro)\ncombo, 20 popups,\nhitstop, trauma, flash"]
    EFX --> OV2D["overlay2d.js (#fx 288x512)\npop-ups, badge combo,\nestela bola, arco paleta"]
    EFX --> FX3D["efectos3d.js (3D)\n64 chispas InstancedMesh,\n8 ondas, aro carga, pop bumpers"]
    EFX --> LEDSC["leds.ts + ledsRiel.js\n20 LEDs Cabinet_SideRail_L"]
    EFX --> SHAD["render.js (PALETTE_SHADER)\nflash, drainPulso, feverPulso"]
    EFX --> TAB["tablero.js\nsetCalor(heat)"]
    EFX --> DMD["marcador.js\nsetBest(n) + NEW RECORD!"]
```

---

## 2. Catálogo Completo de Métodos e Interfaces por Módulo

| Módulo | Métodos / Exports | Responsabilidad exacta | Costo en runtime |
|---|---|---|---|
| `mesaGemini.js` / `mesaNocturna.js` / `mesaAGY.js` | `centro(pts)` (exportado); `blancos[].cx`, `blancos[].cy` | Precalcula el centroide de cada blanco al cargar el JSON una sola vez. | `O(1)` al inicio |
| `fisicaGemini.js` | `MesaGemini.ballSpeed()`, `this.timerTotal`, coordenadas `{ x, y, z }` en `this.events`, evento pasivo `flipper` | Expone dónde ocurrió cada golpe y qué tan rápido va la bola sin tocar las fuerzas de Box2D. | `0` alocaciones extra por paso sin contacto |
| `efectos.ts` *(nuevo, puro)* | `crearEfectos(bestScore)`, `tierDePuntos(puntos, kind)`, `nivelCombo(hits)`, `calorCombo(hits)`, `registrarEvento(s, ev)`, `avanzarEfectos(s, dt, score)`, `desplazamientoCamara(trauma, t)` | Máquina de estados determinista de combos (`2.4 s`), pool fijo de 20 pop-ups con separación anti-solapamiento y clamping `288×512`, hitstop (`0.042 s`), trauma/shake, flash y detección única de nuevo récord. | Solo aritmética escalar |
| `overlay2d.js` *(nuevo)* | `crearOverlay2d(canvas)` → `{ registrarBola(...), destelloPaleta(...), dibujar(estado, ahora, dt) }` | Dibuja píxeles exactos `1:1` sobre `#fx` (`288×512`) usando `LETRA` (`5×7`): estela en anillo circular de 8 muestras, arco de paleta de 2 cuadros, pop-ups en 4 tiers, badge de combo con barra de tiempo y resumen al terminar racha. | 1 `clearRect` + rects enteros 2D |
| `efectos3d.js` *(nuevo)* | `RECETAS`, `crearEfectos3d(scene)` → `{ montarBumpers(...), chispas(...), onda(...), popBumper(...), actualizar(dt, espera) }` | `InstancedMesh` de 64 cubos (1 draw call), pool de 8 anillos `RingGeometry` (`Y = 1.6`), 1 anillo de carga contrayéndose en `lock`/`kickout`/`portal`, y *squash & stretch* en pivotes de bumpers. | 1 draw call chispas + ≤9 aros visibles; 0 allocs |
| `leds.ts` + `ledsRiel.js` | `estadoLedsCombo(combo, parpadeo)` en `leds.ts`; `montarLedsCombo(scene, mallas)` en `ledsRiel.js` | Refleja la tira de 20 LEDs domo en `Cabinet_SideRail_L` compartiendo las mismas 3 geometrías que `Cabinet_SideRail_R`; actualiza materiales solo si cambia la clave de estado. | 0 geometrías nuevas; 0 updates sin cambio |
| `render.js` | Uniforms `flash`, `flashColor`, `drainPulso`, `feverPulso` en `PALETTE_SHADER` | Mezcla sutil de flash en impactos grandes, borde rojo oscuro en `drain` y borde cian pulsante en `fever` antes de `nearestColor()` (100% Endesga 32). | 4 uniforms en el fragment shader existente |
| `tablero.js` | `Tablero.setCalor(heat)` | Acelera focos perimetrales (`5 → 17 Hz`), aviva antorchas (`+1 px` desde `heat >= 0.5`) y alterna oro/cian en `fever`. | 0 alocaciones |
| `marcador.js` | `Marcador.setBest(score)` | Dibuja micro-barra de progreso `120×2` puntos en `y = 30..31` de la pantalla normal hacia el récord personal (parpadea al superarlo). | Solo escribe en el `Uint8Array` existente |
| `juegoGemini.js` | `camMesa`, `proyectar(x, y, z)`, conexión en `acomodar()`, carga GLB, `efecto(ev)`, `draw()`, `loop()`, `window.__efectos` | Sincroniza `#fx` tanto en celular como en escritorio con sala arcade, aplica hitstop/micro-shake y enlaza todas las capas. | 1 `Vector3.project` por evento + 1 por frame para estela |

---

## 3. Global Constraints & Review Focus

- **Workspace y rama:** todo el código vive dentro de `pindungeon-daily/` (rutas de cada Task relativas a `pindungeon-daily/`), rama `prueba-tecnica`.
- **Paleta Endesga 32 y textos en inglés:** textos visibles (`HIT`, `FEVER!`, `COMBO`, `SAVED!`, `NEW RECORD!`, `SKILL!`, `LOCK!`) en inglés. Colores en Three.js que pasan por `PALETTE_SHADER` deben aplicar `.convertSRGBToLinear()` en emisivo/color básico para caer exacto en la entrada de paleta sin tramado lavado (como `ledsRiel.js:102`).
- **Cero alocaciones por cuadro:** nunca instanciar `new THREE.Vector3()`, `new THREE.Color()`, `new THREE.BoxGeometry()`, `new THREE.Mesh*Material()` ni `THREE.Light` dentro de `loop()`, `draw()`, `actualizar()` o `efecto()`.
- **Balance preservado:** el combo es visual por defecto (`comboPuntos` suma los puntos obtenidos dentro de la racha para mostrarlos al final, sin alterar `table.score` ni invalidar récords diarios).
- **Reglas de TypeScript / ESLint:** `type` (no `interface`), exports con nombre, cero casts `as X`, `exactOptionalPropertyTypes` y `noUncheckedIndexedAccess` respetados, `void test(...)` en pruebas, comentarios breves en inglés.
- **Reglas de Git:** commits en español, autor `Zetinaa3`, sin `Co-Authored-By` ni firmas de IA.
- **Puntos críticos de revisión:**
  1. `sling` solo refresca `comboTimer = 2.4` sin subir `combo` (evita combos infinitos por rebotes abajo).
  2. `#fx` en pantalla ancha (sala arcade) se posiciona exactamente en `{ left, top: top + hBg + hDmd, width: w, height: hMesa }` y proyecta con `camMesa` (aspect `288/512`), nunca con `cam`.
  3. `montarLedsCombo` y `fx3d.montarBumpers` se llaman **antes** de `juntarFijas(mallas)`.
  4. `juntarFijas()` excluye `o.userData.bumperPop` para no soldar las tapas de bumpers al escenario estático.
  5. En `hitstop > 0`, se congela solo el avance de `table.step(DT)` (y no se acumula `acc`), mientras `draw()`, chispas, pop-ups y flash siguen corriendo fluidos.
  6. Cuando `trauma === 0`, `cam.position` regresa exactamente a `(0, 980, 860)`.

---

## 4. Mapa de Archivos

| Archivo | Acción | Qué cambia |
|---|---|---|
| `src/client/pinball/mesaGemini.js` | Modificar | Exportar `centro(pts)` y añadir `cx, cy` a cada blanco |
| `src/client/pinball/mesaNocturna.js` | Modificar | Importar `centro` y añadir `cx, cy` a cada blanco |
| `src/client/pinball/mesaAGY.js` | Modificar | Importar `centro` y añadir `cx, cy` a cada blanco |
| `src/client/pinball/fisicaGemini.js` | Modificar | Coordenadas `(x, y, z)` y `nombre` en `this.events`, `timerTotal`, `ballSpeed()`, evento `flipper` |
| `herramientas/prueba_eventos.mjs` | Crear | Pruebas de coordenadas de eventos, `cx/cy` y `ballSpeed()` en las 5 mesas |
| `package.json` | Modificar | Añadir `prueba_eventos.mjs` al script `test:fisica` |
| `src/client/pinball/efectos.ts` | Crear | Lógica pura de combo, pool de pop-ups, hitstop, trauma/shake, flash y nuevo récord |
| `src/client/pinball/efectos.test.ts` | Crear | Pruebas unitarias (`node --test`) de `efectos.ts` |
| `tools/tsconfig.test.json` | Modificar | Incluir `../src/client/pinball/efectos.ts` |
| `src/client/game.html` | Modificar | Agregar `<canvas id="fx" width="288" height="512"></canvas>` |
| `src/client/game.css` | Modificar | Estilar `#fx` (`position: absolute; z-index: 2; pointer-events: none; image-rendering: pixelated`) |
| `src/client/pinball/overlay2d.js` | Crear | Render 2D pixel art de pop-ups (4 tiers), combo badge, resumen, estela y arco de paleta |
| `src/client/pinball/efectos3d.js` | Crear | `InstancedMesh` de 64 chispas, pool de 8 ondas, aro de carga en portales y pop de bumpers |
| `src/client/pinball/leds.ts` | Modificar | Exportar `estadoLedsCombo()` para los 20 LEDs de combo |
| `src/client/pinball/leds.test.ts` | Modificar | Añadir 4 pruebas unitarias para `estadoLedsCombo()` |
| `src/client/pinball/ledsRiel.js` | Modificar | Extraer fábrica común y exportar `montarLedsCombo(scene, mallas)` sobre `Cabinet_SideRail_L` |
| `src/client/pinball/render.js` | Modificar | Añadir uniforms `flash`, `flashColor`, `drainPulso`, `feverPulso` a `PALETTE_SHADER` |
| `src/client/pinball/tablero.js` | Modificar | Añadir `setCalor(heat)` para velocidad de focos, antorchas y modo `fever` |
| `src/client/pinball/marcador.js` | Modificar | Añadir `setBest(score)` y micro-barra de récord en `y = 30..31` |
| `src/client/pinball/juegoGemini.js` | Modificar | Integrar todas las capas, `camMesa`, hitstop, micro-shake, `window.__efectos` |
| `../BITACORA.md` | Modificar | Documentar sesión, mediciones de FPS/`worstMs`/`__mallas` y verificación en 5 mesas |

---

### Task 1: Coordenadas de impacto, `ballSpeed()`, `timerTotal` y evento de paleta en la física

**Files:**
- Modify: `src/client/pinball/mesaGemini.js:35-38,152`
- Modify: `src/client/pinball/mesaNocturna.js:10,64,73`
- Modify: `src/client/pinball/mesaAGY.js:5,80,89`
- Modify: `src/client/pinball/fisicaGemini.js:14,89,203,247,266-272,300,326-365,398-410,439-445,468,480-489`
- Create: `herramientas/prueba_eventos.mjs`
- Modify: `package.json:17`

**Interfaces:**
- Produces en `mesaGemini.js`: `export function centro(pts)` y `cx, cy` en cada objeto de `mesa.blancos`.
- Produces en `fisicaGemini.js`:
  - `table.timerTotal: number` (duración total de la parada actual en `lock`/`kickout`/`portal`)
  - `table.ballSpeed(): number` (rapidez actual en px/s de física)
  - Coordenadas `{ x, y, z }` en píxeles de física dentro de cada evento de `table.events` (`skill`, `bumper`, `sling`, `blanco`, `rail_in`, `rail_out`, `lock`, `valla`, `portal`, `kickout`, `drain`, `flipper`).

- [ ] **Step 1: Escribir la prueba que falla (`herramientas/prueba_eventos.mjs`)**

Crear `herramientas/prueba_eventos.mjs`:

```js
// Verifies scoring and visual feedback events carry finite physics coordinates (x, y, z) across all 5 tables.
// Uso: node herramientas/prueba_eventos.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";

const LECTORES = { nocturna: leerMesaNocturna, gemini: undefined, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY };
const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));

for (const [nombre, lector] of Object.entries(LECTORES)) {
  const t = new MesaGemini(leer(nombre), { bolas: 3, leer: lector });

  // 1) every target has precomputed centroid (cx, cy)
  for (const bl of t.blancos) {
    assert.ok(Number.isFinite(bl.cx) && Number.isFinite(bl.cy), `${nombre} blanco ${bl.nombre} sin cx/cy`);
  }

  // 2) ballSpeed helper starts at 0 and rises after launch
  assert.equal(typeof t.ballSpeed, "function", `${nombre} sin ballSpeed()`);
  assert.equal(t.ballSpeed(), 0, `${nombre} velocidad inicial != 0`);

  // 3) skill shot event carries finite coordinates
  t.launch(0.78);
  assert.ok(t.ballSpeed() >= 1400, `${nombre} velocidad tras launch baja`);
  const sk = t.events.find((e) => e.kind === "skill");
  assert.ok(sk && Number.isFinite(sk.x) && Number.isFinite(sk.y) && Number.isFinite(sk.z), `${nombre} skill sin coords`);
  t.events.length = 0;

  // 4) bumper kick emits bumper center, height and name
  const bm = t.bumpers[0];
  t.patear(bm.x, bm.y, null, 620, bm, "bumper");
  const evBm = t.events.find((e) => e.kind === "bumper");
  assert.equal(evBm.x, bm.x, `${nombre} bumper x`);
  assert.equal(evBm.y, bm.y, `${nombre} bumper y`);
  assert.equal(evBm.nombre, bm.nombre, `${nombre} bumper nombre`);
  assert.ok(Number.isFinite(evBm.z) && evBm.z > 0, `${nombre} bumper z`);
  t.events.length = 0;

  // 5) sling kick emits contact coordinates
  const sl = t.mesa.slings[0];
  t.patear(0, 0, sl.normal, 520, sl, "sling");
  const evSl = t.events.find((e) => e.kind === "sling");
  assert.ok(Number.isFinite(evSl.x) && Number.isFinite(evSl.y) && Number.isFinite(evSl.z), `${nombre} sling sin coords`);
  t.events.length = 0;

  // 6) detener sets timerTotal matching timer
  t.detener("lock", 100, 120, 0.8);
  assert.equal(t.timerTotal, 0.8, `${nombre} timerTotal`);
}

console.log("prueba_eventos: todo bien");
```

- [ ] **Step 2: Correr la prueba y confirmar que falla**

Run (desde `pindungeon-daily/`):
```bash
node herramientas/prueba_eventos.mjs
```
Expected: FAIL (`AssertionError: nocturna blanco ... sin cx/cy`).

- [ ] **Step 3: Implementar los cambios mínimos en los lectores de mesa y `fisicaGemini.js`**

1. En `src/client/pinball/mesaGemini.js`:
   - Línea 35: cambiar `function centro(pts)` a `export function centro(pts)`.
   - Línea 152: calcular centroide al empujar blancos:
     ```js
     if (/^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base)$/.test(p.nombre)) {
       const [cx, cy] = centro(puntos);
       mesa.blancos.push({ nombre: p.nombre.replace(/_(Body|Base)$/, ""), puntos, cx, cy });
     }
     ```
2. En `src/client/pinball/mesaNocturna.js`:
   - Línea 10: importar `centro`:
     ```js
     import { K, cajaDeSegmento, centro, paleta, paredesDeRampa, tapaEnV, sling } from "./mesaGemini.js";
     ```
   - Líneas 64 y 73: reemplazar ambos `mesa.blancos.push(...)` por:
     ```js
     const [cx, cy] = centro(puntos);
     mesa.blancos.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
     ```
3. En `src/client/pinball/mesaAGY.js`:
   - Línea 5: importar `centro`:
     ```js
     import { K, cajaDeSegmento, centro, paleta, paredesDeRampa, tapaEnV, sling } from "./mesaGemini.js";
     ```
   - Líneas 80 y 89: reemplazar ambos `mesa.blancos.push(...)` por:
     ```js
     const [cx, cy] = centro(puntos);
     mesa.blancos.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
     ```
4. En `src/client/pinball/fisicaGemini.js`:
   - Línea 14: importar `K`:
     ```js
     import { K, leerMesa } from "./mesaGemini.js";
     ```
   - En `constructor` (después de `this.timer = 0;` línea 88): agregar `this.timerTotal = 0;` y `this.flipperCooldown = 0;`.
   - En `makeFlipper(f)` (línea 203): agregar `userData: { type: "flipper", right: f.right }` a `opts`:
     ```js
     const opts = { density: TUNING.flipperDensity, restitution: 0.25, friction: 0.2, filterMaskBits: 0xffff & ~WALL_BIT, userData: { type: "flipper", right: f.right } };
     ```
   - En `launch(power)` (línea 247):
     ```js
     this.events.push({ kind: "skill", puntos: this.sumar("skill"), x: p.x * PX, y: p.y * PX, z: 16 * K });
     ```
   - En `detener(modo, x, y, t)` (líneas 266-272):
     ```js
     detener(modo, x, y, t) {
       this.modo = modo;
       this.timer = t;
       this.timerTotal = t;
       this.parada = { x, y };
       this.ball.setActive(false);
       this.ball.setTransform(V(x, y), 0);
     }
     ```
   - En `entrarBoca(nombre)` (línea 300):
     ```js
     this.events.push({ kind: "rail_in", riel: nombre, x: r.def.boca.x, y: r.def.boca.y, z: 14 * K });
     ```
   - En `finDeRiel(out)` (líneas 323-341): agregar `const endZ = r.path.at(r.path.length).p[2];` y pasar `x: out.x, y: out.y, z: endZ` en los 3 `this.events.push(...)` (`rail_out` desviador, `rail_out` kickout, `lock`, y `rail_out` final).
   - En `golpeValla(v)` (línea 350):
     ```js
     this.events.push({ kind: "valla", valla: v.nombre, quedan: VALLA_PASADAS - v.golpes, x: (v.a[0] + v.b[0]) / 2, y: (v.a[1] + v.b[1]) / 2, z: 12 * K });
     ```
   - En `entrarPortal(p)` (línea 356):
     ```js
     this.events.push({ kind: "portal", portal: p.nombre, x: p.x, y: p.y, z: 16 * K });
     ```
   - En `entrarKickout()` (línea 363):
     ```js
     this.events.push({ kind: "kickout", puntos: this.sumar("kickout"), x: this.mesa.kickout.x, y: this.mesa.kickout.y, z: 16 * K });
     ```
   - En `step(dt)`:
     - Línea 368: agregar `this.flipperCooldown = Math.max(0, this.flipperCooldown - dt);`.
     - Línea 405 (`blanco`):
       ```js
       this.events.push({ kind: "blanco", ref: ev.ref, puntos: this.sumar("blanco"), x: ev.ref.cx, y: ev.ref.cy, z: 14 * K });
       ```
     - Después de `else if (ev.type === "valla") this.golpeValla(ev.ref);` (línea 409):
       ```js
       else if (ev.type === "flipper" && this.flipperCooldown <= 0) {
         const fl = this.flippers.find((f) => f.def.right === ev.right);
         if (fl && Math.abs(fl.body.getAngularVelocity()) > 5) {
           const bp = this.ball.getPosition();
           this.flipperCooldown = 0.08;
           this.events.push({ kind: "flipper", right: ev.right, x: bp.x * PX, y: bp.y * PX, z: 12 * K });
         }
       }
       ```
     - Línea 444 (`drain`):
       ```js
       this.events.push({ kind: "drain", bola: this.bola, x, y: this.mesa.alto, z: 8 * K });
       ```
   - En `patear(...)` (línea 468):
     ```js
     this.events.push({
       kind,
       puntos: this.sumar(kind),
       x: kind === "bumper" ? cx : bp.x * PX,
       y: kind === "bumper" ? cy : bp.y * PX,
       z: (kind === "bumper" ? 18 : 12) * K,
       nombre: ref?.nombre,
     });
     ```
   - Después de `ballPos()` (línea 488): agregar:
     ```js
     ballSpeed() {
       if (this.modo !== "mesa") return 0;
       const v = this.ball.getLinearVelocity();
       return Math.hypot(v.x, v.y) * PX;
     }
     ```
5. En `package.json` línea 17:
   ```json
   "test:fisica": "node herramientas/prueba_skill.mjs && node herramientas/prueba_piezas.mjs && node herramientas/prueba_eventos.mjs",
   ```

- [ ] **Step 4: Correr pruebas de física y simulación de regresión**

Run (desde `pindungeon-daily/`):
```bash
npm run test:fisica && node herramientas/sim_gemini.mjs 100 nocturna
```
Expected: `prueba_skill: todo bien`, `prueba_piezas: todo bien`, `prueba_eventos: todo bien`, y `sim_gemini.mjs` reporta `0` atorones.

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/mesaGemini.js pindungeon-daily/src/client/pinball/mesaNocturna.js pindungeon-daily/src/client/pinball/mesaAGY.js pindungeon-daily/src/client/pinball/fisicaGemini.js pindungeon-daily/herramientas/prueba_eventos.mjs pindungeon-daily/package.json
git commit -m "Fisica: coordenadas de impacto en eventos, ballSpeed, timerTotal y centro en blancos"
```

---

### Task 2: Motor puro de Combos, Pop-ups, Hitstop, Shake y Récord (`efectos.ts`)

**Files:**
- Create: `src/client/pinball/efectos.ts`
- Create: `src/client/pinball/efectos.test.ts`
- Modify: `tools/tsconfig.test.json:21` (agregar `"../src/client/pinball/efectos.ts"`)

**Interfaces:**
- Consumes: nada (módulo 100% puro, sin imports relativos).
- Produces:
  - Constantes: `MAX_POPUPS = 20`, `COMBO_VENTANA = 2.4`, `HITSTOP_GRANDE = 0.042`, `LW_LOGICO = 288`, `LH_LOGICO = 512`.
  - Tipos: `TierPopup`, `NivelCombo`, `Popup`, `ResumenCombo`, `EventoVisual`, `EstadoEfectos`.
  - Funciones: `crearEfectos`, `tierDePuntos`, `nivelCombo`, `calorCombo`, `registrarEvento`, `avanzarEfectos`, `desplazamientoCamara`.

- [ ] **Step 1: Escribir las pruebas que fallan (`src/client/pinball/efectos.test.ts`)**

Crear `src/client/pinball/efectos.test.ts`:

```ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  COMBO_VENTANA,
  MAX_POPUPS,
  avanzarEfectos,
  calorCombo,
  crearEfectos,
  desplazamientoCamara,
  nivelCombo,
  registrarEvento,
  tierDePuntos,
} from './efectos.ts';

void test('tier hierarchy maps score values and kinds to 0..3', () => {
  assert.equal(tierDePuntos(10, 'sling'), 0);
  assert.equal(tierDePuntos(100, 'bumper'), 1);
  assert.equal(tierDePuntos(250, 'blanco'), 2);
  assert.equal(tierDePuntos(1000, 'kickout'), 2);
  assert.equal(tierDePuntos(0, 'valla'), 2);
  assert.equal(tierDePuntos(1500, 'skill'), 3);
  assert.equal(tierDePuntos(10000, 'rail_out'), 3);
});

void test('combo increments on scoring hits while sling only refreshes timer', () => {
  const s = crearEfectos(0);
  const r1 = registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  const r2 = registrarEvento(s, { kind: 'blanco', puntos: 250, sx: 160, sy: 210 });
  assert.equal(r1.comboSubio, true);
  assert.equal(r2.comboSubio, true);
  assert.equal(s.combo, 2);
  assert.equal(s.comboPuntos, 350);

  avanzarEfectos(s, 1.5, 350);
  assert.ok(s.comboTimer < 1.0);

  const rSling = registrarEvento(s, { kind: 'sling', puntos: 10, sx: 90, sy: 380 });
  assert.equal(rSling.comboSubio, false);
  assert.equal(s.combo, 2);
  assert.equal(s.comboTimer, COMBO_VENTANA);
  assert.equal(s.comboPuntos, 360);

  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  assert.equal(s.combo, 3);
  assert.equal(nivelCombo(s.combo), 'warm');
  assert.equal(nivelCombo(6), 'hot');
  assert.equal(nivelCombo(10), 'fever');
  assert.equal(calorCombo(2), 0);
  assert.equal(calorCombo(10), 1);
});

void test('combo expiration creates summary when hits >= 3 and resets state', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 4; i++) {
    registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  }
  avanzarEfectos(s, COMBO_VENTANA + 0.1, 400);
  assert.equal(s.combo, 0);
  assert.equal(s.comboPuntos, 0);
  assert.equal(s.resumen?.hits, 4);
  assert.equal(s.resumen?.puntos, 400);
  avanzarEfectos(s, 1.2, 400);
  assert.equal(s.resumen, null);
});

void test('popup pool caps at MAX_POPUPS, separates close spawns, and clamps bounds', () => {
  const s = crearEfectos(0);
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 142, sy: 201 });
  const p0 = s.popups[0];
  const p1 = s.popups[1];
  assert.ok(p0 && p1);
  assert.notEqual(p0.sx, p1.sx);
  assert.ok(p1.sy < p0.sy);

  // clamp extremes into visible logical playfield
  registrarEvento(s, { kind: 'blanco', puntos: 250, sx: -50, sy: 999 });
  const clamped = s.popups[s.popups.length - 1];
  assert.ok(clamped && clamped.sx >= 24 && clamped.sy <= 480);

  for (let i = 0; i < MAX_POPUPS + 8; i++) {
    registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  }
  assert.equal(s.popups.length, MAX_POPUPS);
});

void test('big hits trigger hitstop, trauma and flash; camera returns to zero at rest', () => {
  const s = crearEfectos(0);
  registrarEvento(s, { kind: 'lock', puntos: 2500, sx: 150, sy: 120 });
  assert.ok(s.hitstop > 0 && s.hitstop <= 0.06);
  assert.ok(s.trauma >= 0.45);
  assert.ok(s.flash > 0);
  assert.deepEqual(desplazamientoCamara(0, 10), { x: 0, y: 0, z: 0 });
  const off = desplazamientoCamara(0.6, 1.2);
  assert.ok(Math.abs(off.x) > 0 || Math.abs(off.y) > 0);

  registrarEvento(s, { kind: 'drain' });
  assert.equal(s.combo, 0);
  assert.ok(s.drainPulso > 0);
});

void test('new record triggers once when score exceeds positive bestScore', () => {
  const s = crearEfectos(1000);
  assert.equal(avanzarEfectos(s, 0.016, 950).nuevoRecord, false);
  assert.equal(avanzarEfectos(s, 0.016, 1000).nuevoRecord, false);
  assert.equal(avanzarEfectos(s, 0.016, 1050).nuevoRecord, true);
  assert.equal(avanzarEfectos(s, 0.016, 2000).nuevoRecord, false);

  const sinPrevio = crearEfectos(0);
  assert.equal(avanzarEfectos(sinPrevio, 0.016, 500).nuevoRecord, false);
});
```

- [ ] **Step 2: Correr la prueba y confirmar que falla**

Run (desde `pindungeon-daily/`):
```bash
node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/pinball/efectos.test.ts
```
Expected: FAIL (`Cannot find module ... efectos.ts`).

- [ ] **Step 3: Implementar `src/client/pinball/efectos.ts` y registrarlo en `tools/tsconfig.test.json`**

Crear `src/client/pinball/efectos.ts`:

```ts
// Pure visual feedback state: combo streak, floating score pop-ups, hitstop, camera trauma,
// shader flash/pulses and one-shot new-record detection. Zero DOM or three.js imports.

export const MAX_POPUPS = 20;
export const COMBO_VENTANA = 2.4; // seconds before a combo streak expires
export const HITSTOP_GRANDE = 0.042; // ~2.5 frames at 60 fps on major awards
export const LW_LOGICO = 288;
export const LH_LOGICO = 512;

const DT_MAX = 0.1;
const MARGEN_X = 24;
const MARGEN_Y_MIN = 22;
const MARGEN_Y_MAX = 480;
const DIST_SOLAPE = 22;
const VENTANA_SOLAPE = 0.25;
const DUR_RESUMEN = 0.95;

export type TierPopup = 0 | 1 | 2 | 3;
export type NivelCombo = 'none' | 'warm' | 'hot' | 'fever';

export type Popup = {
  id: number;
  texto: string;
  sub: string | null;
  sx: number;
  sy: number;
  tier: TierPopup;
  t: number;
  dur: number;
  combo: number;
};

export type ResumenCombo = {
  hits: number;
  puntos: number;
  t: number;
  dur: number;
};

export type EventoVisual = {
  kind: string;
  puntos?: number | undefined;
  sx?: number | undefined;
  sy?: number | undefined;
  riel?: string | undefined;
  quedan?: number | undefined;
  carga?: number | undefined;
};

export type EstadoEfectos = {
  popups: Popup[];
  nextId: number;
  combo: number;
  comboTimer: number;
  comboPuntos: number;
  comboPulso: number;
  resumen: ResumenCombo | null;
  hitstop: number;
  trauma: number;
  flash: number;
  flashColor: string;
  drainPulso: number;
  bestScore: number;
  recordRoto: boolean;
};

const DUR_TIER: Record<TierPopup, number> = {
  0: 0.42,
  1: 0.62,
  2: 0.85,
  3: 1.15,
};

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function conComas(n: number): string {
  return Math.floor(n)
    .toString()
    .replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

export function crearEfectos(bestScore: number): EstadoEfectos {
  return {
    popups: [],
    nextId: 1,
    combo: 0,
    comboTimer: 0,
    comboPuntos: 0,
    comboPulso: 0,
    resumen: null,
    hitstop: 0,
    trauma: 0,
    flash: 0,
    flashColor: '#ffffff',
    drainPulso: 0,
    bestScore: Math.max(0, Math.floor(bestScore)),
    recordRoto: false,
  };
}

export function tierDePuntos(puntos: number, kind: string): TierPopup {
  if (kind === 'valla') return 2;
  if (kind === 'sling' || puntos < 50) return 0;
  if (puntos < 250) return 1;
  if (puntos < 1500) return 2;
  return 3;
}

export function nivelCombo(hits: number): NivelCombo {
  if (hits >= 10) return 'fever';
  if (hits >= 6) return 'hot';
  if (hits >= 3) return 'warm';
  return 'none';
}

// normalized 0..1 combo heat for board lights and torch flames
export function calorCombo(hits: number): number {
  return clamp((hits - 2) / 8, 0, 1);
}

function cerrarCombo(s: EstadoEfectos): void {
  if (s.combo >= 3) {
    s.resumen = { hits: s.combo, puntos: s.comboPuntos, t: 0, dur: DUR_RESUMEN };
  }
  s.combo = 0;
  s.comboTimer = 0;
  s.comboPuntos = 0;
  s.comboPulso = 0;
}

function crearPopup(
  s: EstadoEfectos,
  texto: string,
  sub: string | null,
  sxRaw: number,
  syRaw: number,
  tier: TierPopup
): void {
  let sx = sxRaw;
  let sy = syRaw;
  // nudge new pop-up aside if a recent one occupies the same spot
  for (let i = s.popups.length - 1; i >= 0; i--) {
    const o = s.popups[i];
    if (!o || o.t >= VENTANA_SOLAPE) continue;
    if (Math.hypot(o.sx - sx, o.sy - sy) < DIST_SOLAPE) {
      sx += s.nextId % 2 === 0 ? 14 : -14;
      sy -= 10;
      break;
    }
  }
  sx = clamp(sx, MARGEN_X, LW_LOGICO - MARGEN_X);
  sy = clamp(sy, MARGEN_Y_MIN, MARGEN_Y_MAX);

  if (s.popups.length >= MAX_POPUPS) s.popups.shift();
  s.popups.push({
    id: s.nextId++,
    texto,
    sub,
    sx,
    sy,
    tier,
    t: 0,
    dur: DUR_TIER[tier],
    combo: s.combo,
  });
}

function subEtiqueta(ev: EventoVisual): string | null {
  if (ev.kind === 'lock') return 'LOCK!';
  if (ev.kind === 'skill') return 'SKILL!';
  if (ev.kind === 'rail_out' && ev.riel === 'balcon') return 'BALCONY!';
  if (ev.kind === 'rail_out' && ev.riel === 'hotel') return 'ROOFTOP!';
  return null;
}

export function registrarEvento(
  s: EstadoEfectos,
  ev: EventoVisual
): { comboSubio: boolean } {
  let comboSubio = false;
  const puntos = ev.puntos ?? 0;

  if (ev.kind === 'drain' || ev.kind === 'game_over') {
    cerrarCombo(s);
    if (ev.kind === 'drain') s.drainPulso = 0.28;
    return { comboSubio };
  }

  if (ev.kind === 'launch') {
    const carga = ev.carga ?? 0;
    if (carga >= 0.75) s.trauma = clamp(s.trauma + 0.22, 0, 1);
    return { comboSubio };
  }

  if (ev.kind === 'rail_in' || ev.kind === 'portal') {
    s.trauma = clamp(s.trauma + 0.2, 0, 1);
    return { comboSubio };
  }

  if (ev.kind === 'valla') {
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.75;
    crearPopup(s, 'SAVED!', null, sx, sy, 2);
    s.trauma = clamp(s.trauma + 0.24, 0, 1);
    return { comboSubio };
  }

  if (puntos > 0) {
    if (ev.kind === 'sling') {
      // slings refresh an active streak timer without inflating hit count
      if (s.combo > 0) {
        s.comboTimer = COMBO_VENTANA;
        s.comboPuntos += puntos;
      }
    } else {
      s.combo += 1;
      s.comboTimer = COMBO_VENTANA;
      s.comboPuntos += puntos;
      s.comboPulso = 0.16;
      s.resumen = null;
      comboSubio = true;
    }

    const tier = tierDePuntos(puntos, ev.kind);
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.45;
    crearPopup(s, `+${conComas(puntos)}`, subEtiqueta(ev), sx, sy, tier);

    if (tier === 3) {
      s.trauma = clamp(s.trauma + 0.55, 0, 1);
      s.flash = 0.12;
      s.flashColor =
        ev.riel === 'balcon' || ev.riel === 'hotel' ? '#fee761' : '#2ce8f5';
      if (ev.kind === 'lock' || ev.kind === 'skill' || puntos >= 2500) {
        s.hitstop = Math.max(s.hitstop, HITSTOP_GRANDE);
      }
    } else if (ev.kind === 'kickout') {
      s.trauma = clamp(s.trauma + 0.24, 0, 1);
    }
  }

  return { comboSubio };
}

export function avanzarEfectos(
  s: EstadoEfectos,
  dt: number,
  scoreActual: number
): { nuevoRecord: boolean } {
  const d = clamp(dt, 0, DT_MAX);
  s.hitstop = Math.max(0, s.hitstop - d);
  s.trauma = Math.max(0, s.trauma - 4.5 * d);
  s.flash = Math.max(0, s.flash - d);
  s.drainPulso = Math.max(0, s.drainPulso - d);
  s.comboPulso = Math.max(0, s.comboPulso - d);

  if (s.combo > 0) {
    s.comboTimer = Math.max(0, s.comboTimer - d);
    if (s.comboTimer <= 0) cerrarCombo(s);
  }

  if (s.resumen) {
    s.resumen.t += d;
    if (s.resumen.t >= s.resumen.dur) s.resumen = null;
  }

  // compact live pop-ups in place
  let w = 0;
  for (let i = 0; i < s.popups.length; i++) {
    const p = s.popups[i];
    if (!p) continue;
    p.t += d;
    if (p.t < p.dur) s.popups[w++] = p;
  }
  s.popups.length = w;

  let nuevoRecord = false;
  if (s.bestScore > 0 && !s.recordRoto && scoreActual > s.bestScore) {
    s.recordRoto = true;
    nuevoRecord = true;
    s.flash = Math.max(s.flash, 0.14);
    s.flashColor = '#fee761';
    s.trauma = clamp(s.trauma + 0.4, 0, 1);
  }

  return { nuevoRecord };
}

// deterministic micro-shake offset in Three.js units (~1..3 logical px); exact zero at rest
export function desplazamientoCamara(
  trauma: number,
  t: number
): { x: number; y: number; z: number } {
  if (trauma <= 0) return { x: 0, y: 0, z: 0 };
  const amp = trauma * trauma * 6;
  return {
    x: Math.sin(t * 73) * amp,
    y: Math.cos(t * 61) * amp * 0.6,
    z: Math.sin(t * 89) * amp * 0.5,
  };
}
```

En `tools/tsconfig.test.json`, agregar `"../src/client/pinball/efectos.ts"` justo después de `"../src/client/pinball/leds.ts"`.

- [ ] **Step 4: Correr pruebas unitarias, tipos y lint**

Run (desde `pindungeon-daily/`):
```bash
npm run test:unit && npm run test:types && npm run lint
```
Expected: PASS (todas las pruebas existentes + 6 pruebas nuevas en `efectos.test.ts`, 0 errores de tipos ni lint).

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/efectos.ts pindungeon-daily/src/client/pinball/efectos.test.ts pindungeon-daily/tools/tsconfig.test.json
git commit -m "Efectos: motor puro de combos, pop-ups, hitstop, micro-shake y record con pruebas"
```

---

### Task 3: Capa 2D Pixel Art `#fx` (`overlay2d.js`: pop-ups, badge combo, estela y arco de paleta)

**Files:**
- Modify: `src/client/game.html:15` (agregar `<canvas id="fx" width="288" height="512"></canvas>`)
- Modify: `src/client/game.css:48-54` (agregar regla `#fx`)
- Create: `src/client/pinball/overlay2d.js`

**Interfaces:**
- Consumes: `LETRA`, `conComas` de `./marcador.js`; `LW`, `LH` de `./render.js`; `COMBO_VENTANA`, `nivelCombo` de `./efectos.ts`.
- Produces: `crearOverlay2d(canvas)` → `{ registrarBola(sx, sy, modo, rapidez, nivel, dt), destelloPaleta(sx, sy, derecha), dibujar(estado, ahora, dt) }`.

- [ ] **Step 1: Agregar `<canvas id="fx">` a `game.html` y `game.css`**

En `src/client/game.html`, justo después de `<canvas id="c" width="288" height="512"></canvas>`:
```html
    <canvas id="fx" width="288" height="512"></canvas>
```

En `src/client/game.css`, después del bloque `#tablero, #dmd`:
```css
/* capa 2D pixel art (288x512) alineada sobre la mesa por acomodar(): pop-ups, combo y estela */
#fx {
  position: absolute;
  z-index: 2;
  pointer-events: none;
  image-rendering: pixelated;
  image-rendering: crisp-edges;
}
```

- [ ] **Step 2: Implementar `src/client/pinball/overlay2d.js`**

Crear `src/client/pinball/overlay2d.js`:

```js
// Crisp 288x512 pixel-art 2D overlay aligned over the playfield (#fx):
// 1) Ball speed / rail / combo-heat trail (fixed 8-sample ring buffer)
// 2) Brief flipper hit smear arc
// 3) Four-tier floating score pop-ups (+10, +100, +250, +2,500, SAVED!)
// 4) Live combo badge with draining timer bar and end-of-streak summary
import { LETRA, conComas } from "./marcador.js";
import { LW, LH } from "./render.js";
import { COMBO_VENTANA, nivelCombo } from "./efectos.ts";

const CONTORNO = "#0b0a12";
const SOMBRA_ROJA = "#a22633";
const FONDO_BARRA = "#181425";
const CREMA = "#ead4aa";
const ORO = "#fee761";
const AMBAR = "#feae34";
const NARANJA = "#f77622";
const ROJO = "#e43b44";
const MAGENTA = "#ff0044";
const CIAN = "#2ce8f5";
const BLANCO = "#ffffff";

const easeOutCubic = (u) => 1 - (1 - u) ** 3;
const anchoTxt = (txt, k) => txt.length * 6 * k - k;

function glifos(g, texto, x0, y0, k, color, yMin = 0, yMax = 7) {
  g.fillStyle = color;
  let x = Math.round(x0);
  const y = Math.round(y0);
  for (const ch of texto.toUpperCase()) {
    const gl = LETRA[ch] ?? LETRA[" "];
    for (let r = yMin; r < yMax; r++) {
      const fila = gl[r];
      for (let c = 0; c < 5; c++) {
        if (fila & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
      }
    }
    x += 6 * k;
  }
}

function textoContorno(g, texto, cx, y, k, color, sombra = null, colorAbajo = null) {
  const x = Math.round(cx - anchoTxt(texto, k) / 2);
  const yr = Math.round(y);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, 1], [1, 1]]) {
    glifos(g, texto, x + dx, yr + dy, k, CONTORNO);
  }
  if (sombra) glifos(g, texto, x, yr + 1, k, sombra);
  if (colorAbajo) {
    glifos(g, texto, x, yr, k, color, 0, 4);
    glifos(g, texto, x, yr, k, colorAbajo, 4, 7);
  } else {
    glifos(g, texto, x, yr, k, color);
  }
}

function cruzDestello(g, x, y, color) {
  const rx = Math.round(x);
  const ry = Math.round(y);
  g.fillStyle = color;
  g.fillRect(rx - 2, ry, 5, 1);
  g.fillRect(rx, ry - 2, 1, 5);
}

export function crearOverlay2d(canvas) {
  canvas.width = LW;
  canvas.height = LH;
  const g = canvas.getContext("2d");

  // fixed 8-sample ring buffer for the pixel ball trail (zero per-frame allocations)
  const MAX_ESTELA = 8;
  const estela = Array.from({ length: MAX_ESTELA }, () => ({ x: 0, y: 0, color: null, vida: 0 }));
  let estelaIdx = 0;
  let estelaAcc = 0;

  // fixed 2-slot flipper smear pool
  const arcos = [
    { x: 0, y: 0, der: false, t: 1 },
    { x: 0, y: 0, der: false, t: 1 },
  ];
  let arcoIdx = 0;

  return {
    registrarBola(sx, sy, modo, rapidez, nivel, dt) {
      for (const p of estela) p.vida = Math.max(0, p.vida - dt);
      estelaAcc += dt;
      if (estelaAcc < 0.016) return;
      estelaAcc = 0;

      const enRiel = modo === "riel" || modo === "portal";
      let color = null;
      if (enRiel) color = CIAN;
      else if (nivel === "fever") color = estelaIdx % 2 === 0 ? CIAN : MAGENTA;
      else if (nivel === "hot") color = estelaIdx % 2 === 0 ? NARANJA : ORO;
      else if (rapidez > 1000) color = ORO;

      if (!color) return;
      const slot = estela[estelaIdx];
      estelaIdx = (estelaIdx + 1) % MAX_ESTELA;
      slot.x = sx;
      slot.y = sy;
      slot.color = color;
      slot.vida = enRiel ? 0.18 : 0.14;
    },

    destelloPaleta(sx, sy, derecha) {
      const a = arcos[arcoIdx];
      arcoIdx = (arcoIdx + 1) % arcos.length;
      a.x = sx;
      a.y = sy;
      a.der = derecha;
      a.t = 0;
    },

    dibujar(estado, ahora, dt) {
      g.clearRect(0, 0, LW, LH);

      // 1) pixel ball trail
      for (let i = 0; i < MAX_ESTELA; i++) {
        const p = estela[i];
        if (p.vida <= 0 || !p.color) continue;
        const u = p.vida / 0.18;
        const tam = u > 0.7 ? 4 : u > 0.45 ? 3 : u > 0.2 ? 2 : 1;
        const x = Math.round(p.x - tam / 2);
        const y = Math.round(p.y - tam / 2);
        if (tam >= 3) {
          g.fillStyle = CONTORNO;
          g.fillRect(x - 1, y - 1, tam + 2, tam + 2);
        }
        g.fillStyle = p.color;
        g.fillRect(x, y, tam, tam);
      }

      // 2) brief flipper impact smear
      for (const a of arcos) {
        if (a.t >= 0.09) continue;
        a.t += dt;
        const dir = a.der ? -1 : 1;
        const x = Math.round(a.x);
        const y = Math.round(a.y);
        g.fillStyle = a.t < 0.04 ? BLANCO : CREMA;
        g.fillRect(x - 2, y - 3, 4, 2);
        g.fillRect(x + dir * 3, y - 6, 3, 2);
        g.fillRect(x - dir * 4, y - 1, 2, 2);
      }

      // 3) floating score pop-ups (4 tiers)
      for (const p of estado.popups) {
        const u = Math.min(1, p.t / p.dur);
        const sube = p.tier === 0 ? 10 : p.tier === 1 ? 18 : p.tier === 2 ? 22 : 28;
        const y = p.sy - sube * easeOutCubic(u);

        // blink out on last 0.15 s for tiers 1..3
        if (p.tier >= 1 && p.dur - p.t < 0.15 && Math.floor(p.t * 28) % 2 === 1) continue;

        if (p.tier === 0) {
          textoContorno(g, p.texto, p.sx, y, 1, CREMA);
        } else if (p.tier === 1) {
          textoContorno(g, p.texto, p.sx, y, 1, ORO, SOMBRA_ROJA);
        } else if (p.tier === 2) {
          const k = p.t < 0.11 ? 2 : 1;
          textoContorno(g, p.texto, p.sx, y - (k === 2 ? 3 : 0), k, AMBAR, null, NARANJA);
        } else {
          const ciclo = [CIAN, ORO, BLANCO][Math.floor(ahora / 70) % 3];
          textoContorno(g, p.texto, p.sx, y - 4, 2, ciclo, SOMBRA_ROJA);
          if (p.sub) textoContorno(g, p.sub, p.sx, y + 12, 1, BLANCO);
          const half = anchoTxt(p.texto, 2) / 2 + 5;
          if (Math.floor(ahora / 80) % 2 === 0) {
            cruzDestello(g, p.sx - half, y, BLANCO);
            cruzDestello(g, p.sx + half, y + 8, CIAN);
          }
        }
      }

      // 4) live combo badge (top-left of playfield) or end-of-streak summary
      if (estado.combo >= 2) {
        const nivel = nivelCombo(estado.combo);
        const pulso = estado.comboPulso > 0;
        const x0 = 10;
        const y0 = pulso ? 8 : 10;
        const etiqueta = nivel === "fever" ? `${estado.combo} HIT!` : `${estado.combo} HIT`;
        let color = CREMA;
        if (pulso) color = BLANCO;
        else if (nivel === "warm") color = ORO;
        else if (nivel === "hot") color = NARANJA;
        else if (nivel === "fever") color = Math.floor(ahora / 90) % 2 === 0 ? CIAN : MAGENTA;

        const wTxt = anchoTxt(etiqueta, 1);
        const wBox = Math.max(46, wTxt + 8);
        // crisp retro frame once combo reaches 3+
        if (estado.combo >= 3) {
          g.fillStyle = CONTORNO;
          g.fillRect(x0 - 3, y0 - 3, wBox + 4, 20);
          g.fillStyle = FONDO_BARRA;
          g.fillRect(x0 - 2, y0 - 2, wBox + 2, 18);
        }
        textoContorno(g, etiqueta, x0 + (wBox - 2) / 2, y0, 1, color);

        // draining combo timer bar
        const bx = x0;
        const by = y0 + 10;
        const bw = wBox - 4;
        const ratio = Math.max(0, Math.min(1, estado.comboTimer / COMBO_VENTANA));
        g.fillStyle = CONTORNO;
        g.fillRect(bx - 1, by - 1, bw + 2, 5);
        g.fillStyle = FONDO_BARRA;
        g.fillRect(bx, by, bw, 3);
        g.fillStyle = nivel === "fever" ? CIAN : nivel === "hot" ? ROJO : ORO;
        g.fillRect(bx, by, Math.ceil(bw * ratio), 3);

        if (nivel === "fever") {
          const fc = Math.floor(ahora / 100) % 2 === 0 ? ORO : BLANCO;
          textoContorno(g, "FEVER!", x0 + (wBox - 2) / 2, y0 + 18, 1, fc);
        }
      } else if (estado.resumen) {
        const r = estado.resumen;
        if (r.dur - r.t > 0.25 || Math.floor(r.t * 20) % 2 === 0) {
          const sube = 8 * easeOutCubic(Math.min(1, r.t / r.dur));
          const msg = `${r.hits} HIT +${conComas(r.puntos)}`;
          textoContorno(g, msg, 10 + anchoTxt(msg, 1) / 2, 12 - sube, 1, ORO, SOMBRA_ROJA);
        }
      }
    },
  };
}
```

- [ ] **Step 3: Verificar tipos, lint y build**

Run (desde `pindungeon-daily/`):
```bash
npm run test:types && npm run lint && npm run build
```
Expected: PASS sin errores.

- [ ] **Step 4: Commit**

```bash
git add pindungeon-daily/src/client/game.html pindungeon-daily/src/client/game.css pindungeon-daily/src/client/pinball/overlay2d.js
git commit -m "Efectos: capa 2D pixel art #fx con pop-ups, badge de combo, estela y arco de paleta"
```

---

### Task 4: Efectos 3D pre-alocados (`efectos3d.js`: chispas, ondas, carga de portales y pop de bumpers)

**Files:**
- Create: `src/client/pinball/efectos3d.js`

**Interfaces:**
- Consumes: `THREE`, `mallas` (antes de `juntarFijas()`), `table.bumpers`, `toV`.
- Produces:
  - `RECETAS`: paletas Endesga 32 por tipo de evento (`sling`, `bumper`, `blanco`, `valla`, `grande`, `launch`).
  - `crearEfectos3d(scene)` → `{ montarBumpers(mallas, bumpers, toV), chispas(pos, cantidad, colores, velEscala?), onda(pos, radio0, color), popBumper(nombre), actualizar(dt, espera) }`.

- [ ] **Step 1: Implementar `src/client/pinball/efectos3d.js`**

Crear `src/client/pinball/efectos3d.js`:

```js
// Pre-allocated 3D arcade VFX (zero runtime geometries, materials or lights):
// 1) 64 pixel sparks in a single InstancedMesh (1 draw call)
// 2) Pool of 8 floor shockwave rings (RingGeometry at Y = 1.6)
// 3) Contracting charge ring while ball is held in lock / kickout / portal
// 4) Elastic squash-and-stretch ("pop") pivots for all table bumpers
import * as THREE from "three";

const MAX_CHISPAS = 64;
const MAX_ONDAS = 8;
const GRAVEDAD = -420;
const DUR_POP = 0.13;

export const RECETAS = {
  sling: ["#ead4aa", "#fee761"],
  bumper: ["#fee761", "#feae34", "#ffffff"],
  blanco: ["#f77622", "#2ce8f5"],
  valla: ["#2ce8f5", "#ffffff"],
  grande: ["#2ce8f5", "#fee761", "#ffffff"],
  launch: ["#63c74d", "#fee761", "#f77622", "#ff0044"],
};

// Endesga 32 colors converted once more to linear so PALETTE_SHADER hits exact entries
function colorLineal(hex, dst) {
  return dst.set(hex).convertSRGBToLinear();
}

export function crearEfectos3d(scene) {
  // --- 1) 64 pixel sparks (1 draw call) ---
  const geoChispa = new THREE.BoxGeometry(3.2, 3.2, 3.2);
  const matChispa = new THREE.MeshBasicMaterial({ color: "#ffffff" });
  const inst = new THREE.InstancedMesh(geoChispa, matChispa, MAX_CHISPAS);
  inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  inst.frustumCulled = false;
  inst.castShadow = inst.receiveShadow = false;
  scene.add(inst);

  const dummy = new THREE.Object3D();
  const colorTmp = new THREE.Color();
  const chispasPool = Array.from({ length: MAX_CHISPAS }, () => ({
    vida: 0,
    dur: 0.3,
    x: 0,
    y: 0,
    z: 0,
    vx: 0,
    vy: 0,
    vz: 0,
  }));
  let cursorChispa = 0;
  let chispasActivas = false;

  // initialize all instances hidden (scale 0)
  dummy.scale.set(0, 0, 0);
  dummy.updateMatrix();
  colorTmp.set("#ffffff");
  for (let i = 0; i < MAX_CHISPAS; i++) {
    inst.setMatrixAt(i, dummy.matrix);
    inst.setColorAt(i, colorTmp);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;

  // --- 2) pool of 8 floor shockwave rings ---
  const geoAro = new THREE.RingGeometry(0.76, 1.0, 16);
  geoAro.rotateX(-Math.PI / 2);
  const ondas = Array.from({ length: MAX_ONDAS }, () => {
    const mat = new THREE.MeshBasicMaterial({ color: "#fee761", side: THREE.DoubleSide });
    const malla = new THREE.Mesh(geoAro, mat);
    malla.visible = false;
    malla.position.y = 1.6;
    scene.add(malla);
    return { malla, mat, t: 1, dur: 0.22, r0: 18 };
  });
  let cursorOnda = 0;

  // --- 3) contracting charge ring for lock / kickout / portal ---
  const matCarga = new THREE.MeshBasicMaterial({ color: "#2ce8f5", side: THREE.DoubleSide });
  colorLineal("#2ce8f5", matCarga.color);
  const aroCarga = new THREE.Mesh(geoAro, matCarga);
  aroCarga.visible = false;
  scene.add(aroCarga);

  // --- 4) bumper squash-and-stretch pivots ---
  const bumperPivots = new Map(); // nombre -> { pivot, pop }

  // deterministic fast PRNG so sparks stay repeatable and allocation-free
  let seed = 1337;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

  return {
    // call before juntarFijas() so upper bumper meshes stay detached and pivot around bumper center
    montarBumpers(mallas, bumpers, toV) {
      for (const bm of bumpers) {
        const prefijo = `${bm.nombre}_`;
        const partes = mallas.filter(
          (o) => o.parent && o.name.startsWith(prefijo) && !o.name.endsWith("_Skirt")
        );
        if (!partes.length) continue;
        const centro = toV(bm.x, bm.y, 0);
        const pivot = new THREE.Group();
        pivot.position.copy(centro);
        for (const o of partes) {
          o.userData.bumperPop = true;
          o.geometry = o.geometry.clone();
          o.geometry.applyMatrix4(o.matrixWorld);
          o.geometry.translate(-centro.x, 0, -centro.z);
          o.position.set(0, 0, 0);
          o.rotation.set(0, 0, 0);
          o.scale.set(1, 1, 1);
          o.parent.remove(o);
          pivot.add(o);
        }
        scene.add(pivot);
        bumperPivots.set(bm.nombre, { pivot, pop: 0 });
      }
    },

    chispas(pos, cantidad, colores = RECETAS.bumper, velEscala = 1) {
      let colorCambio = false;
      for (let k = 0; k < cantidad; k++) {
        const i = cursorChispa;
        cursorChispa = (cursorChispa + 1) % MAX_CHISPAS;
        const p = chispasPool[i];
        const ang = rnd() * Math.PI * 2;
        const spd = (70 + rnd() * 130) * velEscala;
        p.x = pos.x;
        p.y = Math.max(4, pos.y);
        p.z = pos.z;
        p.vx = Math.cos(ang) * spd;
        p.vz = Math.sin(ang) * spd;
        p.vy = (90 + rnd() * 140) * velEscala;
        p.dur = 0.22 + rnd() * 0.2;
        p.vida = p.dur;
        colorLineal(colores[k % colores.length], colorTmp);
        inst.setColorAt(i, colorTmp);
        colorCambio = true;
      }
      chispasActivas = true;
      if (colorCambio && inst.instanceColor) inst.instanceColor.needsUpdate = true;
    },

    onda(pos, radio0 = 20, color = "#fee761") {
      const o = ondas[cursorOnda];
      cursorOnda = (cursorOnda + 1) % MAX_ONDAS;
      o.malla.position.set(pos.x, Math.max(1.6, pos.y - 12), pos.z);
      colorLineal(color, o.mat.color);
      o.r0 = radio0;
      o.t = 0;
      o.dur = 0.22;
      o.malla.visible = true;
      o.malla.scale.set(radio0, 1, radio0);
    },

    popBumper(nombre) {
      const b = bumperPivots.get(nombre);
      if (b) b.pop = DUR_POP;
    },

    // espera: { activa: boolean, pos: THREE.Vector3, progreso: number } for lock/kickout/portal charge ring
    actualizar(dt, espera) {
      // 1) sparks
      if (chispasActivas) {
        let vivas = 0;
        for (let i = 0; i < MAX_CHISPAS; i++) {
          const p = chispasPool[i];
          if (p.vida <= 0) {
            dummy.scale.set(0, 0, 0);
            dummy.position.set(0, -100, 0);
            dummy.updateMatrix();
            inst.setMatrixAt(i, dummy.matrix);
            continue;
          }
          p.vida = Math.max(0, p.vida - dt);
          p.vy += GRAVEDAD * dt;
          p.x += p.vx * dt;
          p.y = Math.max(2, p.y + p.vy * dt);
          p.z += p.vz * dt;
          const u = p.vida / p.dur;
          // stepped pixel shrink instead of smooth fade
          const sc = u > 0.65 ? 1 : u > 0.35 ? 0.7 : u > 0.1 ? 0.4 : 0;
          dummy.position.set(p.x, p.y, p.z);
          dummy.scale.set(sc, sc, sc);
          dummy.updateMatrix();
          inst.setMatrixAt(i, dummy.matrix);
          if (p.vida > 0) vivas++;
        }
        inst.instanceMatrix.needsUpdate = true;
        chispasActivas = vivas > 0;
      }

      // 2) shockwave rings
      for (const o of ondas) {
        if (!o.malla.visible) continue;
        o.t += dt;
        if (o.t >= o.dur) {
          o.malla.visible = false;
          continue;
        }
        const u = o.t / o.dur;
        const ease = 1 - (1 - u) ** 3;
        const r = o.r0 * (1 + 1.2 * ease);
        o.malla.scale.set(r, 1, r);
        o.malla.visible = o.dur - o.t > 0.04 || Math.floor(o.t * 30) % 2 === 0;
      }

      // 3) contracting charge ring during lock / kickout / portal wait
      if (espera?.activa) {
        const u = Math.max(0, Math.min(1, espera.progreso));
        const r = 34 * (1 - u * 0.72);
        aroCarga.position.set(espera.pos.x, Math.max(2, espera.pos.y - 6), espera.pos.z);
        aroCarga.scale.set(r, 1, r);
        aroCarga.visible = u < 0.8 || Math.floor(u * 30) % 2 === 0;
      } else {
        aroCarga.visible = false;
      }

      // 4) bumper elastic squash & stretch
      for (const b of bumperPivots.values()) {
        if (b.pop <= 0) continue;
        b.pop = Math.max(0, b.pop - dt);
        if (b.pop === 0) {
          b.pivot.scale.set(1, 1, 1);
          continue;
        }
        const u = 1 - b.pop / DUR_POP;
        const pulso = Math.sin(u * Math.PI);
        const sXZ = 1 + 0.22 * pulso;
        const sY = 1 - 0.12 * pulso;
        b.pivot.scale.set(sXZ, sY, sXZ);
      }
    },
  };
}
```

- [ ] **Step 2: Verificar tipos, lint y build**

Run (desde `pindungeon-daily/`):
```bash
npm run test:types && npm run lint && npm run build
```
Expected: PASS.

- [ ] **Step 3: Commit**

```bash
git add pindungeon-daily/src/client/pinball/efectos3d.js
git commit -m "Efectos 3D: pool de chispas InstancedMesh, ondas, aro de carga y pop de bumpers"
```

---

### Task 5: 20 LEDs físicos de Combo en el riel izquierdo (`leds.ts` y `ledsRiel.js`)

**Files:**
- Modify: `src/client/pinball/leds.ts` (agregar `estadoLedsCombo`)
- Modify: `src/client/pinball/leds.test.ts` (agregar 4 pruebas de `estadoLedsCombo`)
- Modify: `src/client/pinball/ledsRiel.js` (factorizar `crearTira` y exportar `montarLedsCombo(scene, mallas)`)

**Interfaces:**
- Consumes en `leds.ts`: `type NivelCombo` de `./efectos.ts`.
- Produces en `leds.ts`: `estadoLedsCombo(c: { hits: number; progreso: number; nivel: NivelCombo }, parpadeo: boolean): Led[]`.
- Produces en `ledsRiel.js`: `montarLedsCombo(scene, mallas)` → `{ actualizar(c, dt, ahora): void } | null` sobre `Cabinet_SideRail_L` (verificado en los 5 `.glb`).

- [ ] **Step 1: Escribir las pruebas que fallan en `src/client/pinball/leds.test.ts`**

Agregar al import de `leds.test.ts` `estadoLedsCombo` y al final del archivo:

```ts
void test('combo off lights no left rail leds', () => {
  const bajo = estadoLedsCombo({ hits: 1, progreso: 1, nivel: 'none' }, false);
  assert.equal(bajo.length, N_LEDS);
  assert.equal(bajo.filter((l) => l.modo === 'prendido').length, 0);

  const vacio = estadoLedsCombo({ hits: 5, progreso: 0, nivel: 'warm' }, false);
  assert.equal(vacio.filter((l) => l.modo === 'prendido').length, 0);
});

void test('warm combo lights leds proportionally to remaining timer in gold', () => {
  const leds = estadoLedsCombo({ hits: 4, progreso: 0.5, nivel: 'warm' }, false);
  const on = leds.flatMap((l, i) => (l.modo === 'prendido' ? [i] : []));
  assert.deepEqual(on, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
  for (let i = 0; i < 10; i++) assert.equal(leds[i]?.color, '#fee761');
});

void test('hot combo grades orange to red along lit leds', () => {
  const leds = estadoLedsCombo({ hits: 7, progreso: 1, nivel: 'hot' }, false);
  assert.equal(leds.filter((l) => l.modo === 'prendido').length, 20);
  assert.equal(leds[0]?.color, '#f77622');
  assert.equal(leds[19]?.color, '#e43b44');
});

void test('fever combo alternates cyan and white across active leds', () => {
  const a = estadoLedsCombo({ hits: 10, progreso: 0.75, nivel: 'fever' }, false);
  const b = estadoLedsCombo({ hits: 10, progreso: 0.75, nivel: 'fever' }, true);
  assert.equal(a.filter((l) => l.modo === 'prendido').length, 15);
  assert.equal(a[0]?.color, '#2ce8f5');
  assert.equal(a[1]?.color, '#ffffff');
  assert.equal(b[0]?.color, '#ffffff');
  assert.equal(b[1]?.color, '#2ce8f5');
});
```

- [ ] **Step 2: Correr la prueba y confirmar que falla**

Run (desde `pindungeon-daily/`):
```bash
node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/pinball/leds.test.ts
```
Expected: FAIL (`estadoLedsCombo` no exportada).

- [ ] **Step 3: Implementar `estadoLedsCombo` en `leds.ts` y `montarLedsCombo` en `ledsRiel.js`**

1. En `src/client/pinball/leds.ts`, agregar el import de `type NivelCombo` y la función:

```ts
import type { NivelCombo } from './efectos.ts';
```

Al final de `src/client/pinball/leds.ts`:

```ts
// Left cabinet rail: 20 LEDs drain in real time with the combo window and flash in fever
export function estadoLedsCombo(
  c: { hits: number; progreso: number; nivel: NivelCombo },
  parpadeo: boolean
): Led[] {
  const activo = c.hits >= 2 && c.progreso > 0;
  const n = activo
    ? Math.min(N_LEDS, Math.max(1, Math.ceil(c.progreso * N_LEDS)))
    : 0;
  const leds: Led[] = [];
  for (let i = 0; i < N_LEDS; i++) {
    if (i >= n) {
      leds.push({ modo: 'apagado', color: null });
      continue;
    }
    let color = '#fee761';
    if (c.nivel === 'hot') color = i < 10 ? '#f77622' : '#e43b44';
    else if (c.nivel === 'fever') {
      color = (i + (parpadeo ? 1 : 0)) % 2 === 0 ? '#2ce8f5' : '#ffffff';
    }
    leds.push({ modo: 'prendido', color });
  }
  return leds;
}
```

2. En `src/client/pinball/ledsRiel.js`:
   - Importar `estadoLedsCombo` junto a `estadoLeds`.
   - Compartir las 3 geometrías (`geoZocalo`, `geo`, `geoBrillo`) como constantes de módulo para no duplicar buffers entre el riel derecho y el izquierdo.
   - Extraer `crearTira(scene, mallas, patronRiel)` y usarla en `montarLeds(scene, mallas)` (`/^Cabinet_SideRail_R/`) y en el nuevo `export function montarLedsCombo(scene, mallas)` (`/^Cabinet_SideRail_L/`):

```js
const RIEL_DER = /^Cabinet_SideRail_R/;
const RIEL_IZQ = /^Cabinet_SideRail_L/;

// shared dome-in-bezel geometries reused by both cabinet rails
const GEO_ZOCALO = new THREE.CylinderGeometry(4.5, 4.6, 0.4, 24);
const GEO_DOMO = (() => {
  const g = new THREE.SphereGeometry(3.5, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, 0.6, 1);
  return g;
})();
const GEO_BRILLO = new THREE.SphereGeometry(1, 8, 6);

function crearTira(scene, mallas, patron) {
  const riel = mallas.filter((o) => patron.test(o.name));
  if (!riel.length) return null;
  const caja = new THREE.Box3();
  for (const o of riel) caja.expandByObject(o);
  const mat = Array.isArray(riel[0].material) ? riel[0].material[0] : riel[0].material;
  const apagado = (mat?.color ?? new THREE.Color("#feae34")).clone().multiplyScalar(0.7);
  const matZocalo = toon({ color: (mat?.color ?? apagado).clone().multiplyScalar(0.3) });
  const x = (caja.min.x + caja.max.x) / 2;
  const leds = [];
  for (let i = 0; i < N_LEDS; i++) {
    const z = Z0 - i * PASO;
    const zocalo = new THREE.Mesh(GEO_ZOCALO, matZocalo);
    zocalo.position.set(x, caja.max.y, z);
    const m = new THREE.Mesh(
      GEO_DOMO,
      toon({ color: apagado.clone(), emissive: NEGRO.clone(), emissiveIntensity: 1 })
    );
    m.position.set(x, caja.max.y + 0.2, z);
    const brillo = new THREE.Mesh(
      GEO_BRILLO,
      toon({ color: BRILLO_APAGADO.clone(), emissive: NEGRO.clone(), emissiveIntensity: 1 })
    );
    brillo.position.set(x - 1, caja.max.y + 1.6, z - 1);
    for (const o of [zocalo, m, brillo]) {
      o.castShadow = o.receiveShadow = false;
      scene.add(o);
    }
    leds.push({ m, brillo });
  }
  return { leds, apagado };
}

function pintarTira(tira, estado) {
  estado.forEach((l, i) => {
    const mt = tira.leds[i].m.material;
    const mb = tira.leds[i].brillo.material;
    if (l.modo === "prendido") {
      mb.color.copy(NEGRO);
      mb.emissive.copy(BLANCO);
      mt.color.copy(NEGRO);
      mt.emissive.set(l.color).convertSRGBToLinear();
    } else {
      mb.color.copy(BRILLO_APAGADO);
      mb.emissive.copy(NEGRO);
      mt.color.copy(l.modo === "banda" ? BANDA : tira.apagado);
      mt.emissive.copy(NEGRO);
    }
  });
}

export function montarLedsCombo(scene, mallas) {
  const tira = crearTira(scene, mallas, RIEL_IZQ);
  if (!tira) return null;
  let clave = "";
  return {
    actualizar(combo, ahora) {
      const parpadeo = Math.floor(ahora / 75) % 2 === 1;
      const estado = estadoLedsCombo(combo, parpadeo);
      const nueva = estado.map((l) => l.color ?? l.modo).join("|");
      if (nueva === clave) return;
      clave = nueva;
      pintarTira(tira, estado);
    },
  };
}
```

- [ ] **Step 4: Correr pruebas unitarias, tipos y lint**

Run (desde `pindungeon-daily/`):
```bash
npm run test:unit && npm run test:types && npm run lint
```
Expected: PASS (todas las pruebas pasan, incluyendo las 4 nuevas en `leds.test.ts`).

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/leds.ts pindungeon-daily/src/client/pinball/leds.test.ts pindungeon-daily/src/client/pinball/ledsRiel.js
git commit -m "Efectos: 20 LEDs fisicos de combo en el riel izquierdo compartiendo geometria"
```

---

### Task 6: Flash/Pulso en `PALETTE_SHADER`, calor en `tablero.js` y barra de récord en `marcador.js`

**Files:**
- Modify: `src/client/pinball/render.js:89-146`
- Modify: `src/client/pinball/tablero.js:70-191`
- Modify: `src/client/pinball/marcador.js:83-186`

**Interfaces:**
- Produces en `render.js`: uniforms `flash`, `flashColor`, `drainPulso`, `feverPulso` en `PALETTE_SHADER`.
- Produces en `tablero.js`: `tablero.setCalor(heat: number)`.
- Produces en `marcador.js`: `marcador.setBest(score: number)`.

- [ ] **Step 1: Agregar uniforms de flash y pulso a `PALETTE_SHADER` (`src/client/pinball/render.js`)**

En `PALETTE_SHADER.uniforms` (líneas 90-98):
```js
    flash: { value: 0 },
    flashColor: { value: new THREE.Color("#ffffff") },
    drainPulso: { value: 0 },
    feverPulso: { value: 0 },
```
En `PALETTE_SHADER.fragmentShader` (declaración de uniforms línea 102):
```glsl
    uniform vec2 res; uniform float near; uniform float far;
    uniform float flash; uniform vec3 flashColor; uniform float drainPulso; uniform float feverPulso;
```
Justo antes de `gl_FragColor = vec4(nearestColor(c + dith), 1.0);` (línea 144):
```glsl
      c = mix(c, flashColor, clamp(flash, 0.0, 0.35));
      float bordeAbajo = smoothstep(0.28, 0.0, vUv.y);
      c = mix(c, vec3(0.635, 0.149, 0.2), bordeAbajo * clamp(drainPulso, 0.0, 0.65));
      float bordeLado = smoothstep(0.14, 0.0, min(vUv.x, 1.0 - vUv.x));
      c = mix(c, vec3(0.173, 0.91, 0.961), bordeLado * clamp(feverPulso, 0.0, 0.35));
```

- [ ] **Step 2: Agregar `setCalor(heat)` a `Tablero` (`src/client/pinball/tablero.js`)**

1. En `constructor(canvas)` (línea 77): agregar `this.calor = 0;`.
2. Nuevo método debajo de `reaccion(tipo)`:
   ```js
   setCalor(heat) {
     this.calor = Math.max(0, Math.min(1, heat));
   }
   ```
3. En `foco(i, n, gameOver)` (línea 152):
   ```js
   const vel = 5 + this.calor * 12;
   const paso = this.calor >= 0.5 ? 3 : 4;
   if ((i + Math.floor(t * vel)) % paso !== 0) return C.focoApagado;
   if (this.calor >= 0.99) return (i + Math.floor(t * 10)) % 2 === 0 ? C.cian : C.focoPrendido;
   return C.focoPrendido;
   ```
4. En `dibujar(dt, gameOver)` (línea 174):
   ```js
   const extra = e?.tipo === "grande" || this.calor >= 0.5 ? 1 : 0;
   ```

- [ ] **Step 3: Agregar barra de progreso de récord personal a `Marcador` (`src/client/pinball/marcador.js`)**

1. En `constructor(canvas)` (línea 95): agregar `this.best = 0;`.
2. Nuevo método debajo de `avisar(...)`:
   ```js
   setBest(n) {
     this.best = Math.max(0, Math.floor(n || 0));
   }
   ```
3. Al final de `normal(estado, ahora)` (después de línea 185):
   ```js
   if (this.best > 0) {
     const X0 = 4;
     const ANCHO = 120;
     const superado = estado.score > this.best;
     const ratio = Math.min(1, estado.score / this.best);
     const llenos = Math.round(ratio * ANCHO);
     this.punto(X0, 30);
     this.punto(X0 + ANCHO - 1, 30);
     if (!superado || Math.floor(ahora / 140) % 2 === 0) {
       for (let i = 0; i < llenos; i++) {
         this.punto(X0 + i, 30);
         this.punto(X0 + i, 31);
       }
     }
   }
   ```

- [ ] **Step 4: Verificar tipos, lint y build**

Run (desde `pindungeon-daily/`):
```bash
npm run test:types && npm run lint && npm run build
```
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/client/pinball/render.js pindungeon-daily/src/client/pinball/tablero.js pindungeon-daily/src/client/pinball/marcador.js
git commit -m "Efectos: flash/pulso en PALETTE_SHADER, calor reactivo en tablero y barra de record en DMD"
```

---

### Task 7: Integración en `juegoGemini.js`, prueba visual en las 5 mesas y `BITACORA.md`

**Files:**
- Modify: `src/client/pinball/juegoGemini.js`
- Modify: `../BITACORA.md`

- [ ] **Step 1: Conectar todos los módulos en `src/client/pinball/juegoGemini.js`**

1. Imports nuevos (junto a líneas 12-28):
   ```js
   import { montarLeds, montarLedsCombo } from "./ledsRiel.js";
   import {
     COMBO_VENTANA,
     avanzarEfectos,
     calorCombo,
     crearEfectos,
     desplazamientoCamara,
     nivelCombo,
     registrarEvento,
   } from "./efectos.ts";
   import { crearOverlay2d } from "./overlay2d.js";
   import { RECETAS, crearEfectos3d } from "./efectos3d.js";
   import { browserStore, dailyKey, readDailyBest, readTableBest, recordGame } from "../menu/records.ts";
   ```
2. Helper de récord inicial + instancias (`overlay`, `efectos`, `fx3d`, `camMesa`, `projVec`):
   ```js
   const leerBestActual = () =>
     MODO === "daily" ? readDailyBest(ALMACEN, dailyKey(POST_ID, Date.now())) : readTableBest(ALMACEN, MESA);
   let efectos = crearEfectos(leerBestActual());
   marcador.setBest(efectos.bestScore);
   const overlay = crearOverlay2d(document.getElementById("fx"));
   ```
3. En `acomodar()` (línea 141): alinear `#fx` exacto sobre la mesa:
   ```js
   const fxCanvas = document.getElementById("fx");
   Object.assign(fxCanvas.style, { left: `${left}px`, top: `${top + hBg + hDmd}px`, width: `${w}px`, height: `${hMesa}px` });
   ```
4. Debajo de `cam` (líneas 155-158): guardar base de cámara, crear `camMesa` (aspect `LW / LH` fijo) y helper `proyectar`:
   ```js
   const CAM_BASE = new THREE.Vector3(0, 980, 860);
   const camMesa = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
   camMesa.position.copy(CAM_BASE);
   camMesa.lookAt(0, 0, 30);
   const projVec = new THREE.Vector3();
   const fxPos = new THREE.Vector3();
   function proyectar(x, y, z = 14 * K) {
     projVec.set(x / K - 200, z / K, y / K - 380).project(camMesa);
     return {
       sx: (projVec.x * 0.5 + 0.5) * LW,
       sy: (0.5 - projVec.y * 0.5) * LH,
     };
   }
   ```
5. Crear `const fx3d = crearEfectos3d(scene);` y `let ledsCombo = null;` junto a `let leds = null;` (línea 432).
6. En carga del GLB (justo **antes** de `juntarFijas(mallas)` en línea 470):
   ```js
   leds = montarLeds(scene, mallas);
   ledsCombo = montarLedsCombo(scene, mallas);
   fx3d.montarBumpers(mallas, table.bumpers, toV);
   juntarFijas(mallas);
   ```
   Y dentro de `juntarFijas(mallas)` (línea 542):
   ```js
   if (!o.parent || !o.userData.matKey || o.userData.destella || o.userData.bumperPop) continue;
   ```
7. En `plunger(v)` (líneas 658-666):
   - Al reiniciar partida (`table.nuevaPartida()`), refrescar `efectos = crearEfectos(leerBestActual()); marcador.setBest(efectos.bestScore);`.
   - Al soltar el lanzador (`if (!v && lanzador.fase === "cargando")`):
     ```js
     const c = soltar(lanzador);
     table.launch(c);
     registrarEvento(efectos, { kind: "launch", carga: c });
     fx3d.chispas(ball.position, 4 + Math.round(c * 12), RECETAS.launch, 0.7 + c * 0.5);
     ```
8. En `efecto(ev)` (líneas 747-793):
   - Al inicio de `efecto(ev)`:
     ```js
     const fallback = table.ballPos();
     const ex = ev.x ?? fallback.x;
     const ey = ev.y ?? fallback.y;
     const ez = ev.z ?? fallback.z + 14 * K;
     const { sx, sy } = proyectar(ex, ey, ez);
     fxPos.set(ex / K - 200, ez / K, ey / K - 380);
     if (ev.kind === "flipper") {
       overlay.destelloPaleta(sx, sy, Boolean(ev.right));
       fx3d.chispas(fxPos, 4, RECETAS.sling, 0.7);
       return;
     }
     registrarEvento(efectos, { ...ev, sx, sy });
     ```
   - Dentro de cada `case` de `switch (ev.kind)`:
     - `bumper`: `fx3d.popBumper(ev.nombre); fx3d.chispas(fxPos, 8, RECETAS.bumper); fx3d.onda(fxPos, 22, "#fee761");`
     - `blanco`: `fx3d.chispas(fxPos, 10, RECETAS.blanco); fx3d.onda(fxPos, 18, "#f77622");`
     - `sling`: `fx3d.chispas(fxPos, 4, RECETAS.sling, 0.75);`
     - `valla`: `fx3d.chispas(fxPos, 12, RECETAS.valla); fx3d.onda(fxPos, 20, "#2ce8f5");`
     - `kickout` / `portal`: `fx3d.chispas(fxPos, 12, RECETAS.blanco); fx3d.onda(fxPos, 24, "#f77622");`
     - `lock` / `skill` / `rail_out` (si `ev.puntos >= 1500`): `fx3d.chispas(fxPos, 20, RECETAS.grande, 1.35); fx3d.onda(fxPos, 28, "#2ce8f5");`
     - `drain`: `fx3d.chispas(fxPos, 8, ["#e43b44", "#a22633"], 0.6);`
9. En `draw(now)` y `loop(now)`:
   - En `loop(now)`: solo avanzar el bucle `while (acc >= DT && n < 12)` cuando `efectos.hitstop <= 0` (si hay hitstop, no acumular `acc`).
   - Llamar `const { nuevoRecord } = avanzarEfectos(efectos, dt, table.score);` y si `nuevoRecord`:
     ```js
     marcador.animar("mediano", { titulo: "NEW RECORD!", sub: conComas(table.score) });
     tablero.reaccion("grande");
     fx3d.chispas(ball.position, 20, RECETAS.grande, 1.4);
     ```
   - En `draw(now)`:
     - Aplicar micro-shake determinista a `cam.position` y `camMesa.position` desde `CAM_BASE` + `desplazamientoCamara(efectos.trauma, now / 1000)` y `camMesa.lookAt(0, 0, 30)`.
     - Actualizar `fx3d.actualizar(dtLuz, { activa: table.modo === "lock" || table.modo === "kickout" || table.modo === "portal", pos: ball.position, progreso: table.timerTotal > 0 ? 1 - table.timer / table.timerTotal : 0 })`.
     - Actualizar uniforms de `postMat`:
       ```js
       postMat.uniforms.flash.value = efectos.flash > 0 ? (efectos.flash / 0.12) * 0.32 : 0;
       postMat.uniforms.flashColor.value.set(efectos.flashColor);
       postMat.uniforms.drainPulso.value = efectos.drainPulso > 0 ? (efectos.drainPulso / 0.28) * 0.6 : 0;
       const esFever = nivelCombo(efectos.combo) === "fever";
       postMat.uniforms.feverPulso.value = esFever ? 0.16 + 0.14 * (0.5 + 0.5 * Math.sin(now * 0.018)) : 0;
       ```
     - Actualizar estela y dibujar `#fx`:
       ```js
       const pb = proyectar(b.x, b.y, b.z + table.mesa.rBola);
       overlay.registrarBola(pb.sx, pb.sy, table.modo, table.ballSpeed(), nivelCombo(efectos.combo), dtLuz);
       overlay.dibujar(efectos, now, dtLuz);
       ```
   - En `loop(now)`:
     ```js
     tablero.setCalor(calorCombo(efectos.combo));
     ledsCombo?.actualizar(
       { hits: efectos.combo, progreso: efectos.comboTimer / COMBO_VENTANA, nivel: nivelCombo(efectos.combo) },
       now
     );
     ```
   - Exponer `window.__efectos = efectos;` junto a `window.__efecto = efecto;`.

- [ ] **Step 2: Correr toda la suite de verificaciones automatizadas**

Run (desde `pindungeon-daily/`):
```bash
npm run test:unit && npm run test:types && npm run lint && npm run test:fisica && npm run build && npm run build:itch && node herramientas/sim_gemini.mjs 200 nocturna
```
Expected: todas las pruebas unitarias, tipos, lint, física, builds y simulación de 200 lanzamientos pasan en verde (0 atorones).

- [ ] **Step 3: Verificación visual y de FPS en las 5 mesas**

Servir `dist/client`:
```bash
python -m http.server 4180 --directory dist/client
```
Probar en navegador / Playwright en `?mesa=nocturna`, `gemini`, `ciberciudad`, `espacio` y `templo`, tanto en móvil (`390×844`) como en escritorio con sala arcade (`1280×800`):
- Ejecutar racha sintética en consola (`for (let i = 0; i < 10; i++) window.__efecto({ kind: "bumper", puntos: 100, x: 250, y: 300, z: 23, nombre: window.__mesa.bumpers[0].nombre })`): comprobar que los `+100` nacen exactamente sobre el bumper sin encimarse, el bumper hace *pop*, brotan chispas y ondas, el badge sube `3 HIT → 6 HIT → 10 HIT! / FEVER!`, los 20 LEDs de `Cabinet_SideRail_L` se encienden y vacían con el timer, y el tablero acelera focos y antorchas.
- Ejecutar premio grande (`window.__efecto({ kind: "lock", puntos: 2500, x: 250, y: 260, z: 23 })`): comprobar hitstop breve, chispas en fuente, flash sutil Endesga 32 y regreso exacto de `cam.position` a `(0, 980, 860)`.
- Verificar alineación 1:1 de `#fx` sobre la mesa en `1280×800` (sala arcade visible).
- Registrar `window.__stats` (`fps`, `worstMs`) y `window.__mallas` antes y después en las 5 mesas.

- [ ] **Step 4: Actualizar `BITACORA.md` y commits**

```bash
git add pindungeon-daily/src/client/pinball/juegoGemini.js
git commit -m "Efectos: integracion de pop-ups, combos, LEDs izquierdos, chispas, shader y record en las 5 mesas"
```

Documentar la sesión de hoy y las mediciones de FPS/`__mallas` en `BITACORA.md`, luego:
```bash
git add BITACORA.md docs/superpowers/plans/2026-12-04-efectos-visuales-combo.md
git commit -m "Bitacora y plan: efectos visuales, pop-ups de puntos y sistema de combos"
```
