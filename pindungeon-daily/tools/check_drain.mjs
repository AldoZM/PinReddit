// The center drain is open on every table: a ball can fall straight down between the resting flippers.
// The generators put a rubber center post there (CenterPost_*) that left 12 px on each side of a 20 px ball,
// so the ball never drained through the middle (Aldo, 2026-12-06). Nocturna's pop-up post never collided.
// Uso: node tools/check_drain.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { readTable } from "../src/client/pinball/geminiTable.js";
import { readAgyTable } from "../src/client/pinball/agyTable.js";
import { readNightCityTable } from "../src/client/pinball/nightCityTable.js";
import { readPianoTable } from "../src/client/pinball/pianoTable.js";

const read = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${m}.json`, import.meta.url), "utf8"));

// distance from point p to segment ab
function distSeg(p, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
}

const READERS = { gemini: readTable, ciberciudad: readAgyTable, espacio: readAgyTable, templo: readAgyTable, nocturna: readNightCityTable, piano: readPianoTable };

for (const [m, reader] of Object.entries(READERS)) {
  const mesa = reader(read(m));
  const [leftSide, rightSide] = mesa.flipperDefs;
  const xc = (leftSide.x + rightSide.x) / 2;
  // drop line: from the flipper tips at rest down to the bottom of the table
  const yTip = leftSide.y + Math.sin(leftSide.atRest) * leftSide.span;
  const a = [xc, yTip - mesa.rBall], b = [xc, mesa.alto - mesa.rBall];
  for (const p of mesa.pegs) {
    const d = distSeg([p.x, p.y], a, b) - p.r;
    assert.ok(d >= mesa.rBall, `${m}: ${p.nombre ?? "post"} at (${p.x.toFixed(0)}, ${p.y.toFixed(0)}) leaves ${d.toFixed(1)} of ${mesa.rBall.toFixed(1)}`);
  }
  for (const sol of mesa.solids) {
    const d = Math.min(...sol.puntos.map((q, i) => {
      const r = sol.puntos[(i + 1) % sol.puntos.length];
      // closest approach between the drop line and this edge (sampled along the drop line)
      let best = Infinity;
      for (let k = 0; k <= 40; k++) best = Math.min(best, distSeg([a[0], a[1] + ((b[1] - a[1]) * k) / 40], q, r));
      return best;
    }));
    assert.ok(d >= mesa.rBall, `${m}: solid ${sol.nombre} blocks the center drain (${d.toFixed(1)})`);
  }
}
console.log("check_drain: all good");
