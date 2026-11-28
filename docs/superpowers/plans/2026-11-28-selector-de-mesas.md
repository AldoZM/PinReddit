# Selector de mesas (Daily o juego libre) — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** que PLAY abra una pantalla para escoger entre el Daily (mesa del post, récord del día) y el juego libre en cualquiera de las mesas (récord por mesa, con imagen), y que el juego abra la mesa elegida y guarde el récord en el modo correcto.

**Architecture:** un módulo puro `menu/play.ts` guarda la elección del jugador en el navegador y decide qué mesa abre el juego; `menu/records.ts` pasa a guardar el récord del Daily por post y el del juego libre por mesa; `splash.ts` dibuja la pantalla `'play'`; `juegoGemini.js` lee la elección (una sola vez) y guarda el récord según el modo. Los nombres de las mesas se comparten desde `shared/tables.ts`.

**Tech Stack:** TypeScript (canvas 2D) en el menú, three.js en el juego, Vite, `node --test` con `--experimental-strip-types`, Python 3 + Pillow 11 para las miniaturas.

**Spec:** `docs/superpowers/specs/2026-11-28-selector-de-mesas-design.md`

## Global Constraints

- Todo dentro de `pindungeon-daily/` (las rutas de abajo son relativas a esa carpeta salvo que digan otra cosa), rama `prueba-tecnica`.
- Textos para el jugador en inglés: `TODAY:`, `TODAY'S BEST`, `PLAY TO SET TODAY'S BEST`, `FREE PLAY`, `BEST`, `NO SCORE YET`, `GO`, `BACK`.
- Nombres de mesa: `nocturna` → `NIGHT CITY`, `gemini` → `CRYPT TABLE`, `ciberciudad` → `NEON CITY`, `espacio` → `SPACE STATION`, `templo` → `JUNGLE TEMPLE`.
- Récord del Daily por post (`pdd_best:<postId>`, fuera de Reddit `pdd_best:<YYYY-MM-DD UTC>`); récord libre por mesa (`pdd_best_mesa:<mesa>`); el viejo `pdd_best` se ignora. Solo el récord del día se publica.
- La elección (`pdd_jugar`) vale para una sola apertura del juego: el juego la lee y la regresa a Daily.
- Almacenamiento bloqueado o con basura → Daily, sin errores.
- TypeScript: `type` en vez de `interface`, exports con nombre, nunca casts `as X`. Los módulos que corre `node --test` solo importan tipos (`import type`) de otros archivos.
- `requestExpandedMode` solo dentro del manejador del clic.
- Commits en español, autor Zetinaa3, **sin** `Co-Authored-By` ni firmas de IA.
- Probar en local: `npm run build` y `python3 -m http.server 4180 --directory dist/client`; `open -a Safari "http://localhost:4180/splash.html"` y `.../game.html`.

## Mapa de archivos

| Archivo | Acción | Qué hace |
|---|---|---|
| `src/shared/tables.ts` | Modificar | `TABLE_NAMES` |
| `src/client/menu/play.ts` | Crear | Guardar/leer la elección y `pickTable` |
| `src/client/menu/play.test.ts` | Crear | Pruebas de `play.ts` y `TABLE_NAMES` |
| `src/client/menu/records.ts` | Modificar | Récord por post y por mesa |
| `src/client/menu/records.test.ts` | Modificar | Pruebas nuevas de récords |
| `tools/tsconfig.test.json` | Modificar | Incluir `play.ts` |
| `src/client/pinball/juegoGemini.js` | Modificar | Elegir mesa con `pickTable`, modo, récord, aviso, `?foto=1` |
| `herramientas/miniaturas.py` | Crear | Tomas 288×512 → 36×64 en Endesga 32 |
| `public/assets/mesas/*.png` | Crear | 5 miniaturas |
| `src/client/menu/nav.ts`, `nav.test.ts` | Modificar | Pantalla `'play'` |
| `src/client/splash.ts` | Modificar | Pantalla `'play'`, PLAY, récord del día en título y RECORD |
| `BITACORA.md` (raíz del repo) | Modificar | Sesión |

---

### Task 1: Nombres de mesa y módulo de elección

**Files:**
- Modify: `src/shared/tables.ts`
- Create: `src/client/menu/play.ts`
- Create: `src/client/menu/play.test.ts`
- Modify: `tools/tsconfig.test.json`

**Interfaces:**
- Produces:
  - `TABLE_NAMES: Record<TableId, string>` en `shared/tables.ts`.
  - En `menu/play.ts`: `type PlayChoice = { mode: 'daily' } | { mode: 'free'; table: TableId }`, `type PlayMode = 'daily' | 'free'`, `type Pick = { table: TableId; mode: PlayMode }`, `savePlayChoice(store: KeyStore | null, choice: PlayChoice): void`, `readPlayChoice(store: KeyStore | null, available: readonly TableId[]): PlayChoice`, `pickTable(o: { query: string | null; choice: PlayChoice; postTable: string | null; dayTable: TableId; available: readonly TableId[] }): Pick`.

- [ ] **Step 1: Escribir las pruebas que fallan**

Crear `src/client/menu/play.test.ts`:

```ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pickTable, readPlayChoice, savePlayChoice } from './play.ts';
import { TABLES, TABLE_NAMES } from '../../shared/tables.ts';

const memory = () => {
  const m = new Map<string, string>();
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) };
};
const broken = {
  getItem: (): string | null => {
    throw new Error('blocked');
  },
  setItem: (): void => {
    throw new Error('blocked');
  },
};
const ALL = TABLES;
const SIN_GEMINI = TABLES.filter((t) => t !== 'gemini');

void test('every table has its display name', () => {
  assert.deepEqual(TABLE_NAMES, {
    gemini: 'CRYPT TABLE',
    ciberciudad: 'NEON CITY',
    espacio: 'SPACE STATION',
    templo: 'JUNGLE TEMPLE',
    nocturna: 'NIGHT CITY',
  });
});

void test('a saved free choice reads back', () => {
  const s = memory();
  savePlayChoice(s, { mode: 'free', table: 'templo' });
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'free', table: 'templo' });
  savePlayChoice(s, { mode: 'daily' });
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
});

void test('nothing saved, garbage, unknown or unavailable table, or blocked storage read as daily', () => {
  assert.deepEqual(readPlayChoice(memory(), ALL), { mode: 'daily' });
  const s = memory();
  s.setItem('pdd_jugar', 'junk');
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
  s.setItem('pdd_jugar', 'free:luna');
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
  s.setItem('pdd_jugar', 'free:gemini');
  assert.deepEqual(readPlayChoice(s, SIN_GEMINI), { mode: 'daily' });
  assert.deepEqual(readPlayChoice(broken, ALL), { mode: 'daily' });
  assert.deepEqual(readPlayChoice(null, ALL), { mode: 'daily' });
  savePlayChoice(broken, { mode: 'daily' }); // does not throw
});

const base: Parameters<typeof pickTable>[0] = { query: null, choice: { mode: 'daily' }, postTable: null, dayTable: 'espacio', available: ALL };

void test('pickTable: ?mesa= wins and counts as free play', () => {
  assert.deepEqual(pickTable({ ...base, query: 'templo', postTable: 'nocturna' }), { table: 'templo', mode: 'free' });
});

void test('pickTable: a free choice beats the post table', () => {
  assert.deepEqual(pickTable({ ...base, choice: { mode: 'free', table: 'gemini' }, postTable: 'nocturna' }), { table: 'gemini', mode: 'free' });
});

void test('pickTable: daily uses the post table, then the table of the day', () => {
  assert.deepEqual(pickTable({ ...base, postTable: 'nocturna' }), { table: 'nocturna', mode: 'daily' });
  assert.deepEqual(pickTable(base), { table: 'espacio', mode: 'daily' });
});

void test('pickTable skips tables this build does not have', () => {
  const sin = { ...base, available: SIN_GEMINI };
  assert.deepEqual(pickTable({ ...sin, query: 'gemini' }), { table: 'espacio', mode: 'daily' });
  assert.deepEqual(pickTable({ ...sin, dayTable: 'gemini' }), { table: 'ciberciudad', mode: 'daily' });
  assert.deepEqual(pickTable({ ...sin, query: 'xyz', postTable: 'xyz' }), { table: 'espacio', mode: 'daily' });
});
```

En `tools/tsconfig.test.json`, dentro de `"include"`, después de `"../src/client/menu/font.ts",`:

```json
    "../src/client/menu/play.ts",
```

- [ ] **Step 2: Correrlas y ver que fallan**

Run: `node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/menu/play.test.ts`
Expected: FAIL con `Cannot find module ... play.ts`.

- [ ] **Step 3: Implementar**

En `src/shared/tables.ts`, después de `export type TableId = (typeof TABLES)[number];`:

```ts

// names shown to the player (menu and score display)
export const TABLE_NAMES: Record<TableId, string> = {
  gemini: 'CRYPT TABLE',
  ciberciudad: 'NEON CITY',
  espacio: 'SPACE STATION',
  templo: 'JUNGLE TEMPLE',
  nocturna: 'NIGHT CITY',
};
```

Crear `src/client/menu/play.ts`:

```ts
// What PLAY opens: the daily table or free play on a table the player picked. The menu saves the choice
// right before opening the game and the game reads it once (pure, tested with node --test).
import type { TableId } from '../../shared/tables';
import type { KeyStore } from './records';

export type PlayMode = 'daily' | 'free';
export type PlayChoice = { mode: 'daily' } | { mode: 'free'; table: TableId };
export type Pick = { table: TableId; mode: PlayMode };

const KEY = 'pdd_jugar';
const DAILY: PlayChoice = { mode: 'daily' };

const find = (available: readonly TableId[], x: unknown): TableId | null => available.find((t) => t === x) ?? null;

export function savePlayChoice(store: KeyStore | null, choice: PlayChoice): void {
  try {
    store?.setItem(KEY, choice.mode === 'free' ? `free:${choice.table}` : 'daily');
  } catch {
    // no storage: the game opens the daily table
  }
}

export function readPlayChoice(store: KeyStore | null, available: readonly TableId[]): PlayChoice {
  let v: string | null = null;
  try {
    v = store ? store.getItem(KEY) : null;
  } catch {
    return DAILY;
  }
  if (!v?.startsWith('free:')) return DAILY;
  const t = find(available, v.slice(5));
  return t ? { mode: 'free', table: t } : DAILY;
}

// ?mesa= (testing, free) > free choice > the post's table (daily) > the table of the day (daily)
export function pickTable(o: {
  query: string | null;
  choice: PlayChoice;
  postTable: string | null;
  dayTable: TableId;
  available: readonly TableId[];
}): Pick {
  const q = find(o.available, o.query);
  if (q) return { table: q, mode: 'free' };
  if (o.choice.mode === 'free') {
    const c = find(o.available, o.choice.table);
    if (c) return { table: c, mode: 'free' };
  }
  const p = find(o.available, o.postTable);
  if (p) return { table: p, mode: 'daily' };
  return { table: find(o.available, o.dayTable) ?? o.available[0] ?? o.dayTable, mode: 'daily' };
}
```

- [ ] **Step 4: Correr las verificaciones**

Run: `npm run test:unit && npm run test:types && npm run lint`
Expected: todo pasa (68 pruebas de antes + 7 nuevas).

- [ ] **Step 5: Commit**

```bash
git add pindungeon-daily/src/shared/tables.ts pindungeon-daily/src/client/menu/play.ts pindungeon-daily/src/client/menu/play.test.ts pindungeon-daily/tools/tsconfig.test.json
git commit -m "Menu: nombres de mesa compartidos y modulo de eleccion (Daily o juego libre) con pruebas"
```

---

### Task 2: Récords por día y por mesa

**Files:**
- Modify: `src/client/menu/records.ts`
- Modify: `src/client/menu/records.test.ts`

**Interfaces:**
- Consumes: `type TableId` de `shared/tables.ts`.
- Produces: `type Where = { mode: 'daily'; key: string } | { mode: 'free'; table: TableId }`, `dailyKey(postId: string | null, nowMs: number): string`, `readDailyBest(store, key: string): number`, `readTableBest(store, table: TableId): number`, `readRecords(store, key: string): Records` (`best` = récord del día), `recordGame(store, score: number, where: Where): Records & { newBest: boolean }`. `readChosenBall`, `saveChosenBall`, `readShared`, `saveShared`, `browserStore` no cambian.

- [ ] **Step 1: Reescribir las pruebas**

Reemplazar todo `src/client/menu/records.test.ts` por:

```ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  dailyKey,
  readDailyBest,
  readTableBest,
  readRecords,
  recordGame,
  readChosenBall,
  saveChosenBall,
  readShared,
  saveShared,
} from './records.ts';
import type { Where } from './records.ts';

const memory = () => {
  const m = new Map<string, string>();
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) };
};
const broken = {
  getItem: (): string | null => {
    throw new Error('blocked');
  },
  setItem: (): void => {
    throw new Error('blocked');
  },
};
const HOY: Where = { mode: 'daily', key: 't3_hoy' };

void test('dailyKey is the post, or the UTC date outside Reddit', () => {
  assert.equal(dailyKey('t3_abc', 0), 't3_abc');
  assert.equal(dailyKey(null, Date.UTC(2026, 10, 28, 23, 59)), '2026-11-28');
});

void test('records start at zero', () => {
  assert.deepEqual(readRecords(memory(), 't3_hoy'), { best: 0, last: 0, games: 0 });
});

void test('a daily game keeps the best of that post, the last and counts games', () => {
  const s = memory();
  assert.deepEqual(recordGame(s, 1200, HOY), { best: 1200, last: 1200, games: 1, newBest: true });
  assert.deepEqual(recordGame(s, 800, HOY), { best: 1200, last: 800, games: 2, newBest: false });
  assert.deepEqual(readRecords(s, 't3_hoy'), { best: 1200, last: 800, games: 2 });
});

void test("each post starts its own daily best", () => {
  const s = memory();
  recordGame(s, 5000, { mode: 'daily', key: 't3_lunes' });
  assert.equal(readDailyBest(s, 't3_martes'), 0);
  assert.equal(readRecords(s, 't3_martes').best, 0);
});

void test('free play keeps a best per table and never touches the daily best', () => {
  const s = memory();
  assert.deepEqual(recordGame(s, 9000, { mode: 'free', table: 'templo' }), { best: 9000, last: 9000, games: 1, newBest: true });
  recordGame(s, 300, { mode: 'free', table: 'espacio' });
  assert.equal(readTableBest(s, 'templo'), 9000);
  assert.equal(readTableBest(s, 'espacio'), 300);
  assert.equal(readTableBest(s, 'nocturna'), 0);
  assert.equal(readDailyBest(s, 't3_hoy'), 0);
  assert.equal(readRecords(s, 't3_hoy').games, 2);
});

void test('the old global best is ignored', () => {
  const s = memory();
  s.setItem('pdd_best', '99999');
  assert.equal(readRecords(s, 't3_hoy').best, 0);
});

void test('a zero score is not a new best', () => {
  assert.equal(recordGame(memory(), 0, HOY).newBest, false);
});

void test('garbage in storage reads as zero', () => {
  const s = memory();
  s.setItem('pdd_best:t3_hoy', 'abc');
  s.setItem('pdd_best_mesa:templo', '-3');
  s.setItem('pdd_games', '-4');
  assert.deepEqual(readRecords(s, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(readTableBest(s, 'templo'), 0);
});

void test('blocked or missing storage never throws', () => {
  assert.deepEqual(readRecords(broken, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(recordGame(broken, 500, HOY).best, 500);
  assert.equal(recordGame(broken, 500, { mode: 'free', table: 'templo' }).best, 500);
  assert.deepEqual(readRecords(null, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(readTableBest(null, 'templo'), 0);
  assert.equal(readChosenBall(broken), null);
  saveChosenBall(broken, 'acero');
});

void test('the chosen ball uses the key the game reads', () => {
  const s = memory();
  saveChosenBall(s, 'ocho');
  assert.equal(s.getItem('pdd_bola'), 'ocho');
  assert.equal(readChosenBall(s), 'ocho');
});

void test('the shared score is kept per post and garbage reads as 0', () => {
  const m = memory();
  assert.equal(readShared(m, 't3_a'), 0);
  saveShared(m, 't3_a', 48250);
  assert.equal(readShared(m, 't3_a'), 48250);
  // sharing on Monday's post does not mark Tuesday's
  assert.equal(readShared(m, 't3_b'), 0);
  m.setItem('pdd_shared:t3_a', 'junk');
  assert.equal(readShared(m, 't3_a'), 0);
  assert.equal(readShared(broken, 't3_a'), 0);
});
```

- [ ] **Step 2: Correrlas y ver que fallan**

Run: `node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/menu/records.test.ts`
Expected: FAIL (`dailyKey` no existe / `readRecords` devuelve el récord viejo).

- [ ] **Step 3: Implementar**

En `src/client/menu/records.ts`:

Reemplazar el comentario de la primera línea y agregar el import de tipo:

```ts
// Player records and chosen ball, kept in the browser (localStorage) until the server keeps them.
// The daily best is kept per post (one table per day) and free play keeps a best per table; only the
// daily best is shared. Every access is guarded: storage can be missing or blocked inside Reddit's web view.
import type { TableId } from '../../shared/tables';
```

Reemplazar `export type Records ...` y `const KEYS ...` por:

```ts
export type KeyStore = { getItem(key: string): string | null; setItem(key: string, value: string): void };
export type Records = { best: number; last: number; games: number };
// where a finished game counts: the daily table of a post (or of a UTC day outside Reddit), or free play
export type Where = { mode: 'daily'; key: string } | { mode: 'free'; table: TableId };

const KEYS = {
  daily: 'pdd_best:',
  table: 'pdd_best_mesa:',
  last: 'pdd_last',
  games: 'pdd_games',
  ball: 'pdd_bola',
  shared: 'pdd_shared:',
} as const;
```

(La línea `export type KeyStore` ya existe: dejar una sola.)

Reemplazar `readRecords` y `recordGame` por:

```ts
export const dailyKey = (postId: string | null, nowMs: number): string => postId ?? new Date(nowMs).toISOString().slice(0, 10);

export const readDailyBest = (store: KeyStore | null, key: string) => count(read(store, KEYS.daily + key));
export const readTableBest = (store: KeyStore | null, table: TableId) => count(read(store, KEYS.table + table));

// best = today's best (the one RECORD shows and SHARE MY BEST posts); last and games count every mode
export function readRecords(store: KeyStore | null, key: string): Records {
  return { best: readDailyBest(store, key), last: count(read(store, KEYS.last)), games: count(read(store, KEYS.games)) };
}

export function recordGame(store: KeyStore | null, score: number, where: Where): Records & { newBest: boolean } {
  const k = where.mode === 'daily' ? KEYS.daily + where.key : KEYS.table + where.table;
  const before = count(read(store, k));
  const last = count(String(score));
  const newBest = last > before;
  const best = newBest ? last : before;
  const games = count(read(store, KEYS.games)) + 1;
  write(store, k, String(best));
  write(store, KEYS.last, String(last));
  write(store, KEYS.games, String(games));
  return { best, last, games, newBest };
}
```

- [ ] **Step 4: Correr las pruebas**

Run: `node --experimental-strip-types --no-warnings=ExperimentalWarning --test src/client/menu/records.test.ts`
Expected: PASS.

Run: `npm run test:types`
Expected: FAIL solo en `splash.ts` (`readRecords` pide la clave). Se arregla en Task 5; `juegoGemini.js` no lo revisa `tsc`. No hacer commit de esta tarea sola: se sigue con Task 3 y se hace commit de Tasks 2 y 3 juntas al final de Task 3, y `splash.ts` se arregla con el cambio mínimo del Step 1 de Task 3.

---

### Task 3: El juego abre la mesa elegida y guarda el récord según el modo

**Files:**
- Modify: `src/client/splash.ts` (solo las llamadas a `readRecords`, para que compile)
- Modify: `src/client/pinball/juegoGemini.js` (imports `:21-23`, `MESAS` `:28-52`, `leerMesaElegida`/`MESA` `:66-78`, aviso `:101`, `game_over` `:743-745`)

**Interfaces:**
- Consumes: Task 1 (`pickTable`, `readPlayChoice`, `savePlayChoice`, `TABLE_NAMES`), Task 2 (`dailyKey`, `recordGame`, `readRecords`).
- Produces: en `juegoGemini.js` las constantes `MESA` (id de la mesa abierta), `MODO` (`"daily" | "free"`), `POST_ID`, `ALMACEN`.

- [ ] **Step 1: Arreglar `splash.ts` para que compile**

En `splash.ts`, cambiar el import de records:

```ts
import { browserStore, dailyKey, readChosenBall, readRecords, readShared, saveChosenBall, saveShared } from './menu/records';
```

Después de `const POST = context?.postId ?? null;`:

```ts
// today's daily best lives under this post (or today's UTC date outside Reddit)
const DAY_KEY = dailyKey(POST, Date.now());
```

Reemplazar las tres llamadas `readRecords(store)` por `readRecords(store, DAY_KEY)` (líneas 36, 220 y 245).

Run: `npm run test:types`
Expected: PASS.

- [ ] **Step 2: Cambiar cómo el juego escoge la mesa**

En `juegoGemini.js`, reemplazar las líneas 22-23:

```js
import { isTable } from "../../shared/tables.ts";
import { browserStore, recordGame } from "../menu/records.ts";
```

por:

```js
import { TABLES, TABLE_NAMES, isTable, tableOfDay } from "../../shared/tables.ts";
import { browserStore, dailyKey, recordGame } from "../menu/records.ts";
import { pickTable, readPlayChoice, savePlayChoice } from "../menu/play.ts";
```

En `MESAS`, cambiar cada `nombre: "..."` por el de la lista compartida:

```js
  nocturna: { datos: datosNocturna, glb: "assets/mapa_05_nocturna.glb", leer: leerMesaNocturna, nombre: TABLE_NAMES.nocturna },
  gemini: { datos: datosGemini, glb: "assets/mapa3d_v3.glb", nombre: TABLE_NAMES.gemini },
```

y en `ciberciudad`, `espacio`, `templo`: `nombre: TABLE_NAMES.ciberciudad`, `nombre: TABLE_NAMES.espacio`, `nombre: TABLE_NAMES.templo`.

Reemplazar la función `leerMesaElegida()` completa y `const MESA = leerMesaElegida();` (líneas 66-78) por:

```js
const POST_ID = (() => {
  try {
    return context.postId ?? null;
  } catch {
    return null; // itch.io build or local file: no Devvit host
  }
})();
const ALMACEN = browserStore();
const DISPONIBLES = TABLES.filter((t) => MESAS[t]);
// what the menu's PLAY screen chose: the daily table or free play on one table (?mesa= for testing)
const ELEGIDA = pickTable({
  query: new URLSearchParams(location.search).get("mesa"),
  choice: readPlayChoice(ALMACEN, DISPONIBLES),
  postTable: MESA_DEL_POST,
  dayTable: tableOfDay(Date.now()),
  available: DISPONIBLES,
});
savePlayChoice(ALMACEN, { mode: "daily" }); // the choice is for this opening only
const MESA = ELEGIDA.table;
const MODO = ELEGIDA.mode;
```

Reemplazar el aviso inicial (línea 101):

```js
marcador.avisar(MESAS[MESA].nombre, 2.5);
```

por:

```js
marcador.avisar(MODO === "free" ? "FREE PLAY" : MESAS[MESA].nombre, 2.5);
```

En `efecto(ev)`, reemplazar:

```js
      recordGame(browserStore(), ev.score); // the menu's RECORD screen reads it
```

por:

```js
      // daily games count for this post's best (the one that can be shared); free play for this table's
      recordGame(ALMACEN, ev.score, MODO === "daily" ? { mode: "daily", key: dailyKey(POST_ID, Date.now()) } : { mode: "free", table: MESA });
```

`cambiarMesa()` se queda igual: pone `?mesa=` en la URL, que `pickTable` toma como juego libre.

- [ ] **Step 3: Verificaciones automáticas**

Run: `npm run test:unit && npm run test:types && npm run lint && npm run build && npm run build:itch`
Expected: todo pasa.

- [ ] **Step 4: Probar en Safari**

```bash
(python3 -m http.server 4180 --directory dist/client >/dev/null 2>&1 &) && open -a Safari "http://localhost:4180/game.html"
```

- Sin elección guardada abre la mesa del día (`tableOfDay`) y el DMD dice su nombre.
- En la consola: `localStorage.setItem("pdd_jugar", "free:templo")` y recargar → abre JUNGLE TEMPLE y el DMD dice `FREE PLAY`; recargar otra vez → vuelve a la mesa del día (la elección se usó una vez).
- Terminar una partida libre (o en consola `__efecto({ kind: "game_over", score: 4321 })`) → `localStorage.getItem("pdd_best_mesa:templo") === "4321"` y no hay `pdd_best:<fecha>`.
- Terminar una del Daily → `pdd_best:<YYYY-MM-DD>` con la puntuación.
- `?mesa=espacio` abre SPACE STATION como `FREE PLAY`.

- [ ] **Step 5: Commit (Tasks 2 y 3)**

```bash
git add pindungeon-daily/src/client/menu/records.ts pindungeon-daily/src/client/menu/records.test.ts pindungeon-daily/src/client/splash.ts pindungeon-daily/src/client/pinball/juegoGemini.js
git commit -m "Records por dia (post) y por mesa; el juego abre la mesa elegida (Daily o FREE PLAY) y guarda el record segun el modo"
```

---

### Task 4: Miniaturas de las mesas

**Files:**
- Modify: `src/client/pinball/juegoGemini.js` (constante `FOTO` cerca de `const DT`, renderer `:133`, `encuadrar` `:170-199`, `loop`)
- Create: `herramientas/miniaturas.py`
- Create: `public/assets/mesas/{gemini,ciberciudad,espacio,templo,nocturna}.png`

**Interfaces:**
- Produces: 5 PNG de 36×64 en Endesga 32 en `public/assets/mesas/<mesa>.png` (se sirven como `assets/mesas/<mesa>.png`).

- [ ] **Step 1: Toma limpia con `?foto=1` en el juego**

En `juegoGemini.js`, después de `const DT = 1 / 240;`:

```js
// dev: ?foto=1 downloads a clean 288 x 512 shot of the table (menu thumbnails, herramientas/miniaturas.py)
const FOTO = new URLSearchParams(location.search).has("foto");
```

En el renderer (línea 133), agregar `preserveDrawingBuffer: FOTO`:

```js
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: FOTO });
```

Justo antes de `function encuadrar(m) {`:

```js
let encuadre = { x0: 0, y0: 0 }; // where the table starts on the render canvas (render px)
```

Dentro de `encuadrar`, después de `const y0 = ancho ? m.top / sc : 0;`:

```js
  encuadre = { x0, y0 };
```

Antes de `function loop(now) {`:

```js
let fotoDesde = null;
function tomarFoto() {
  const c = document.createElement("canvas");
  c.width = LW;
  c.height = LH;
  c.getContext("2d").drawImage(canvas, encuadre.x0, encuadre.y0, LW, LH, 0, 0, LW, LH);
  const a = document.createElement("a");
  a.href = c.toDataURL("image/png");
  a.download = `${MESA}.png`;
  a.click();
}
```

En `loop(now)`, después de `draw(now);`:

```js
  if (FOTO && fotoDesde !== -1) {
    fotoDesde ??= now;
    if (now - fotoDesde > 1500) {
      fotoDesde = -1;
      tomarFoto();
    }
  }
```

- [ ] **Step 2: Script de miniaturas**

Crear `herramientas/miniaturas.py`:

```python
# Miniaturas de las mesas para el menu: cada toma de 288x512 (game.html?foto=1) baja a 36x64 promediando
# bloques de 8x8 y se pasa a Endesga 32 (la paleta del juego, leida de render.js).
# Uso: python3 herramientas/miniaturas.py ~/Downloads   (lee <mesa>.png de esa carpeta)
import re
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
MESAS = ["gemini", "ciberciudad", "espacio", "templo", "nocturna"]

lista = (RAIZ / "src/client/pinball/render.js").read_text().split("const E32 = [")[1].split("]")[0]
colores = re.findall(r'"([0-9a-f]{6})"', lista)
assert len(colores) == 32, f"esperaba 32 colores, hay {len(colores)}"
plano = [int(h[i : i + 2], 16) for h in colores for i in (0, 2, 4)]
paleta = Image.new("P", (1, 1))
paleta.putpalette(plano + plano[:3] * (256 - 32))

origen = Path(sys.argv[1]).expanduser()
destino = RAIZ / "public/assets/mesas"
destino.mkdir(parents=True, exist_ok=True)
for m in MESAS:
    toma = Image.open(origen / f"{m}.png").convert("RGB")
    assert toma.size == (288, 512), f"{m}: la toma mide {toma.size}, no 288x512"
    chica = toma.reduce(8)
    chica.quantize(palette=paleta, dither=Image.Dither.NONE).convert("RGB").save(destino / f"{m}.png")
    print(f"{m}: {destino / (m + '.png')}")
```

- [ ] **Step 3: Tomar las 5 fotos y generar las miniaturas**

```bash
npm run build && (python3 -m http.server 4180 --directory dist/client >/dev/null 2>&1 &)
rm -f ~/Downloads/{gemini,ciberciudad,espacio,templo,nocturna}*.png
for m in gemini ciberciudad espacio templo nocturna; do open -a Safari "http://localhost:4180/game.html?mesa=$m&foto=1"; sleep 8; done
ls -la ~/Downloads/{gemini,ciberciudad,espacio,templo,nocturna}.png
python3 herramientas/miniaturas.py ~/Downloads
```

Expected: 5 descargas de 288×512 y 5 líneas del script. Si Safari pide permiso para descargar, aceptar. Si alguna toma sale negra, revisar que `preserveDrawingBuffer: FOTO` quedó en el renderer.

Abrir las 5 miniaturas (`open public/assets/mesas/*.png`) y revisar que se reconoce cada mesa. Si alguna queda muy oscura o confusa, se vuelve a tomar (la cámara es fija; solo cambia la bola).

- [ ] **Step 4: Commit**

```bash
git add pindungeon-daily/src/client/pinball/juegoGemini.js pindungeon-daily/herramientas/miniaturas.py pindungeon-daily/public/assets/mesas
git commit -m "Menu: miniaturas de las 5 mesas en Endesga 32 y toma limpia de la mesa con ?foto=1"
```

---

### Task 5: Pantalla PLAY en el menú

**Files:**
- Modify: `src/client/menu/nav.ts:4`
- Modify: `src/client/menu/nav.test.ts`
- Modify: `src/client/splash.ts`

**Interfaces:**
- Consumes: Task 1 (`savePlayChoice`, `TABLE_NAMES`), Task 2 (`readTableBest`, `readRecords` con `DAY_KEY`), Task 3 (`DAY_KEY` en `splash.ts`), Task 4 (`assets/mesas/<mesa>.png`).
- Produces: `Screen` con `'play'`.

- [ ] **Step 1: Prueba de navegación**

En `nav.test.ts`, al final:

```ts
void test('the play screen opens from the title and goes back', () => {
  let n = run(navigate(createNav(), 'play'), WIPE_S * 2.5);
  assert.equal(n.screen, 'play');
  assert.equal(coverage(n), 0);
  n = run(navigate(n, 'title'), WIPE_S * 2.5);
  assert.equal(n.screen, 'title');
});
```

Run: `npm run test:types`
Expected: FAIL (`"play"` no es asignable a `Screen`).

- [ ] **Step 2: Agregar la pantalla a `nav.ts`**

```ts
export type Screen = 'title' | 'balls' | 'record' | 'share' | 'play';
```

Run: `npm run test:unit && npm run test:types`
Expected: PASS.

- [ ] **Step 3: Estado, imágenes y mesa del día en `splash.ts`**

Imports nuevos (junto a los demás):

```ts
import { savePlayChoice } from './menu/play';
import { TABLES, TABLE_NAMES, isTable, tableOfDay, type TableId } from '../shared/tables';
```

Y agregar `readTableBest` al import de `./menu/records`:

```ts
import { browserStore, dailyKey, readChosenBall, readRecords, readShared, readTableBest, saveChosenBall, saveShared } from './menu/records';
```

Después de `const DAY_KEY = ...`:

```ts
// the table of this post (saved when the post was made), or the table of the day
function postTable(): TableId | null {
  try {
    const data: unknown = context?.postData;
    const t: unknown = typeof data === 'object' && data !== null ? Reflect.get(data, 'table') : null;
    return isTable(t) ? t : null;
  } catch {
    return null;
  }
}
const DAILY_TABLE: TableId = postTable() ?? tableOfDay(Date.now());
```

Después de `let carouselStart = 0;`:

```ts
let tableIdx = Math.max(0, TABLES.indexOf(DAILY_TABLE)); // free-play carousel
```

Después del bloque de `fetch('assets/bolas/bolas.json')...`:

```ts
// table thumbnails (36 x 64, herramientas/miniaturas.py); a missing one draws as a dark box
const thumbs = new Map<TableId, HTMLImageElement>();
for (const t of TABLES) {
  const img = new Image();
  img.onload = () => thumbs.set(t, img);
  img.src = `assets/mesas/${t}.png`;
}
function drawThumb(t: TableId, x: number, y: number, k: number): void {
  const w = 36 * k;
  const h = 64 * k;
  g.fillStyle = C.contorno;
  g.fillRect(x - 2, y - 2, w + 4, h + 4);
  const img = thumbs.get(t);
  if (img) {
    g.imageSmoothingEnabled = false;
    g.drawImage(img, x, y, w, h);
  } else {
    g.fillStyle = C.junta;
    g.fillRect(x, y, w, h);
  }
}
```

- [ ] **Step 4: Botones de la pantalla `play`**

En `buttonsFor(s)`, después de la línea `const back: Button = { id: 'back', ... };`:

```ts
  if (s === 'play') {
    const cy = 118 + 64; // middle of the free-play thumbnail
    return [
      { id: 'daily', label: '', x: 16, y: 22, w: W - 32, h: 76, color: C.rojo, light: C.rojoLuz, dark: C.rojoOsc, tk: 2 },
      { id: 'tprev', label: '', icon: 'left', x: W / 2 - 170, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
      { id: 'tnext', label: '', icon: 'right', x: W / 2 + 126, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
      { ...back, x: W / 2 - 130, w: 96 },
      { id: 'go', label: 'GO', x: W / 2 + 34, y: by, w: 96, h: 34, color: C.verde, light: C.verdeLuz, dark: C.verdeOsc, tk: 1 },
    ];
  }
```

- [ ] **Step 5: Acciones**

Después de `function step(dir: number): void { ... }`:

```ts
function stepTable(dir: number): void {
  tableIdx = wrapIndex(tableIdx + dir, TABLES.length);
}
```

En `act(b, e)`, reemplazar:

```ts
    case 'play':
      launch(e, b);
      break;
```

por:

```ts
    case 'play':
      records = readRecords(store, DAY_KEY);
      tableIdx = Math.max(0, TABLES.indexOf(DAILY_TABLE));
      go('play', b);
      break;
    case 'daily':
      savePlayChoice(store, { mode: 'daily' });
      launch(e, b);
      break;
    case 'go': {
      const t = TABLES[tableIdx];
      if (t) {
        savePlayChoice(store, { mode: 'free', table: t });
        launch(e, b);
      }
      break;
    }
    case 'tprev':
      stepTable(-1);
      break;
    case 'tnext':
      stepTable(1);
      break;
```

En el `pointerup`, después de la línea del deslizamiento de bolas:

```ts
  else if (nav.phase === 'idle' && nav.screen === 'play' && pointer.y > 100 && Math.abs(dx) > 40) stepTable(dx < 0 ? 1 : -1);
```

En el `keydown`, reemplazar `if (nav.screen !== 'balls') return;` por:

```ts
  if (nav.screen === 'play') {
    if (e.key === 'ArrowLeft') stepTable(-1);
    if (e.key === 'ArrowRight') stepTable(1);
    return;
  }
  if (nav.screen !== 'balls') return;
```

- [ ] **Step 6: Dibujo**

Antes de `function drawShare(): void {`:

```ts
// PLAY: the daily table (drawn over its button, see drawPlayOver) and the free-play carousel
function drawPlay(): void {
  if (USER) atext(g, `u/${USER}`, 6, 4, 1, 'arcade', C.gris);
  atext(g, 'FREE PLAY', 18, 102, 1, 'arcade', C.oro1);
  const t = TABLES[tableIdx] ?? DAILY_TABLE;
  drawThumb(t, W / 2 - 110, 118, 2);
  atext(g, TABLE_NAMES[t], W / 2 - 24, 150, 1, 'arcade', C.blanco);
  const best = readTableBest(store, t);
  atext(g, best > 0 ? `BEST ${conComas(best)}` : 'NO SCORE YET', W / 2 - 24, 176, 1, 'arcade', C.crema);
}

// on top of the red DAILY button, after the buttons are drawn
function drawPlayOver(): void {
  drawThumb(DAILY_TABLE, 28, 28, 1);
  atext(g, `TODAY: ${TABLE_NAMES[DAILY_TABLE]}`, 76, 38, 1, 'arcade', C.blanco);
  const today = records.best > 0 ? `TODAY'S BEST ${conComas(records.best)}` : "PLAY TO SET TODAY'S BEST";
  atext(g, today, 76, 64, 1, 'arcade', C.crema);
}
```

En `frame(ms)`, reemplazar:

```ts
  else if (nav.screen === 'share') drawShare();
  else drawRecord();
```

por:

```ts
  else if (nav.screen === 'share') drawShare();
  else if (nav.screen === 'play') drawPlay();
  else drawRecord();
```

Y, después del `for (const b of buttonsFor(nav.screen)) { ... }` y antes de `drawWipe(...)`:

```ts
  if (nav.screen === 'play') drawPlayOver();
```

- [ ] **Step 7: Récord del día en el título y en RECORD**

En `drawTitle`, reemplazar:

```ts
    const best = `BEST ${conComas(records.best)}`;
```

por:

```ts
    const best = `TODAY'S BEST ${conComas(records.best)}`;
```

En `drawRecord`, reemplazar `acentered(g, 'BEST', W / 2, top, 1, 'arcade', C.gris);` por:

```ts
  acentered(g, `TODAY'S BEST · ${TABLE_NAMES[DAILY_TABLE]}`, W / 2, top, 1, 'arcade', C.gris);
```

Si la letra arcade no trae `·`, usar `-`.

- [ ] **Step 8: Verificar**

Run: `npm run test:unit && npm run test:types && npm run lint && npm run build`
Expected: todo pasa.

En Safari, `http://localhost:4180/splash.html` (servidor de antes; si no: `python3 -m http.server 4180 --directory dist/client &`):
- PLAY abre la pantalla con el barrido de diamante; BACK y Escape regresan al título.
- El botón rojo muestra la miniatura de la mesa del día, `TODAY: <MESA>` y `PLAY TO SET TODAY'S BEST` (o el récord de hoy si hay `pdd_best:<fecha>`).
- ◄ ►, flechas del teclado y deslizar recorren las 5 mesas con su imagen 2× y `NO SCORE YET` o `BEST <n>` (de la Task 3 debe salir `BEST 4,321` en JUNGLE TEMPLE).
- Ningún texto se sale de la tarjeta ni se encima en 400×320 (ventana chica) ni en grande. Si algo no cabe: primero mover textos; si el botón del Daily no aguanta la miniatura, quitar `drawThumb` de `drawPlayOver` y correr los textos a la izquierda (permitido por el spec).
- GO en una mesa: fuera de Reddit el menú no abre el juego y regresa solo; abrir `http://localhost:4180/game.html` → abre esa mesa como `FREE PLAY`.
- El botón del Daily y luego `game.html` → abre la mesa del día.

- [ ] **Step 9: Commit**

```bash
git add pindungeon-daily/src/client/menu/nav.ts pindungeon-daily/src/client/menu/nav.test.ts pindungeon-daily/src/client/splash.ts
git commit -m "Menu: pantalla PLAY con el Daily (mesa y record de hoy) y carrusel FREE PLAY con imagen y record por mesa"
```

---

### Task 6: Verificación final, bitácora y push

**Files:**
- Modify: `BITACORA.md` (raíz del repo)
- Modify: `pindungeon-daily/package-lock.json` (ya cambiado por `npm install`)

- [ ] **Step 1: Todo junto**

Run: `npm run test:unit && npm run test:types && npm run lint && npm run build && npm run build:itch`
Expected: todo pasa.

- [ ] **Step 2: Enseñárselo a Aldo corriendo**

Safari con `splash.html` y `game.html`. Anotar lo que pida cambiar.

- [ ] **Step 3: Playtest en Reddit (con Aldo)**

`npm run dev` necesita la sesión de Aldo: pedirle que lo corra (`! npm run dev` dentro de `pindungeon-daily`). Revisar en el post:
- arriba sale `u/<usuario>`;
- el Daily abre la mesa del post y su récord es solo de ese post;
- FREE PLAY abre la mesa elegida y no cambia `TODAY'S BEST`;
- SHARE MY BEST publica el récord del día.

- [ ] **Step 4: Bitácora**

En `BITACORA.md`, sección `## Sesión del 28 de noviembre: selector de mesas` con lo hecho, las claves nuevas del navegador (`pdd_jugar`, `pdd_best:<post|fecha>`, `pdd_best_mesa:<mesa>`), que el récord viejo `pdd_best` se dejó de usar, cómo regenerar miniaturas (`?foto=1` + `herramientas/miniaturas.py`), ajustes de acomodo que hayan hecho falta y pendientes (plan del lanzador en pausa: `docs/superpowers/plans/2026-11-28-lanzador-0-100.md`; proyecto 3 de objetos de bonus).

- [ ] **Step 5: Commit y push**

```bash
git add BITACORA.md pindungeon-daily/package-lock.json
git commit -m "Bitacora: sesion del 28 de noviembre, selector de mesas; package-lock tras npm install"
git push origin prueba-tecnica
```
