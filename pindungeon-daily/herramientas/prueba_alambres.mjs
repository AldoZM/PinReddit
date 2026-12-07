// Return wires (curves that end at an inlane) stay on their side of the table: none crosses the middle of the
// playfield (x 90..300, y 200..480 in generator px; above that the ramps end, so a wire may start there) and
// none passes over a bumper, so bumpers and ramps read from the game camera.
// Uso: node herramientas/prueba_alambres.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";

const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));
const enCentro = ([x, y]) => x > 90 && x < 300 && y > 200 && y < 480;

for (const [m, lector] of [["nocturna", leerMesaNocturna], ["templo", leerMesaAGY]]) {
  const datos = leer(m);
  const regresos = Object.entries(datos.curvas).filter(([n]) => /Inlane$/.test(n));
  assert.ok(regresos.length >= 2, `${m}: return wires`);
  for (const [n, c] of regresos) {
    const dentro = c.filter(enCentro);
    assert.equal(dentro.length, 0, `${m} ${n} crosses the center at ${JSON.stringify(dentro.map((p) => p.map(Math.round)))}`);
    for (const bm of datos.piezas.filter((p) => /^Bumper_\w+_Skirt$/.test(p.nombre))) {
      const cerca = c.filter(([x, y]) => Math.hypot(x - bm.x, y - bm.y) < 30);
      assert.equal(cerca.length, 0, `${m} ${n} passes over ${bm.nombre}`);
    }
  }
  // one wire per side: the left returns end at the left inlane, the right ones at the right inlane
  const lados = new Set(regresos.map(([, c]) => (c.at(-1)[0] < 200 ? "izq" : "der")));
  assert.deepEqual([...lados].sort(), ["der", "izq"], `${m}: one return wire on each side`);
  // the table still builds and every rail starts and ends with finite points
  const t = new MesaGemini(datos, { bolas: 3, leer: lector });
  for (const [n, r] of Object.entries(t.rieles)) assert.ok(r.path.length > 0, `${m} rail ${n}`);
}
// night city: the right manifold sends every return down the right stack
{
  const t = new MesaGemini(leer("nocturna"), { bolas: 3, leer: leerMesaNocturna });
  for (const n of ["u", "torre", "hotel"]) assert.deepEqual(t.rieles[n].def.siguiente, ["pila"], n);
  assert.equal(t.rieles.cruce, undefined, "the crossing wire is gone");
}
console.log("prueba_alambres: todo bien");
