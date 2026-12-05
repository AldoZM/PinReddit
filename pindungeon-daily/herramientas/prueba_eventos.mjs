// Verifies scoring and visual feedback events carry finite physics coordinates (x, y, z) across all 5 tables.
// Uso: node herramientas/prueba_eventos.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

const LECTORES = { nocturna: leerMesaNocturna, gemini: undefined, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, piano: leerMesaPiano };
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
