# Diseño: Selector de mesas (Daily o juego libre)

Fecha: 2026-11-28
Proyecto: PinReddit / `pindungeon-daily`, rama `prueba-tecnica`
Estado: aprobado por Aldo en el chat (partes 1 y 2); falta revisar este documento

## Objetivo

Al presionar PLAY en el menú del feed, el jugador escoge entre el **Daily** (la mesa del post, la que cuenta para el día) y el **juego libre** en cualquiera de las mesas modeladas. Cada modo guarda su propio récord, y solo el del día se publica.

## Decisiones

| # | Decisión | Elegido |
|---|---|---|
| 1 | Flujo | PLAY abre una pantalla nueva: el Daily en grande arriba y un carrusel de juego libre abajo |
| 2 | Puntuación del juego libre | Récord propio por mesa; nunca se publica |
| 3 | Récord del Daily | Por post (por día): cada post empieza en 0; es lo único que SHARE MY BEST publica |
| 4 | Qué muestra la pantalla | `u/<usuario>` de Reddit, el Daily con `TODAY'S BEST`, y el carrusel con imagen de cada mesa y su récord |
| 5 | Récord viejo `pdd_best` | Se descarta (mezclaba mesas); no se migra |
| 6 | Cómo llega la elección al juego | Se guarda en el navegador justo antes de abrir el juego, igual que la bola (`pdd_bola`) |

## Cómo funciona hoy (punto de partida)

- `splash.ts`: PLAY llama `requestExpandedMode(e, 'game')` dentro del clic (Devvit solo acepta un clic de verdad). No se le pueden pasar datos.
- `juegoGemini.js:66-77` (`leerMesaElegida`): `?mesa=` → mesa del post (`context.postData.table`) → `localStorage.pdd_mesa` → `nocturna`. Dentro de Reddit siempre gana la mesa del post.
- `records.ts`: un solo `best` / `last` / `games` sin importar mesa ni día. `canShare` y SHARE MY BEST usan ese `best`.
- `shared/tables.ts`: `TABLES` en el orden de la rotación y `tableOfDay(ms)`; `server/core/post.ts` guarda la mesa del día en `postData.table` al crear el post.
- En la build de itch.io no existe la mesa `gemini` (`juegoGemini.js:55`).

## Flujo nuevo

1. Título: PLAY navega con el barrido de diamante a la pantalla nueva `'play'` (`nav.ts`).
2. Pantalla `'play'`:
   - **Botón del Daily**: guarda `{ modo: "daily" }` y abre el juego (`requestExpandedMode` dentro del mismo clic).
   - **Carrusel**: ◄ ► (también deslizar y las flechas del teclado) cambia de mesa; **GO** guarda `{ modo: "libre", mesa }` y abre el juego.
   - **BACK** regresa al título.
3. El juego lee la elección al cargar y escoge la mesa (ver `play.ts`). Al empezar, el DMD avisa el nombre de la mesa en Daily o `FREE PLAY` en juego libre.
4. Al terminar la partida, el récord se guarda en el modo que corresponde.
5. Tocar el tablero de arriba para cambiar de mesa sigue funcionando solo fuera de Reddit, como hoy.

## Componentes

### `src/client/menu/play.ts` (nuevo, puro)

- `type PlayChoice = { mode: 'daily' } | { mode: 'free'; table: TableId }`.
- `savePlayChoice(store, choice)` y `readPlayChoice(store): PlayChoice` (clave `pdd_jugar`). Cualquier valor roto, mesa desconocida o almacenamiento bloqueado → `{ mode: 'daily' }`.
- `pickTable({ query, choice, postTable, nowMs, available }): { table: TableId; mode: 'daily' | 'free' }` con este orden:
  1. `?mesa=` válida y disponible → esa mesa, modo `free` (pruebas; no toca el récord del día).
  2. Elección `free` con mesa disponible → esa mesa, modo `free`.
  3. Mesa del post (si está disponible) → modo `daily`.
  4. `tableOfDay(nowMs)` (si está disponible; si no, la primera disponible) → modo `daily`.
- `available` es la lista de mesas de la build (sin `gemini` en itch.io), para que el menú y el juego no ofrezcan una mesa que no existe.
- Sin imports relativos que no sean de tipos o de `shared/tables.ts`; se registra en `tools/tsconfig.test.json`.

### `src/client/menu/records.ts` (modificar)

- `dailyKey(postId: string | null, nowMs: number): string`: el `postId` si existe; fuera de Reddit, la fecha UTC `YYYY-MM-DD`.
- `readDailyBest(store, key)` / `readTableBest(store, table)` con claves `pdd_best:<key>` y `pdd_best_mesa:<table>`.
- `recordGame(store, score, where)` con `where = { mode: 'daily'; key: string } | { mode: 'free'; table: TableId }`: actualiza solo el récord de ese lugar; `last` y `games` siguen siendo totales.
- `readRecords` deja de leer `pdd_best`; la pantalla RECORD muestra `TODAY'S BEST` (`readDailyBest`) en vez del récord global.

### `src/client/menu/share.ts` y `splash.ts` (RECORD)

- SHARE MY BEST usa `readDailyBest(store, dailyKey(POST, now))`. Nunca un récord de juego libre.
- `canShare` no cambia de firma: recibe ese récord del día.

### `src/client/menu/nav.ts` (modificar)

- `Screen` agrega `'play'`. Sin otros cambios de comportamiento.

### `src/client/splash.ts` (modificar): la pantalla `'play'`

Tamaño lógico mínimo 400×320 (`logicalSize`), fondo de ladrillos, letra arcade y botones de `draw.ts`.

```
┌────────────────────────────────────────┐
│ u/Zetinaa3                             │  gris; no sale sin usuario
│ ┌──────────────────────────────────┐   │
│ │ ┌───┐  TODAY: NIGHT CITY       ▶ │   │  botón rojo (Daily)
│ │ │img│  TODAY'S BEST 12,300       │   │  o PLAY TO SET TODAY'S BEST
│ │ └───┘                            │   │
│ └──────────────────────────────────┘   │
│ FREE PLAY                              │
│   ◄   ┌─────┐  CRYPT TABLE        ►    │
│       │ img │  BEST 45,200             │  o NO SCORE YET
│       └─────┘          [ GO ]          │
│              [ BACK ]                  │
└────────────────────────────────────────┘
```

- Nombres de mesa en inglés, los mismos del DMD: `NIGHT CITY`, `CRYPT TABLE`, `NEON CITY`, `SPACE STATION`, `JUNGLE TEMPLE`. Se mueven a `shared/tables.ts` (`TABLE_NAMES`) para que el menú y el juego usen la misma lista.
- La mesa del día también está en el carrusel, con su récord de juego libre.
- En la build de itch.io no aparece `CRYPT TABLE`.
- Si en la tarjeta del feed no cabe la imagen en el botón del Daily, se quita ahí y se queda solo en el carrusel. Las medidas exactas se ajustan viendo la tarjeta.
- Textos en inglés: `TODAY:`, `TODAY'S BEST`, `PLAY TO SET TODAY'S BEST`, `FREE PLAY`, `BEST`, `NO SCORE YET`, `GO`, `BACK`.

### Imágenes de las mesas

- `juegoGemini.js` con `?foto=1`: oculta HUD, DMD, tablero y ayuda, espera a que el modelo cargue, dibuja un cuadro limpio de la mesa (288×512) y descarga `<mesa>.png`. Solo para desarrollo.
- `herramientas/miniaturas.py`: reduce cada toma a 36×64 (1/8 exacto de la mesa, para dibujarla a 1× en el botón del Daily y a 2× en el carrusel sin escalas fraccionarias) promediando bloques de 8×8, y la cuantiza a Endesga 32.
- Se guardan en `public/assets/mesas/<mesa>.png` y van al repo. Si una no carga, el carrusel dibuja un recuadro con el nombre de la mesa.

### `src/client/pinball/juegoGemini.js` (modificar)

- `leerMesaElegida()` se reemplaza por `pickTable(...)` de `play.ts` con `available = Object.keys(MESAS)`.
- Guarda el modo elegido. En `game_over`: `recordGame(store, score, modo === 'daily' ? { mode: 'daily', key: dailyKey(postId, Date.now()) } : { mode: 'free', table: MESA })`.
- Aviso inicial del DMD: nombre de la mesa en Daily, `FREE PLAY` en juego libre.
- `MESAS[*].nombre` toma el nombre de `TABLE_NAMES`.

## Fuera de alcance

Tabla de posiciones en Redis, validar puntuaciones en el servidor, cambiar el texto del comentario publicado, el lanzador 0–100% (plan aparte en pausa), objetos de bonus.

## Pruebas y criterios de éxito

1. `node --test`:
   - `play.ts`: guardar y leer la elección; valor roto, mesa desconocida o almacenamiento que lanza error → Daily; orden de `pickTable` (query > libre > post > día); mesa no disponible (gemini en itch) se salta.
   - `records.ts`: `dailyKey` con y sin post; el récord del Daily y el de cada mesa no se mezclan; `games` suma en los dos modos; `pdd_best` viejo se ignora.
   - `nav.ts`: navegar a `'play'` y regresar.
   - SHARE MY BEST lee solo el récord del día.
2. `npm run test:unit`, `npm run test:types`, `npm run lint`, `npm run build`, `npm run build:itch`.
3. Safari en local (`npm run build` + `python3 -m http.server 4180 --directory dist/client`):
   - `splash.html`: PLAY → pantalla `play`, el carrusel recorre las 5 mesas con su imagen, BACK regresa;
   - fuera de Reddit `requestExpandedMode` no abre el juego (el menú regresa solo), así que después de escoger se abre `game.html` a mano en la misma pestaña/origen (lee la elección guardada): abre la mesa elegida, el DMD dice `FREE PLAY` o el nombre de la mesa del día;
   - una partida libre sube el récord de esa mesa y no toca `TODAY'S BEST`; una del Daily sube `TODAY'S BEST`.
4. Playtest en Reddit (`npm run dev`, con la sesión de Aldo): se ve `u/<usuario>`, el récord es por post y SHARE MY BEST publica el del día.
