# Diseño y Plan Técnico: Lanzador 0–100% y Feedback Visual de Puntos

Fecha: 2026-11-28
Proyecto: **PinReddit / PinDungeon Daily** (`pindungeon-daily`)
Estado: **Borrador detallado de diseño e implementación** (listo para revisar decisiones con Aldo y bajarlo a código por fases)

---

## 1. Contexto y Diagnóstico Actual

Antes de diseñar mejoras visuales, este es el estado real del código hoy en `prueba-tecnica`:

| Área | Cómo está hoy | Limitación actual |
|---|---|---|
| **Carga del lanzador (`0% → 100%`)** | En `src/client/pinball/juegoGemini.js` (`charge` sube `0 → 1` a `0.6/s`, ~`1.67 s` hasta 100%), el único indicador es texto monospace en `#hud`: `· launch 45%` en la esquina inferior derecha. | No se siente físico ni arcade; en celular el pulgar derecho queda cerca/encima de esa esquina y el usuario apenas nota que existe una escala de 0 a 100%. |
| **Piezas 3D del lanzador en los GLB** | Los 5 modelos `.glb` **ya incluyen mallas del lanzador** (`Plunger_Rod`, `Plunger_Spring`, `Plunger_HandleKnob`/`Plunger_Knob`, `Plunger_Plate`/`Plunger_RubberTip`, y `mapa_05_nocturna.glb` además trae `PlungerGauge_Tick_0..4`), pero `juntarFijas()` (`juegoGemini.js:518`) solo excluye `Pinball_*` y `Flipper_*`. | Las mallas del lanzador se fusionan en `Junta_*` al cargar y quedan congeladas como decoración estática. |
| **Feedback de puntos en la mesa 3D** | `destellar()` pinta temporalmente `emissive = #fee761` en bumpers/blancos (`0.09–0.25 s`) y rota 2 `PointLight` (`#feae34`) en bumpers. | No hay números flotantes (`+100`, `+2,500`) en el lugar del golpe, ni chispas, ni ondas expansivas, ni rebote de escala en bumpers, ni sensación de racha. |
| **Eventos de física (`fisicaGemini.js`)** | `table.events` emite `bumper`, `sling`, `blanco`, `rail_in`, `rail_out`, `portal`, `lock`, `kickout`, `valla`, `drain`, `game_over`. | Los eventos de `bumper`, `sling`, `kickout`, `rail_out`, etc. **no incluyen coordenadas `(x, y, z)`** del punto de impacto; solo envían `{ kind, puntos }`. |
| **DMD (`marcador.js`)** | Matriz de puntos ámbar `128×32` con niveles `chico`, `mediano`, `grande`, `fin`, `gameover` y conteo rodante de score. | `LETRA` **no tiene el glifo `"%"`**; no muestra barra de lanzamiento ni progreso hacia el récord personal. |
| **Tablero ilustrado (`tablero.js`)** | Muro de calabozo `128×(28..44)` con título `PINDUNGEON / DAILY`, 2 antorchas y anillo de focos que reacciona a `chico/mediano/grande/fin`. | No reacciona a la carga del lanzador ni a la intensidad/racha sostenida de golpes. |

### Restricciones Técnicas que Debe Cumplir Todo el Diseño

1. **Estética coherente:** Pixel art 3D a resolución base `288×512` (ampliado en escritorio para la sala arcade), filtrado `NearestFilter`, post-proceso `PALETTE_SHADER` a **Endesga 32** con contornos por profundidad/normal, más DMD ámbar (`#feae34` / `#24180f` / `#0b0a12`).
2. **Rendimiento en celular (meta 60–120 fps dentro de Reddit):**
   - **Cero** creación/destrucción de geometrías, materiales o texturas por golpe (usar pools fijos e `InstancedMesh`).
   - **Nunca** agregar o quitar luces `THREE.Light` en runtime (obliga a recompilar shaders y da tirones).
   - Mantener el presupuesto de draw calls al mínimo (`window.__mallas` y `window.__stats` para medir antes/después).
3. **Ergonomía móvil (vertical angosto):** Para cargar el lanzador en táctil el jugador mantiene pulsada la **mitad derecha** (`juegoGemini.js:683`). Cualquier indicador importante debe ser legible **arriba de donde cae el pulgar** (en el DMD, en la parte media-alta del carril o en el tablero).
4. **Compatibilidad total con las 5 mesas diarias:** `nocturna`, `gemini`, `ciberciudad`, `espacio`, `templo`. Ningún efecto puede depender exclusivamente de una sola mesa.
5. **Reglas de código (`AGENTS.md` y `PLAN_MENU_V2.md`):**
   - Código nuevo en TypeScript/JS limpio con comentarios breves en inglés, sin casts `as X`, preferir `type` y exports con nombre.
   - Módulos de lógica pura (sin imports relativos) testeados con `node --test` y registrados en `tools/tsconfig.test.json`.
   - Textos visibles al jugador en **inglés** (`POWER`, `MAX!`, `SKILL SHOT`, `NEW RECORD!`).

### Paleta de Referencia (Endesga 32 usada en este diseño)

| Uso semántico | Color Endesga 32 | Hex |
|---|---|---|
| Contorno / sombra dura | Negro noche / Junta | `#0b0a12` / `#181425` |
| Carga baja (`0–35%`) | Verde brillante | `#63c74d` |
| Carga media (`36–70%`) / Puntos chicos | Amarillo oro / Ámbar | `#fee761` / `#feae34` |
| Carga alta (`71–99%`) / Puntos medianos | Naranja intenso | `#f77622` |
| Carga máxima (`100%`) / Alerta | Rojo / Magenta neón | `#e43b44` / `#ff0044` |
| Skill Shot / Premios grandes / Rieles | Cian eléctrico | `#2ce8f5` |
| Destello pico / Flash | Blanco puro | `#ffffff` |
| Texto secundario / Slings | Crema | `#ead4aa` |
| Fondo de paneles / LEDs apagados | Azul oscuro / Pizarra | `#262b44` / `#3a4466` |

---

## 2. Parte 1: Carga de la Bola al Inicio (Escala 0% – 100%)

El objetivo es que el jugador **vea, sienta y controle** la escala de `0%` a `100%` en cuanto la bola entra al carril, tanto si está mirando el marcador arriba como si está mirando la bola abajo a la derecha.

### 2.1 Lógica Pura del Lanzador (`src/client/pinball/lanzador.ts`)

Separar la lógica de carga de `juegoGemini.js` en un módulo puro testeable:

```ts
export type LaunchMode = 'clamp' | 'oscillate';
export type LaunchPhase = 'idle' | 'charging' | 'releasing' | 'in_play';
export type PowerZone = 'low' | 'mid' | 'high' | 'max' | 'skill';

export type SkillBand = { min: number; max: number }; // ej. { min: 0.72, max: 0.84 }

export type PlungerState = {
  phase: LaunchPhase;
  charge: number;       // 0..1 (potencia actual que se usara al soltar)
  dir: 1 | -1;          // usado solo en modo 'oscillate'
  releaseFrom: number;  // charge al momento de soltar (para animar el resorte)
  releaseT: number;     // 0..1 tiempo normalizado del disparo visual
  skillHit: boolean;    // true si se solto dentro de la banda dulce
};
```

#### Dos opciones de curva de carga (para decidir):
- **Modo `clamp` (Lineal con saturación — comportamiento actual mejorado):**
  - `charge = Math.min(1, charge + dt * 0.6)` → tarda **`1.67 s`** en ir de `0%` a `100%`.
  - Desde `charge >= 0.85`, se activa **tensión visual** (micro-vibración del émbolo y la bola).
  - Al `100%` se mantiene cargado (`MAX!`) hasta soltar. Muy cómodo para jugadores casuales en celular.
- **Modo `oscillate` (Péndulo `0% → 100% → 0%`):**
  - Sube a `0.75/s` hasta `1.0`, invierte `dir = -1` y baja hasta `0.05` (no a 0 muerto), repitiendo en ciclo.
  - Convierte el saque inicial en un mini-juego de timing si se combina con una zona **Skill Shot**.

#### Escala visual de `0%` a `100%` en 4 tramos + Skill Shot opcional:
- `percent = Math.round(charge * 100)` (entero exacto `0..100`).
- Función pura `powerZone(charge, skillBand)`:
  - Si `skillBand` está activo y `charge >= skillBand.min && charge <= skillBand.max` → `'skill'` (`#2ce8f5`).
  - `charge >= 0.995` → `'max'` (`#ff0044` / flash `#ffffff`).
  - `charge >= 0.71` → `'high'` (`#f77622`).
  - `charge >= 0.36` → `'mid'` (`#fee761` / `#feae34`).
  - Resto (`0..35%`) → `'low'` (`#63c74d`).
- **Animación de retroceso (`releasing`):** al soltar, `releaseFrom = charge`, `releaseT` avanza `0 → 1` en **`0.14 s`**. La posición visual del émbolo sigue una curva de disparo elástico:
  - `0..0.35`: dispara de `releaseFrom` hasta `-0.08` (ligero *overshoot* hacia arriba).
  - `0.35..1.0`: amortigua de `-0.08` a `0` (`easeOutQuad`).

---

### 2.2 Idea 1A — Medidor de Carga 0–100% en el DMD (`src/client/pinball/marcador.js`)

Esta es la capa más confiable en móvil porque el DMD (`128×32` puntos ámbar) está en la parte superior y **jamás queda tapado por el pulgar**.

#### Cambio previo indispensable en `marcador.js`
Agregar el glifo `"%"` al mapa `LETRA` (5×7 bits):
```js
"%": [25, 25, 2, 4, 8, 19, 19],
// ##..#
// ##..#
// ...#.
// ..#..
// .#...
// #..##
// #..##
```

#### Estados visuales del DMD mientras `estado.inLane === true` (y sin animación prioritaria ni `gameOver`)

1. **En espera (`inLane && !charging`):**
   - Mantiene el marcador normal (`BALL N` + puntuación) pero cada `2.5 s` alterna la línea superior (`y = 1`) con `HOLD TO LAUNCH` (o `HOLD RIGHT` en táctil) para guiar al jugador nuevo.
2. **Cargando (`inLane && charging`):**
   - Reemplaza temporalmente la pantalla normal del DMD con la **vista de potencia `0–100%`**:

```text
y=01..07   POWER  75%        (o "MAX POWER!" parpadeando a 10 Hz si >= 100%)
y=09..22  +-------------------------------------------------------------------+
          | #### #### #### #### #### #### #### #### #### #### .... .... ....  |
          | #### #### #### #### #### #### #### #### #### #### .... .... ....  |
          +-------------------------------------------------------------------+
y=25..31  0%             25             50             75            100%
```

#### Especificación exacta en coordenadas del DMD (`128×32` puntos):
- **Encabezado (`y = 1..7`, escala `k = 1`):**
  - Si `percent < 100`: `POWER ${String(percent).padStart(3, " ")}%` centrado (si está dentro de Skill Shot: `SKILL SHOT!`).
  - Si `percent === 100`: `MAX POWER!` parpadeando (visible cuando `Math.floor(ahora / 90) % 2 === 0`).
- **Marco de la barra (`x = 3..124`, `y = 10..21`):**
  - Borde rectangular de `1` punto de grosor (`ancho = 122`, `alto = 12`).
  - Adentro (`x = 5..122`, `y = 12..19`): **20 bloques verticales** de `5×8` puntos separados por `1` punto vacío (`20 * 6 - 1 = 119`, calza casi exacto en `118` si cada bloque mide `5×8` con paso `6`, iniciando en `x = 5` hasta `x = 123` y marco en `x = 3..125`).
  - Cada bloque representa exactamente **`5%`** (`bloque i` se enciende si `percent >= (i + 1) * 5`, y el bloque parcial activo puede parpadear suave o llenar columnas proporcionales de `1..5` para que se vea completamente fluido al `1%`!).
  - **Detalle fino de fluidez 1% a 1%:** Con `20` bloques de `5` columnas cada uno, tienes **`100` columnas útiles exactas** (`20 × 5 = 100`). Cada `1%` enciende **1 columna exacta** dentro de su bloque! Así el usuario percibe tanto los escalones de `5%` como el avance continuo de `0` a `100` sin saltos bruscos.
- **Marcas de escala abajo (`y = 23..30`):**
  - Ticks de `2 px` en `y = 23..24` en las posiciones correspondientes a `0%`, `25%`, `50%`, `75%`, `100%`.
  - Si se quiere minimalista y ultra legible a 5×7: mostrar solo `0` (izq), `50` (centro) y `100` (der) en `y = 25`, o solo 5 ticks y el porcentaje grande en el encabezado.
- **Si hay Skill Shot activo:** dibujar 2 pequeños indicadores triangulares (`v` de 3×2 puntos) encima del marco en `y = 8..9` delimitando el rango `[skillBand.min, skillBand.max]`.

---

### 2.3 Idea 1B — Lanzador 3D Animado + Tira de LEDs en el Carril (`src/client/pinball/plunger3d.js`)

Aprovecha las piezas reales que ya existen en los 5 modelos `.glb` **y** agrega una tira de LEDs diegética unificada que funciona igual en las 5 mesas.

#### Inventario verificado de nodos `Plunger*` en los 5 `.glb`

| Mesa | Mallas móviles (bajan al cargar) | Malla resorte (se comprime) | Mallas fijas / extra |
|---|---|---|---|
| `nocturna`, `ciberciudad`, `espacio`, `templo` (base AGY) | `Plunger_Plate` (`Z: 315..333`), `Plunger_Rod` (`Z: 324..445`), `Plunger_HandleKnob` (`Z: 438..458`) | `Plunger_Spring` (`Z: 331.1..382.9`, largo `51.8`) | En `nocturna` además existen `PlungerGauge_Tick_0..4` (`Y: 23.2..24`, `Z: 334..365`) |
| `gemini` (`mapa3d_v3.glb`) | `Plunger_RubberTip` (`Z: 316..330`), `Plunger_Rod` (`Z: 323..442`), `Plunger_Knob` (`Z: 434..458`) | `Plunger_Spring` (`Z: 337.1..374.9`, largo `37.8`) | `Plunger_Collar`, `Plunger_HousingPlate` (se quedan fijos) |

*(Nota: coordenadas ya en espacio Three.js tras `root.scale.setScalar(200)`, donde `+Z` es hacia abajo/jugador y `ball.position` en reposo está en `X ≈ 178..180`, `Z ≈ 308..310`.)*

#### Cómo implementarlo paso a paso:

1. **Liberar las mallas en `juntarFijas()` (`juegoGemini.js:518`):**
   - Cambiar el filtro de exclusión de:
     ```js
     if (/^(Pinball_|Flipper_)/.test(o.name) || animables.some((a) => o.name.startsWith(a))) continue;
     ```
     a:
     ```js
     if (/^(Pinball_|Flipper_|Plunger_|PlungerGauge_Tick_)/.test(o.name) || animables.some((a) => o.name.startsWith(a))) continue;
     ```
2. **Montaje del émbolo y resorte en `plunger3d.js`:**
   - **Piezas móviles (`Plunger_Plate`, `Plunger_RubberTip`, `Plunger_Rod`, `Plunger_HandleKnob`, `Plunger_Knob`):**
     - Guardar su posición original (`baseZ = mesh.position.z`, o mejor, moverlas a un `THREE.Group` `plungerHead` con geometrías en mundo igual que los flippers).
     - En cada cuadro: `plungerHead.position.z = offsetZ` donde `offsetZ = visualPull * MAX_PULL` (`MAX_PULL = 26` unidades Three ≈ la mitad del largo del resorte).
     - Si `charge >= 0.85` durante `charging`: sumar micro-vibración en `X`: `Math.sin(now * 0.085) * 0.9 * ((charge - 0.85) / 0.15)`.
   - **Compresión real del resorte (`Plunger_Spring`):**
     - Calcular el bounding box mundial del resorte al cargar (`box.min.z`, `box.max.z`, largo `L = box.max.z - box.min.z`).
     - Re-centrar su geometría con pivote en el extremo trasero fijo (`zAnchor = box.max.z`, donde apoya contra la placa del gabinete):
       ```js
       mesh.geometry = mesh.geometry.clone();
       mesh.geometry.applyMatrix4(mesh.matrixWorld);
       mesh.geometry.translate(0, 0, -zAnchor);
       // mover mesh al scene en (0, 0, zAnchor)
       ```
     - En cada cuadro, cuando el émbolo baja `offsetZ`, la escala en `Z` del resorte es:
       ```js
       const sz = Math.max(0.35, (L - offsetZ) / L);
       springMesh.scale.set(1, 1, sz);
       ```
     - **Resultado:** el resorte se comprime de forma mecánicamente exacta entre el émbolo que baja y la pared fija trasera, sin despegarse nunca ni atravesar el gabinete!
   - **Ticks 3D propios de `nocturna` (`PlungerGauge_Tick_0..4`):**
     - Si el modelo tiene estos 5 nodos, guardar sus materiales clonados y encender el tick `i` cuando `charge >= (i + 1) * 0.2`, tiñendo su `emissive` con el color de la rampa Endesga 32 (`#63c74d` → `#fee761` → `#feae34` → `#f77622` → `#ff0044`).
3. **Tira de 10 LEDs en el piso del carril derecho (funciona en las 5 mesas):**
   - Ubicación automática basada en `table.mesa`:
     - Centro X del carril: `laneX = (table.mesa.carrilX / K + 398) / 2 - 200` (≈ `180` en Three.js).
     - Desde justo arriba de la bola (`Z0 = inicioZ - 26 ≈ 282`) hacia arriba del carril, **10 segmentos** espaciados cada `24` unidades (`Z = 282, 258, 234, ..., 66`), cubriendo `216` unidades visibles en la mitad media-alta del carril (**completamente arriba del pulgar en móvil!**).
   - Geometría: `10` barras planas (o pares de barras en forma de chevron `^` de `2` cajitas inclinadas `±25°`) con `Y = 1.4` (a ras del piso del carril, sin chocar visualmente con la bola) y `MeshBasicMaterial` (o `toon` con `emissiveIntensity: 1`).
   - Comportamiento:
     - **En espera (`idle`, bola en carril):** una onda suave recorre los 10 LEDs de abajo hacia arriba cada `1.2 s` en ámbar apagado (`#3a4466` / `#feae34`) invitando visualmente a cargar.
     - **Cargando (`0% → 100%`):** cada segmento `i` (`0..9`) corresponde a `(i + 1) * 10%`:
       - Apagado: `#262b44` (discreto).
       - Encendido: adopta el color Endesga 32 de su escalón (`0..2` verde `#63c74d`, `3..6` amarillo/ámbar `#fee761`/`#feae34`, `7..8` naranja `#f77622`, `9` rojo/magenta `#ff0044`).
       - Al `100%`: los 10 segmentos pulsan entre su color/rojo y blanco `#ffffff` a `12 Hz`.
       - Si hay Skill Shot: los 2 segmentos correspondientes tienen un marco/borde o brillan en cian `#2ce8f5` cuando la carga cae ahí.
     - **En juego (`in_play`):** todos se apagan suavemente (`#262b44` u ocultos tras `0.3s`) para no distraer mientras juegas con las paletas.
4. **Respuesta visual de la bola al cargar:**
   - Mientras `table.inLane && charging`: no tocamos la física de `planck.js` (para no romper `sonda_lanzador.mjs`), sino que aplicamos solo un desplazamiento visual corto a `ball.position.z += visualPull * 8` (para que la bola "acompañe" ligeramente al émbolo hacia atrás) más la micro-vibración de `±0.5` unidades sobre `charge > 0.85`. Al soltar, el offset visual regresa a `0` en `0.06 s`.

---

### 2.4 Idea 1C — Medidor Pixel Art Flotante Anti-Pulgar (Overlay 2D opcional en `#fx`)

Si además del DMD y los LEDs del carril se quiere una lectura directa del porcentaje (`0%` a `100%`) pegada a la acción:

- **Posición exacta (nunca debajo del dedo):** en el tercio **medio-superior derecho** del área de la mesa, justo a la izquierda del divisor del carril (`x ≈ 240..274` en los `288` px lógicos de la mesa, `y ≈ 150..275` en los `512` px lógicos).
- **Diseño pixel art:**
  - Caja vertical de `26×118 px` lógicos con el mismo estilo de borde de `gameShell.ts`: contorno `#0b0a12` (`1 px`), marco metálico `#5a6988`/`#8b9bb4` (`1 px`), fondo `#181425`.
  - Adentro: **10 celdas** de `18×7 px` apiladas de abajo hacia arriba (`10%` cada una, con subdivisión interna por píxel para avance suave `0→100%`) + línea divisoria en `50%`.
  - Arriba de la caja: etiqueta numérica `74%` (o `MAX` en rojo/blanco al 100%) en fuente `5×7` con sombra `#0b0a12`.
- **Ciclo de vida:** solo visible cuando `inLane && (charging || releaseT < 1)`, con entrada/salida instantánea de `0.15 s` para no tapar nunca el playfield durante el juego.

### 2.5 Limpieza de `#hud`
Una vez activo el medidor visual (1A + 1B, con o sin 1C), retirar `· launch XX%` del texto monospace de `#hud` en `juegoGemini.js:788` (dejar `#hud` solo para telemetría/FPS de desarrollo).

---

## 3. Parte 2: Feedback Visual al Obtener Puntos

Para que anotar puntos se sienta "jugoso" (*juicy*) y claro sin saturar una pantalla de celular de `288×512`, se organiza en **4 capas jerárquicas**. Los premios chicos hacen feedback rápido y discreto; los premios grandes toman protagonismo.

### 3.1 Enriquecer `table.events` con Coordenadas Exactas (`src/client/pinball/fisicaGemini.js`)

Hoy `fisicaGemini.js` no manda dónde ocurrió cada golpe. El cambio es mínimo, retrocompatible y no afecta la simulación física (`sim_gemini.mjs` y `sonda_lanzador.mjs` siguen funcionando igual):

| Evento (`ev.kind`) | Coordenadas a agregar (`x, y, z` en px de física) | Notas |
|---|---|---|
| `bumper` | `x: ref.x, y: ref.y, z: 18 * K, nombre: ref.nombre` | Permite lanzar pop-up, chispas, onda y "pop" en el bumper exacto. |
| `sling` | `x: bp.x * PX, y: bp.y * PX, z: 12 * K` | Punto exacto del rebote en la goma. |
| `blanco` | Centro del polígono `ev.ref.puntos`, `z: 14 * K` | Precalcular `cx, cy` del blanco al leer la mesa en `mesaGemini/Nocturna/AGY.js`. |
| `kickout` | `x: this.mesa.kickout.x, y: this.mesa.kickout.y, z: 16 * K` | Boca del kickout. |
| `portal` | `x: p.x, y: p.y, z: 16 * K` | Entrada del elevador / metro. |
| `rail_in` | `x: r.def.boca.x, y: r.def.boca.y, z: 14 * K` | Boca de la rampa. |
| `rail_out` / `lock` | Posición final del riel `p = this.ballPos()` | Donde se cobra el premio. |
| `valla` | Punto medio de `(v.a + v.b) / 2`, `z: 12 * K` | Sobre la valla que salvó la bola. |

---

### 3.2 Capa 1 — Pop-ups de Puntos en Pixel Art (`src/client/pinball/overlay2d.ts`)

#### Decisión de arquitectura: `<canvas id="fx">` 2D sobre la mesa (en lugar de `THREE.Sprite`)
- **Por qué es mejor:**
  1. Los `THREE.Sprite` pasan por `PALETTE_SHADER` (el detector de bordes por profundidad les dibuja contornos gruesos falsos y la perspectiva los deforma en píxeles desiguales).
  2. Un `<canvas id="fx">` con resolución lógica **`288×512`** (colocado con el mismo `left, top, width, height` exacto de la mesa en `acomodar()`, `pointer-events: none`, `z-index: 2`, `image-rendering: pixelated`) garantiza **píxeles 100% nítidos 1:1** tanto en móvil como en escritorio con sala arcade.
  3. Reutiliza la fuente pixel existente (`LETRA` 5×7 y/o la fuente arcade de `menu/draw.ts`).

#### Proyección exacta 3D → 2D (Mesa lógica `288×512`)
Aunque en escritorio la cámara `cam` ensancha su frustum para mostrar la sala arcade alrededor de la mesa, la posición en píxeles lógicos de la mesa (`0..288`, `0..512`) siempre se obtiene proyectando `worldPos` con una copia de la cámara base de la mesa (o transformando el NDC de `cam` con `x0, y0` de `encuadrar()`):

```js
// Proyeccion directa a px logicos (0..LW, 0..LH) de la mesa:
projVec.copy(worldPos).project(camMesa); // camMesa mantiene siempre el frustum 288x512 de la mesa
const sx = (projVec.x * 0.5 + 0.5) * LW;
const sy = (0.5 - projVec.y * 0.5) * LH;
```
Usar `camMesa` (una cámara ligera sincronizada con la posición de `cam` pero siempre con el aspect `288/512` fijo) simplifica la proyección a 3 líneas y funciona **idéntico** en celular y escritorio.

#### Tabla de Jerarquía Visual de Pop-ups

| Tier | Eventos (puntos) | Texto | Color relleno (Endesga 32) | Contorno / Sombra | Escala | Duración | Movimiento |
|---|---|---|---|---|---|---|---|
| **0 — Micro** | `sling` (`+10`) | `+10` | Crema `#ead4aa` | `#0b0a12` | `k = 1` (5×7) | `0.42 s` | Sube `10 px`, desaparece sin parpadeo |
| **1 — Chico** | `bumper` (`+100`) | `+100` | Amarillo `#fee761` | Sombra `#a22633` + borde `#0b0a12` | `k = 1` (5×7) | `0.62 s` | Pop vertical rápido (`easeOutCubic`) sube `18 px`, parpadea últimos `0.15 s` |
| **2 — Mediano** | `blanco` (`+250`), `rielBajada` (`+500`), `kickout` (`+1,000`), `valla` (`SAVED!`) | `+250` / `+1,000` / `SAVED!` | Ámbar `#feae34` → Naranja `#f77622` (2 franjas) | `#0b0a12` | `k = 1.5` (o fuente arcade `15 px` a `0.75x`) | `0.85 s` | Rebote de escala `0.6→1.15→1.0` en `0.14 s`, sube `22 px` |
| **3 — Grande** | `domo` (`+1,500`), `rampa` (`+2,000`), `lock` (`+2,500`), `metro` (`+3,000`), `hotel` (`+5,000`), `balcon` (`+10,000`), `SKILL SHOT` | `+2,500` + sub-etiqueta opcional (`LOCK!`, `ROOFTOP!`) | Alterna Cian `#2ce8f5` / Oro `#fee761` / Blanco `#ffffff` cada `70 ms` | `#0b0a12` + destello cruzado `4 px` | `k = 2` (5×7) o fuente `titulo` `1x` | `1.15 s` | Pop grande `0.5→1.25→1.0`, sube `28 px`, destellos alrededor |

#### Reglas de legibilidad (evitar caos en pantalla):
- **Pool fijo de 20 pop-ups** (si se llena, recicla el más viejo).
- **Anti-solapamiento:** al crear un pop-up en `(sx, sy)`, si ya existe otro activo nacido hace `< 0.25 s` a distancia `< 20 px`, desplazar el nuevo `±14 px` en `X` (alternando izquierda/derecha) y `-10 px` en `Y`.
- **Clamping a bordes:** mantener `sx` dentro de `[margen, 288 - margen]` y `sy` dentro de `[16, 490]` para que ningún número se corte en los muros laterales.

---

### 3.3 Capa 2 — Efectos 3D en la Mesa (`src/client/pinball/efectos3d.js`)

Todos los objetos 3D de esta capa se pre-alocan **una sola vez al iniciar** (cero GC, draw calls mínimos) y pasan por el mismo render + `PALETTE_SHADER` para verse 100% pixel art nativo.

#### A) Chispas Pixeladas (`THREE.InstancedMesh` de 64 cubos — 1 solo draw call)
- **Geometría:** `new THREE.BoxGeometry(3.2, 3.2, 3.2)` con `new THREE.MeshBasicMaterial({ color: "#ffffff" })` + `setColorAt(i, color)` (el `PALETTE_SHADER` cuantiza cada chispa a Endesga 32 y le da contorno nítido).
- **Comportamiento por partícula:**
  - Posición `(x, y, z)`, velocidad `(vx, vy, vz)`, gravedad `g = -420` (eje `Y` de Three.js hacia abajo), vida `t / dur` (`0.22–0.42 s`).
  - Escala: `1.0` al inicio, baja en escalones `1.0 → 0.7 → 0.4 → 0` (sensación más retro que fade suave).
  - Partículas inactivas se ocultan con matriz de escala `0`.
- **Recetas por evento:**
  - `sling`: `4` chispas crema/amarillo (`#ead4aa`, `#fee761`).
  - `bumper`: `8` chispas radiales oro/naranja/blanco (`#fee761`, `#feae34`, `#ffffff`).
  - `blanco`: `10` chispas naranja/cian (`#f77622`, `#2ce8f5`).
  - `valla`: `12` chispas cian/blanco (`#2ce8f5`, `#ffffff`).
  - `lock` / `hotel` / `balcon` / `metro`: `20` chispas fuente hacia arriba (`#2ce8f5`, `#fee761`, `#ffffff`).
  - `launch` (al soltar lanzador): `4 + Math.round(charge * 12)` chispas detrás de la bola en el color de la zona de potencia (`powerZone`).

#### B) Anillos de Onda Expansiva en el Piso (Pool de 8 aros)
- **Geometría:** `8` mallas `new THREE.RingGeometry(0.76, 1.0, 16)` rotadas `-Math.PI / 2` en `X`, colocadas a altura `Y = 1.6` sobre la mesa.
- **Material:** `new THREE.MeshBasicMaterial({ color: "#fee761", side: THREE.DoubleSide })` (sin transparencia alpha que produzca grises raros en el shader de paleta; en su lugar, el grosor visual desaparece al final con parpadeo en los últimos `2` frames o encogiendo el anillo exterior).
- **Animación (`0.22 s`):**
  - Radio inicial = radio del bumper/blanco (`r0`), crece hasta `r0 * 2.2` con `easeOutCubic`.
  - Color según evento: `#fee761` en bumpers, `#2ce8f5` en portales/vallas/premios grandes, `#f77622` en blancos/kickout.

#### C) Rebote Físico ("Pop" de Escala) en Bumpers
- **Cómo hacerlo correctamente con los GLB existentes:**
  - En `juegoGemini.js`, cuando se cargan las mallas, agrupar las partes superiores de cada bumper (`CapBase`, `GlowRing`, `CapGem`, `CapDome`, `CenterPin`, `Medallion`) bajo un `THREE.Group` pivote centrado en `toV(bm.x, bm.y, 0)` (exactamente la misma técnica de `applyMatrix4` + `translate(-eje.x, 0, -eje.z)` que ya funciona perfecto en las `paletas` en `juegoGemini.js:449-466`).
  - Excluir esas mallas de `juntarFijas()` (ya casi todas tienen `o.userData.destella = true`; solo falta incluir `CapGem`, `CapDome`, `CenterPin`, `Medallion`).
- **Curva de animación al golpe (`bm.hit`):**
  - Añadir un timer `bm.pop` (`0.13 s`) al detectar un golpe nuevo.
  - Progreso `u = 1 - bm.pop / 0.13` (`0 → 1`):
    - `sXZ = 1 + 0.22 * Math.sin(u * Math.PI)` (se ensancha `22%` y regresa).
    - `sY = 1 - 0.12 * Math.sin(u * Math.PI)` (aplastamiento sutil *squash & stretch*).
    - Aplicar `pivot.scale.set(sXZ, sY, sXZ)`.

#### D) Estela (Trail) de la Bola a Alta Velocidad y en Rieles
- **Implementación liviana (en `#fx` 2D o 6 esferas en `InstancedMesh`):**
  - Guardar un anillo circular con las últimas `6` posiciones proyectadas `(sx, sy)` de la bola muestreadas cada `16 ms`.
  - Solo se dibuja cuando:
    - `table.modo === "riel"` → estela en **cian `#2ce8f5`** (refuerza la `luzRiel` que ya existe).
    - Velocidad en mesa `> 1,000 px/s` (recién lanzada o tras patada fuerte) → estela en **oro `#fee761`** o en el color del lanzamiento.
  - Se dibujan `4–6` círculos/cuadros pixelados decrecientes (`r = 4, 3, 2, 1 px`) con patrón de puntos (*dither*) para integrarse con el estilo retro.

---

### 3.4 Capa 3 — Racha Visual (`combo`) y Micro-Shake de Cámara (`src/client/pinball/efectos.ts`)

Módulo puro `efectos.ts` que procesa eventos y devuelve el estado visual frame a frame (100% testeable en Node):

#### Racha Visual (sin alterar todavía el balance de puntos)
- Cada evento que suma puntos (excepto `sling` solo, o contando `sling` como refresco de ventana sin subir nivel) reinicia un temporizador `comboTimer = 2.4 s` y suma `comboCount += 1`.
- Se calcula un nivel normalizado `heat = Math.min(1, Math.max(0, (comboCount - 2) / 8))` (`0` en golpes sueltos, `1` al encadenar `10+` golpes).
- **Efectos visuales de `heat`:**
  - En `tablero.js`: los focos pasan de velocidad `5 Hz` a `5 + heat * 12 Hz`; las antorchas crecen `+1 px` cuando `heat >= 0.5`; al llegar a `heat === 1` (`10+` golpes), los focos alternan oro/cian/blanco.
  - En `overlay2d.ts`: si `comboCount >= 3`, aparece un pequeño badge discreto en la esquina superior izquierda de la mesa (o junto al pop-up): `3 HIT`, `5 HIT`, `10 HIT!` en amarillo→naranja→cian que pulsa con cada nuevo golpe.
  - *(Extensible a futuro: si después Aldo quiere multiplicador real `x2/x3`, el contador ya está listo y probado.)*

#### Micro-Shake de Cámara Controlado
- Acumulador `trauma` en `[0, 1]`, decae a `-4.5 * dt` (se apaga por completo en `< 0.22 s`).
- Solo eventos con peso agregan trauma (nunca en cada bumper normal, para no cansar):
  - `launch` con `charge >= 0.75`: `+0.22`
  - `kickout` / `valla` / `rail_in`: `+0.25`
  - `lock` / `hotel` / `metro` / `balcon` / `SKILL SHOT`: `+0.55`
- Desplazamiento aplicado en `draw()` sobre la posición base de la cámara `(0, 980, 860)`:
  - `amp = trauma * trauma * 6` unidades Three (equivalente a `1–3 px` lógicos en `288×512`).
  - Usar seno de alta frecuencia con fase determinista (no `Math.random()` descontrolado) y devolver `cam.position` exactamente a `(0, 980, 860)` cuando `trauma === 0`.

---

### 3.5 Capa 4 — Mejoras en DMD (`marcador.js`) y Tablero (`tablero.js`) + Gancho a Récord/Rubí

1. **Barra de progreso hacia tu récord personal en el DMD (`marcador.js`):**
   - Leer `bestScore` al inicio desde `records.ts` (`readBest(browserStore())`).
   - En la pantalla `normal()` del DMD, si `bestScore > 0`:
     - Dibujar en la fila inferior (`y = 30..31`) una micro-barra de progreso de `120` puntos (`x = 4..123`) que muestra `Math.min(1, estado.score / bestScore)`.
     - En el instante en que `estado.score > bestScore` (una sola vez por partida): disparar una animación `mediano` en el DMD (`NEW RECORD!` + puntuación) y un evento visual `new_record` (que luego conectará directo con la animación `enojo` de **Rubí 3D** descrita en `Mascota/DISENO_RUBI_3D.md`!).
2. **Pulso al subir el marcador:**
   - Cuando llega un premio `>= 1000`, subrayar los dígitos grandes del puntaje en `y = 26` con un barrido rápido de puntos de izquierda a derecha mientras `this.mostrado` alcanza a `estado.score`.
3. **Focos del Tablero sincronizados con el Lanzador (`tablero.js`):**
   - Nuevo método `tablero.setCarga(activa, valor, max)`:
     - Mientras el jugador carga el lanzador (`activa === true`), los focos del borde superior e inferior de `tablero.js` dejan la persecución lenta y se **encienden simétricamente desde afuera hacia el centro** proporcionalmente a `valor` (`0%` = apagados, `50%` = mitad encendida, `100%` = todos encendidos parpadeando en blanco/oro).
     - Da sensación inmediata de máquina física conectada de arriba a abajo.

---

## 4. Arquitectura de Módulos y Flujo de Datos

```mermaid
flowchart LR
    IN["Input Teclado / Tactil"] --> LZ["lanzador.ts (puro)"]
    PHYS["fisicaGemini.js (events + x,y,z)"] --> FX["efectos.ts (puro: popups, racha, shake)"]
    LZ --> PHYS
    LZ --> DMD["marcador.js (DMD 0-100% + record)"]
    LZ --> TAB["tablero.js (focos de carga y calor)"]
    LZ --> PL3D["plunger3d.js (embolo, resorte, 10 LEDs)"]
    FX --> OV2D["overlay2d.ts (canvas #fx: popups, estela, barra opt)"]
    FX --> FX3D["efectos3d.js (chispas, anillos, pop bumpers, shake)"]
    FX --> DMD
    FX --> TAB
```

### Mapa de Archivos (Nuevos y Modificados)

| Archivo | Acción | Responsabilidad |
|---|---|---|
| `src/client/pinball/lanzador.ts` | **Crear** | Máquina de estados pura del lanzador (`idle/charging/releasing/in_play`), curva `clamp`/`oscillate`, `powerZone()`, `skillBand`, cálculo de compresión y rebote. Sin imports relativos. |
| `src/client/pinball/lanzador.test.ts` | **Crear** | Pruebas unitarias (`node --test`): carga 0→100%, saturación/oscilación, zonas de color, Skill Shot, rebote al soltar, estabilidad ante `dt` grande. |
| `src/client/pinball/efectos.ts` | **Crear** | Lógica pura de feedback: pool de pop-ups con anti-solapamiento, cálculo de racha (`comboCount`, `heat`), acumulador `trauma` para micro-shake, detección de `new_record`. Sin imports relativos. |
| `src/client/pinball/efectos.test.ts` | **Crear** | Pruebas unitarias (`node --test`): jerarquía de tiers, expiración de racha, decaimiento de trauma, anti-solapamiento de pop-ups, disparo único de `new_record`. |
| `src/client/pinball/plunger3d.js` | **Crear** | Control 3D de `Plunger_*` del GLB (émbolo + compresión real de `Plunger_Spring` + `PlungerGauge_Tick_*` en `nocturna`) y tira procedural de 10 LEDs en el carril para las 5 mesas. |
| `src/client/pinball/efectos3d.js` | **Crear** | Pool `InstancedMesh` de 64 chispas pixeladas, pool de 8 anillos de onda expansiva y animación de "pop" elástico en pivotes de bumpers. |
| `src/client/pinball/overlay2d.ts` | **Crear** | Dibujo en `<canvas id="fx">` (288×512): proyección 3D→2D, pop-ups pixel art por tier, estela de velocidad/riel, badge de racha y (opcional) barra vertical anti-pulgar. |
| `src/client/pinball/fisicaGemini.js` | **Modificar** | Agregar `{ x, y, z }` (y `nombre` en bumpers) a los objetos de `this.events`, más centro `(cx, cy)` en blancos. |
| `src/client/pinball/marcador.js` | **Modificar** | Agregar glifo `"%"` a `LETRA`, pantalla de carga 0–100% con 20 bloques (100 columnas), pulso al subir score y micro-barra hacia `bestScore`. |
| `src/client/pinball/tablero.js` | **Modificar** | Agregar `setCarga(activa, valor)` (focos simétricos) y `setCalor(heat)` (velocidad de persecución y flama de antorchas). |
| `src/client/pinball/juegoGemini.js` | **Modificar** | Integrar `lanzador.ts`, `plunger3d.js`, `efectos.ts`, `efectos3d.js`, `overlay2d.ts`; excluir `Plunger*` y partes de bumpers en `juntarFijas()`; sincronizar `#fx` en `acomodar()`; quitar `launch XX%` de `#hud`. |
| `src/client/game.html` y `game.css` | **Modificar** | Agregar `<canvas id="fx"></canvas>` con `pointer-events: none; z-index: 2; image-rendering: pixelated;`. |
| `tools/tsconfig.test.json` | **Modificar** | Incluir `lanzador.ts` y `efectos.ts` para `npm run test:types` y `npm run test:unit`. |

---

## 5. Plan de Implementación por Fases

Cada fase deja el juego compilando, probado y jugable para poder revisarlo en Safari / playtest de Reddit antes de pasar a la siguiente.

### Fase 1 — Escala 0–100% en DMD y Tablero (Base limpia y medible)
- [ ] Crear `src/client/pinball/lanzador.ts` y `lanzador.test.ts`; agregar a `tools/tsconfig.test.json`.
- [ ] Agregar el glifo `"%"` en `marcador.js` y la pantalla de carga `0–100%` (20 bloques = 100 columnas exactas, encabezado `POWER XX%` / `MAX POWER!`, y marca opcional de Skill Shot).
- [ ] Añadir `setCarga(activa, valor)` a `tablero.js` para prender los focos simétricamente con la carga.
- [ ] Conectar `lanzador.ts` en `juegoGemini.js` y retirar `· launch XX%` del texto monospace `#hud`.
- [ ] Verificar: `npm run test:unit && npm run test:types && npm run lint && npm run build`.

### Fase 2 — Lanzador 3D Animado + 10 LEDs en el Carril (Las 5 Mesas)
- [ ] Excluir `Plunger_*` y `PlungerGauge_Tick_*` de `juntarFijas()` en `juegoGemini.js`.
- [ ] Crear `src/client/pinball/plunger3d.js`:
  - Detectar y agrupar `Plunger_Plate`/`Plunger_RubberTip`, `Plunger_Rod`, `Plunger_HandleKnob`/`Plunger_Knob` para desplazamiento en `+Z`.
  - Re-centrar pivote de `Plunger_Spring` en su extremo fijo trasero (`box.max.z`) y comprimir con `scale.z`.
  - Animar `PlungerGauge_Tick_0..4` si existen (`nocturna`).
  - Construir la tira procedural de 10 LEDs en el piso del carril derecho usando `table.mesa.carrilX` e `inicio`.
  - Aplicar acompañamiento visual sutil y micro-vibración a la bola sobre `85%`.
- [ ] Probar visualmente en las **5 mesas** (`?mesa=nocturna`, `gemini`, `ciberciudad`, `espacio`, `templo`) verificando que ningún resorte o LED quede desplazado o traspasando un muro.

### Fase 3 — Coordenadas en Eventos + Pop-ups Pixel Art en `#fx`
- [ ] Enriquecer `table.events` en `fisicaGemini.js` con `{ x, y, z }` y precalcular `(cx, cy)` en los lectores de mesa (`mesaGemini.js`, `mesaNocturna.js`, `mesaAGY.js`).
- [ ] Crear `src/client/pinball/efectos.ts` y `efectos.test.ts` (pool de pop-ups, anti-solapamiento, tiers, racha, trauma, `new_record`).
- [ ] Añadir `<canvas id="fx">` en `game.html` / `game.css` y alinearlo en `acomodar()` de `juegoGemini.js` (mismas coordenadas exactas de la mesa, tanto en móvil como en escritorio con sala arcade).
- [ ] Crear `src/client/pinball/overlay2d.ts` con proyección `camMesa`, dibujo de los 4 tiers de pop-ups, estela de velocidad/riel y (si se elige) la barra vertical anti-pulgar.
- [ ] Probar desde consola con `window.__efecto({ kind: "bumper", puntos: 100, x: 250, y: 300 })` y `window.__efecto({ kind: "lock", puntos: 2500, x: 355, y: 490 })`.

### Fase 4 — Efectos 3D de Impacto (Chispas, Ondas, Pop de Bumpers y Micro-Shake)
- [ ] Crear `src/client/pinball/efectos3d.js`:
  - `InstancedMesh` fijo de `64` chispas pixeladas.
  - Pool fijo de `8` anillos de onda expansiva en el piso.
  - Pivotes centrados para los bumpers (excluir `CapGem`/`CapDome`/`CenterPin`/`Medallion` de `juntarFijas()`) y curva *squash & stretch* al golpe.
- [ ] Conectar chispas al soltar el lanzador (proporcional a `charge`) y micro-shake con `trauma` en `juegoGemini.js`.
- [ ] Medir `window.__mallas` y `window.__stats` (FPS promedio y `worstMs`) en Safari y en celular vía `npm run dev` (telemetría).

### Fase 5 — Racha Visual, Barra de Récord y Skill Shot (Opcional)
- [ ] Conectar `heat` de `efectos.ts` con `tablero.setCalor(heat)` y badge de racha (`3 HIT`, `5 HIT`...) en `overlay2d.ts`.
- [ ] Añadir micro-barra hacia `bestScore` y alerta `NEW RECORD!` en `marcador.js` (lista para disparar la animación `enojo` de Rubí 3D).
- [ ] *(Si se aprueba Skill Shot):* correr `node herramientas/sonda_lanzador.mjs` en las 5 mesas para calibrar una banda dulce real por mesa (ej. `70–84%`), mostrarla en cian en el DMD/LEDs y otorgar `SKILL SHOT +1,500` cuando el primer impacto o saque cae en la banda.

---

## 6. Checklist de Pruebas y Criterios de Éxito

- **Pruebas automatizadas:**
  - `npm run test:unit` (incluye `lanzador.test.ts` y `efectos.test.ts`).
  - `npm run test:types` y `npm run lint` sin errores ni advertencias.
  - `npm run build` y `npm run build:itch` exitosos.
  - `node herramientas/sim_gemini.mjs 200 nocturna` y `node herramientas/sonda_lanzador.mjs nocturna` sin regresiones en física.
- **Pruebas visuales y de ergonomía:**
  - **Celular (vista vertical angosta):** al mantener el pulgar derecho cargando, se lee claramente el porcentaje `0–100%` en el DMD y los LEDs altos del carril sin obstrucción.
  - **Escritorio (sala arcade ancha):** `#fx` queda alineado exactamente sobre la mesa (no desplazado hacia la esquina de la ventana) y los pop-ups nacen sobre cada bumper/blanco.
  - **Las 5 mesas:** émbolo, resorte, LEDs y pop de bumpers se ven alineados en `nocturna`, `gemini`, `ciberciudad`, `espacio` y `templo`.
  - **Rendimiento:** mantener 60–120 fps estables sin picos de `worstMs` al disparar múltiples bumpers seguidos o lanzar al 100%.

---

## 7. Decisiones Abiertas para Aldo (Antes de Empezar a Programar)

Marca o dime qué prefieres en cada punto y arrancamos directo con la Fase 1:

1. **Indicador de carga `0–100%`:**
   - [ ] **DMD + Carril 3D (émbolo/resorte + 10 LEDs)** *(recomendado: limpio, 100% máquina de pinball, cero obstrucción en móvil)*
   - [ ] **DMD + Carril 3D + Barra vertical flotante en `#fx`** *(máxima redundancia visual cerca de la bola)*
   - [ ] Solo DMD / Solo barra flotante
2. **Comportamiento al llegar a `100%`:**
   - [ ] **`clamp`**: sube lineal `0 → 100%` y se queda vibrando en `MAX!` hasta soltar *(más accesible)*
   - [ ] **`oscillate`**: rebota `0 → 100% → 0%` como barra de tiro *(más retador)*
3. **Skill Shot (banda dulce en cian dentro del `0–100%`):**
   - [ ] Sí, incluirlo en este plan (Fase 5)
   - [ ] Dejarlo para después (primero solo escala limpia `0–100%`)
4. **Micro-shake de cámara en premios medianos/grandes:**
   - [ ] Sí, sutil (`1–3 px` solo en premios grandes y lanzamiento fuerte)
   - [ ] No, cámara 100% fija
5. **Racha de golpes:**
   - [ ] Solo visual por ahora (focos, antorchas, badge `HIT`)
   - [ ] También sumar multiplicador de puntos (`x2`, `x3`...) en `fisicaGemini.js`
