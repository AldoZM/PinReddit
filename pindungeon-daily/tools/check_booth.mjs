// Balcony / crypt lock rules: the configurable lock of tablePhysics.js (exits, prize, lamps, bonus)
// and, once the piano table has its balcony, the piano rails that end there.
// Uso: node tools/check_booth.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { GeminiTable } from "../src/client/pinball/tablePhysics.js";
import { readTable } from "../src/client/pinball/geminiTable.js";
import { readPianoTable } from "../src/client/pinball/pianoTable.js";

const read = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${m}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;

// rides `riel` to its end, then steps until the lock fires; returns [lock event, exit rail name]
function reachLock(t, wire) {
  t.events.length = 0;
  t.wire = t.rails[wire];
  const fin = t.wire.path.at(t.wire.path.length).p;
  t.wireEnd({ where: "end", x: fin[0], y: fin[1], vx: 0, vy: 0 });
  const evs = [...t.events];
  for (let i = 0; i < 2400 && t.modo === "lock"; i++) t.step(DT);
  return [evs, t.modo === "wire" ? t.wire.nombre : null];
}

// A) Gemini defaults: crypt lock, exits r3 then r4, 2500, no lamps
{
  const t = new GeminiTable(read("gemini"), { balls: 3 });
  const [e1, s1] = reachLock(t, "cripta");
  const lock = e1.find((e) => e.kind === "lock");
  assert.equal(lock?.puntos, 2500, "gemini lock prize");
  assert.equal(s1, "r3", "gemini first exit");
  const [, s2] = reachLock(t, "cripta");
  assert.equal(s2, "r4", "gemini second exit");
  const [e3] = reachLock(t, "cripta");
  assert.ok(!e3.some((e) => e.kind === "symphony"), "gemini has no bonus");
}

// B) configured lock: prize, lamps, bonus and exit order come from mesa.lock
{
  const withLock = (d) => ({ ...readTable(d), lock: { exits: ["r4", "r3"], prize: "booth", lights: 3, bonus: "symphony" } });
  const t = new GeminiTable(read("gemini"), { balls: 3, read: withLock });
  const [e1, s1] = reachLock(t, "cripta");
  const l1 = e1.find((e) => e.kind === "lock");
  assert.equal(l1.puntos, 3000, "palco prize");
  assert.equal(l1.lights, 1, "first lamp");
  assert.equal(l1.wire, "cripta", "lock names the rail that came in");
  assert.equal(s1, "r4", "configured first exit");
  t.resetBall(); // losing a ball keeps the lamps
  assert.equal(t.lockLights, 1, "lamps survive a lost ball");
  const [e2] = reachLock(t, "cripta");
  assert.equal(e2.find((e) => e.kind === "lock").lights, 2, "second lamp");
  const before = t.score;
  const [e3] = reachLock(t, "cripta");
  const son = e3.find((e) => e.kind === "symphony");
  assert.equal(son?.puntos, 15000, "symphony bonus");
  assert.equal(t.score - before, 3000 + 15000, "score adds arrival and bonus");
  assert.equal(t.lockLights, 0, "lamps reset after the bonus");
  assert.equal(t.stats.symphonies, 1, "bonus counted");
  reachLock(t, "cripta");
  t.newRun();
  assert.equal(t.lockLights, 0, "new game clears lamps");
}

// C) the piano table: R1 and R2 end in the side balcony lock on the left wall, which has one exit
{
  const t = new GeminiTable(read("piano"), { balls: 3, read: readPianoTable });
  for (const n of ["r1", "r2"]) assert.equal(t.rails[n]?.def.fin, "lock", `${n} ends in the lock`);
  assert.equal(t.rails.r3?.def.fin, "mesa", "r3 returns to the table");
  assert.equal(t.rails.boothLeft?.def.comeback, "lock", "boothLeft returns to the lock");
  assert.deepEqual(t.lockConf.exits, ["boothLeft"], "piano exit");
  // ride each lock rail from its mouth like a good flipper shot, then the exit down to the table
  for (const n of ["r1", "r2", "r1"]) {
    t.events.length = 0;
    t.climbWire(n, 1400);
    let lock = null;
    for (let i = 0; i < 240 * 8 && !lock; i++) {
      t.step(DT);
      lock = t.events.find((e) => e.kind === "lock");
    }
    assert.ok(lock, `${n} reaches the lock`);
    assert.equal(lock.wire, n, "lock names its rail");
    assert.equal(lock.puntos, 3000, "balcony prize");
    for (let i = 0; i < 240 * 2 && t.modo === "lock"; i++) t.step(DT);
    assert.equal(t.wire.nombre, "boothLeft", "single exit");
    for (let i = 0; i < 240 * 6 && t.modo !== "mesa"; i++) t.step(DT);
    assert.equal(t.modo, "mesa", "ball leaves the exit onto the table");
  }
  assert.equal(t.stats.symphonies, 1, "third visit gives the symphony");
}

console.log("check_booth: all good");
