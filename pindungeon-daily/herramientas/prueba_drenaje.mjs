// The center drain is open on every table: a ball can fall straight down between the resting flippers.
// The generators put a rubber center post there (CenterPost_*) that left 12 px on each side of a 20 px ball,
// so the ball never drained through the middle (Aldo, 2026-12-06). Nocturna's pop-up post never collided.
// Uso: node herramientas/prueba_drenaje.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { leerMesa } from "../src/client/pinball/mesaGemini.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));

// distance from point p to segment ab
function distSeg(p, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
}

const LECTORES = { gemini: leerMesa, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, nocturna: leerMesaNocturna, piano: leerMesaPiano };

for (const [m, lector] of Object.entries(LECTORES)) {
  const mesa = lector(leer(m));
  const [izq, der] = mesa.paletas;
  const xc = (izq.x + der.x) / 2;
  // drop line: from the flipper tips at rest down to the bottom of the table
  const yPunta = izq.y + Math.sin(izq.reposo) * izq.largo;
  const a = [xc, yPunta - mesa.rBola], b = [xc, mesa.alto - mesa.rBola];
  for (const p of mesa.postes) {
    const d = distSeg([p.x, p.y], a, b) - p.r;
    assert.ok(d >= mesa.rBola, `${m}: ${p.nombre ?? "post"} at (${p.x.toFixed(0)}, ${p.y.toFixed(0)}) leaves ${d.toFixed(1)} of ${mesa.rBola.toFixed(1)}`);
  }
  for (const sol of mesa.solidos) {
    const d = Math.min(...sol.puntos.map((q, i) => {
      const r = sol.puntos[(i + 1) % sol.puntos.length];
      // closest approach between the drop line and this edge (sampled along the drop line)
      let mejor = Infinity;
      for (let k = 0; k <= 40; k++) mejor = Math.min(mejor, distSeg([a[0], a[1] + ((b[1] - a[1]) * k) / 40], q, r));
      return mejor;
    }));
    assert.ok(d >= mesa.rBola, `${m}: solid ${sol.nombre} blocks the center drain (${d.toFixed(1)})`);
  }
}
console.log("prueba_drenaje: todo bien");
