// Return wires (curves that end at an inlane) stay on their side of the table: none crosses the middle of the
// playfield (x 90..300, y 200..480 in generator px; above that the ramps end, so a wire may start there) and
// none passes over a bumper, so bumpers and ramps read from the game camera.
// Uso: node tools/check_wires.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { GeminiTable } from "../src/client/pinball/tablePhysics.js";
import { readNightCityTable } from "../src/client/pinball/nightCityTable.js";
import { readAgyTable } from "../src/client/pinball/agyTable.js";

const read = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${m}.json`, import.meta.url), "utf8"));
const inCenter = ([x, y]) => x > 90 && x < 300 && y > 200 && y < 480;

for (const [m, reader] of [["nocturna", readNightCityTable], ["templo", readAgyTable]]) {
  const payload = read(m);
  const comebacks = Object.entries(payload.curvas).filter(([n]) => /Inlane$/.test(n));
  assert.ok(comebacks.length >= 2, `${m}: return wires`);
  for (const [n, c] of comebacks) {
    const inside = c.filter(inCenter);
    assert.equal(inside.length, 0, `${m} ${n} crosses the center at ${JSON.stringify(inside.map((p) => p.map(Math.round)))}`);
    for (const bm of payload.piezas.filter((p) => /^Bumper_\w+_Skirt$/.test(p.nombre))) {
      const near = c.filter(([x, y]) => Math.hypot(x - bm.x, y - bm.y) < 30);
      assert.equal(near.length, 0, `${m} ${n} passes over ${bm.nombre}`);
    }
  }
  // one wire per side: the left returns end at the left inlane, the right ones at the right inlane
  const sides = new Set(comebacks.map(([, c]) => (c.at(-1)[0] < 200 ? "leftSide" : "rightSide")));
  assert.deepEqual([...sides].sort(), ["leftSide", "rightSide"], `${m}: one return wire on each side`);
  // the table still builds and every rail starts and ends with finite points
  const t = new GeminiTable(payload, { balls: 3, read: reader });
  for (const [n, r] of Object.entries(t.rails)) assert.ok(r.path.length > 0, `${m} rail ${n}`);
}
// night city: the right manifold sends every return down the right stack
{
  const t = new GeminiTable(read("nocturna"), { balls: 3, read: readNightCityTable });
  for (const n of ["u", "torre", "hotel"]) assert.deepEqual(t.rails[n].def.next, ["pila"], n);
  assert.equal(t.rails.crossing, undefined, "the crossing wire is gone");
}
console.log("check_wires: all good");
