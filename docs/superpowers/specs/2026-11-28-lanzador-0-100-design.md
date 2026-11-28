# Diseño: Lanzador 0–100% con Skill Shot

Fecha: 2026-11-28
Proyecto: PinReddit / `pindungeon-daily`, rama `prueba-tecnica`
Estado: aprobado por Aldo en el chat (partes 1, 2 y 3); falta revisar este documento
Origen: parte 1 de `docs/DISENO_FEEDBACK_VISUAL_Y_LANZADOR.md` (AGY), recortada con las decisiones de Aldo

## Objetivo

Que el jugador vea y sienta la carga del lanzador de 0 a 100% en tres lugares a la vez: el marcador de puntuación (DMD), una cajita junto a la bola y el émbolo 3D con su resorte. Además, un Skill Shot: soltar dentro de una franja da `+1,500`.

## Decisiones

| # | Decisión | Elegido |
|---|---|---|
| 1 | Dónde se ve la carga | DMD + cajita pixel art junto a la bola + émbolo/resorte 3D. Sin LEDs en el carril ni focos del tablero. |
| 2 | Qué pasa al 100% | `clamp`: se queda lleno, parpadea `MAX POWER!`, el émbolo tiembla hasta soltar |
| 3 | Tiempo de 0 a 100% | 2 s (velocidad `0.5/s`, antes `0.6/s`). La fuerza por porcentaje no cambia. |
| 4 | Skill Shot | Sí, en este proyecto |
| 5 | Qué cuenta como acierto | Soltar con la carga dentro de la franja, sin importar a dónde vaya la bola |
| 6 | Franja | Fija e igual en las 5 mesas: 72–84% (se confirma con la sonda, ver Pruebas) |
| 7 | Cuándo cuenta | En cada bola, un solo intento: el primer saque de esa bola. Si la bola regresa al carril, se puede relanzar pero sin Skill Shot. |

## Fuera de alcance

LEDs del carril, focos del tablero, números flotantes, chispas, ondas, pop de bumpers, racha, micro-shake, barra hacia el récord. Todo eso es el proyecto 2 (feedback de puntos), que reutilizará el canvas `#fx`.

## Arquitectura

```
input (teclado / táctil) ─► lanzador.ts (estado puro)
                                  │
         ┌────────────────────────┼─────────────────────────┐
         ▼                        ▼                         ▼
   marcador.js (DMD)       fx.js (cajita en #fx)     plunger3d.js (émbolo, resorte, ticks)
                                  
al soltar: table.launch(carga) ─► fisicaGemini.js decide Skill Shot, suma PUNTOS.skill
                                  y emite { kind: "skill", puntos: 1500 }
```

La lógica de puntos vive en la física para que el puntaje del juego, el que va a la tabla y el del simulador sean el mismo.

### 1. `src/client/pinball/lanzador.ts` (nuevo, puro, sin imports relativos)

- Estado: `{ fase: "idle" | "cargando" | "soltando", carga: 0..1, soltadoDesde, tSoltar: 0..1 }`.
- `VELOCIDAD = 0.5` por segundo; `carga = min(1, carga + dt * VELOCIDAD)`.
- `porcentaje(carga) = Math.round(carga * 100)`.
- `enFranja(carga, franja)` con `franja = { min, max }` recibida como parámetro; incluye los dos extremos.
- `zona(carga)`: `"skill"` si está en la franja; si no `"max"` (≥ 0.995), `"alta"` (≥ 0.71), `"media"` (≥ 0.36), `"baja"`.
- Colores de la cajita por zona: baja `#63c74d`, media `#fee761`, alta `#f77622`, max `#ff0044`, skill `#2ce8f5`.
- Animación al soltar: `tSoltar` va de 0 a 1 en 0.14 s. El émbolo va de `soltadoDesde` a `-0.08` (se pasa) en el tramo `0..0.35` y regresa a `0` con `easeOutQuad` en `0.35..1`. `tiron(estado)` devuelve el desplazamiento visual normalizado.
- Temblor: arriba de 0.85 de carga, amplitud proporcional a `(carga - 0.85) / 0.15`, con seno determinista (sin `Math.random`).
- `dt` se limita (p. ej. a 0.1 s) para que un cuadro lento no salte la franja de golpe en el dibujo.
- Exports con nombre y `type`, sin casts. Se registra en `tools/tsconfig.test.json`.

### 2. Física: `src/client/pinball/fisicaGemini.js` (modificar)

- `PUNTOS.skill = 1500`.
- Bandera `skillListo`: `true` en `resetBall()` (cada bola nueva). En `launch(power)`, si el lanzamiento procede y `skillListo` es true: se pone en `false`; si `power` está en la franja, `sumar("skill")` y `events.push({ kind: "skill", puntos })`.
- El relanzamiento tras un saque flojo (`fisicaGemini.js:407`) no vuelve a poner `skillListo`.
- La franja vive en un solo lugar: `TUNING.skillMin = 0.72` y `TUNING.skillMax = 0.84` en `fisicaGemini.js`. `juegoGemini.js` se la pasa a `lanzador.ts` como parámetro (el módulo puro no importa nada). Así la sonda y el simulador, que corren la física en Node, usan la misma franja que el juego.

### 3. DMD: `src/client/pinball/marcador.js` (modificar)

El DMD es de un solo color (ámbar, punto prendido o apagado). La franja se marca con forma, no con color.

- Glifo `"%"` en `LETRA`: `[25, 25, 2, 4, 8, 19, 19]`.
- Bola en el carril sin cargar: la línea de arriba alterna cada 2.5 s entre `BALL N` y `HOLD TO LAUNCH` (táctil: `HOLD RIGHT`).
- Cargando (y sin animación de mayor prioridad ni game over): pantalla de potencia.
  - Fila 1: `POWER  74%` centrado; `SKILL SHOT!` dentro de la franja; `MAX POWER!` parpadeando al 100%.
  - Marcas `▼` de 3×2 puntos sobre los extremos de la franja (filas 9–10).
  - Marco de 1 punto que encierra 100 columnas útiles; cada 1% prende una columna. La medida exacta del marco se ajusta en código para que las 100 columnas queden centradas en los 128 puntos.
  - Dentro de la franja la parte llena parpadea rápido.
  - Abajo: `0`, `50`, `100`.
- Evento `skill`: animación `mediano` existente con `SKILL SHOT!` y `+1,500`.

### 4. Cajita: `<canvas id="fx">` + `src/client/pinball/fx.js` (nuevos)

- Canvas transparente de 288×512 en `game.html`, con `pointer-events: none`, `image-rendering: pixelated` y encima de la mesa.
- `acomodar()` le da la misma caja que la mesa (`left, top + hBg + hDmd, w, hMesa`), así se alinea igual en celular y en la sala arcade.
- La cajita es vertical, a la izquierda del carril, en el tercio medio de la mesa (punto de partida: `x ≈ 240..266`, `y ≈ 150..275` en px de mesa). Se ajusta por mesa solo si en alguna tapa algo.
  - Número arriba en fuente 5×7 (`74`, o `MAX` al 100%).
  - Barra vertical con el color de la zona.
  - Franja 72–84% marcada siempre en el marco.
  - Contorno `#0b0a12`, marco `#5a6988`, fondo `#181425`.
- Visible desde que empieza la carga hasta 0.15 s después de soltar. Al acertar el Skill Shot destella cian/blanco.
- Solo se redibuja cuando cambia algo; vacía, el canvas queda limpio.

### 5. Émbolo: `src/client/pinball/plunger3d.js` (nuevo)

- `juntarFijas()` (`juegoGemini.js:518`) también excluye `Plunger` y `PlungerGauge_Tick_`.
- Piezas móviles (se agrupan en un `THREE.Group` con la técnica de las paletas: `applyMatrix4(matrixWorld)` y luego mover el grupo):
  - Mesas AGY (`nocturna`, `ciberciudad`, `espacio`, `templo`): `Plunger_Plate`, `Plunger_Rod`, `Plunger_HandleKnob`, y `PlungerKnob` en `nocturna`.
  - `gemini` (`mapa3d_v3.glb`): `Plunger_RubberTip`, `Plunger_Rod`, `Plunger_Knob`, `Plunger_Red`. Si al verlo `Plunger_Red` resulta fijo, se queda quieto.
- Fijas: `Plunger_Collar`, `Plunger_HousingPlate`, `PlungerGauge_Face`, `PlungerGauge_Plate`.
- Bajada máxima: 26 unidades Three al 100% (+Z, hacia el jugador). Se ajusta por mesa si hace falta.
- Resorte (`Plunger_Spring`): geometría en mundo con pivote en su extremo fijo (`box.max.z`); `scale.z = max(0.35, (L - bajada) / L)`.
- Ticks de `nocturna` (`PlungerGauge_Tick_0..4`): material clonado; el tick `i` prende su `emissive` cuando la carga ≥ `(i+1) × 0.2`, de verde a rojo.
- Bola: desplazamiento solo visual en el mesh (no en planck) que acompaña la bajada del émbolo y el temblor arriba de 85%; regresa a 0 al soltar.
- Si una pieza no existe en un modelo, no se anima y no falla.

### 6. Integración: `src/client/pinball/juegoGemini.js` (modificar)

- `lanzador.ts` reemplaza `charge` y `keys.plunger` (`juegoGemini.js:624-637` y `:764`).
- En cada cuadro: actualizar el lanzador y pasar su estado a `marcador`, `fx` y `plunger3d`.
- Al soltar: `table.launch(carga)`. El evento `skill` se maneja en el `switch (ev.kind)` existente.
- Quitar `· launch XX%` de `#hud` (`juegoGemini.js:788`); el FPS se queda.

## Pruebas y criterios de éxito

1. `npm install` (hoy falta `node_modules`).
2. **Antes de lo visual:** `node herramientas/sonda_lanzador.mjs <mesa>` en las 5 mesas con fuerzas 0.72 y 0.84. Si en alguna mesa la bola regresa al carril o drena directo, se mueve la franja para todas.
3. `lanzador.test.ts` (`node --test`):
   - de 0 a 100% en 2 s y se queda ahí;
   - límites de zona;
   - la franja acierta en 0.72 y 0.84 y falla en 0.71 y 0.85;
   - animación de soltar termina en 0.14 s;
   - `dt` grande no rompe nada.
4. `herramientas/prueba_skill.mjs` (Node + `node:assert`, como la sonda): un acierto suma 1500 una vez; un saque fuera de la franja no suma; relanzar en la misma bola no suma; la bola siguiente vuelve a permitirlo.
5. `npm run test:unit`, `npm run test:types`, `npm run lint`, `npm run build` sin errores.
6. `node herramientas/sim_gemini.mjs 200 nocturna` sin cambios fuera del Skill Shot.
7. Juego corriendo en Safari con `?mesa=` en las 5 mesas, en vista angosta (celular) y ancha (sala arcade): émbolo, resorte, ticks y cajita alineados; el pulgar en la mitad derecha no tapa el DMD. Se le enseña a Aldo corriendo.
8. `window.__stats` y `window.__mallas` antes y después: sin caída visible de FPS al cargar y soltar.
