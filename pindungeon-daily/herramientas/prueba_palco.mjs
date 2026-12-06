// Balcony / crypt lock rules: the configurable lock of fisicaGemini.js (exits, prize, lamps, bonus)
// and, once the piano table has its balcony, the piano rails that end there.
// Uso: node herramientas/prueba_palco.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini } from "../src/client/pinball/fisicaGemini.js";
import { leerMesa } from "../src/client/pinball/mesaGemini.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;

// rides `riel` to its end, then steps until the lock fires; returns [lock event, exit rail name]
function llegarAlLock(t, riel) {
  t.events.length = 0;
  t.riel = t.rieles[riel];
  const fin = t.riel.path.at(t.riel.path.length).p;
  t.finDeRiel({ where: "end", x: fin[0], y: fin[1], vx: 0, vy: 0 });
  const evs = [...t.events];
  for (let i = 0; i < 2400 && t.modo === "lock"; i++) t.step(DT);
  return [evs, t.modo === "riel" ? t.riel.nombre : null];
}

// A) Gemini defaults: crypt lock, exits r3 then r4, 2500, no lamps
{
  const t = new MesaGemini(leer("gemini"), { bolas: 3 });
  const [e1, s1] = llegarAlLock(t, "cripta");
  const lock = e1.find((e) => e.kind === "lock");
  assert.equal(lock?.puntos, 2500, "gemini lock prize");
  assert.equal(s1, "r3", "gemini first exit");
  const [, s2] = llegarAlLock(t, "cripta");
  assert.equal(s2, "r4", "gemini second exit");
  const [e3] = llegarAlLock(t, "cripta");
  assert.ok(!e3.some((e) => e.kind === "sinfonia"), "gemini has no bonus");
}

// B) configured lock: prize, lamps, bonus and exit order come from mesa.lock
{
  const conLock = (d) => ({ ...leerMesa(d), lock: { salidas: ["r4", "r3"], premio: "palco", luces: 3, bono: "sinfonia" } });
  const t = new MesaGemini(leer("gemini"), { bolas: 3, leer: conLock });
  const [e1, s1] = llegarAlLock(t, "cripta");
  const l1 = e1.find((e) => e.kind === "lock");
  assert.equal(l1.puntos, 3000, "palco prize");
  assert.equal(l1.luces, 1, "first lamp");
  assert.equal(l1.riel, "cripta", "lock names the rail that came in");
  assert.equal(s1, "r4", "configured first exit");
  t.resetBall(); // losing a ball keeps the lamps
  assert.equal(t.lucesLock, 1, "lamps survive a lost ball");
  const [e2] = llegarAlLock(t, "cripta");
  assert.equal(e2.find((e) => e.kind === "lock").luces, 2, "second lamp");
  const antes = t.score;
  const [e3] = llegarAlLock(t, "cripta");
  const son = e3.find((e) => e.kind === "sinfonia");
  assert.equal(son?.puntos, 15000, "symphony bonus");
  assert.equal(t.score - antes, 3000 + 15000, "score adds arrival and bonus");
  assert.equal(t.lucesLock, 0, "lamps reset after the bonus");
  assert.equal(t.stats.sinfonias, 1, "bonus counted");
  llegarAlLock(t, "cripta");
  t.nuevaPartida();
  assert.equal(t.lucesLock, 0, "new game clears lamps");
}

// C) the piano table: R1 and R2 end in the side balcony lock on the left wall, which has one exit
{
  const t = new MesaGemini(leer("piano"), { bolas: 3, leer: leerMesaPiano });
  for (const n of ["r1", "r2"]) assert.equal(t.rieles[n]?.def.fin, "lock", `${n} ends in the lock`);
  assert.equal(t.rieles.r3?.def.fin, "mesa", "r3 returns to the table");
  assert.equal(t.rieles.palcoIzq?.def.regreso, "lock", "palcoIzq returns to the lock");
  assert.deepEqual(t.lockConf.salidas, ["palcoIzq"], "piano exit");
  // ride each lock rail from its mouth like a good flipper shot, then the exit down to the table
  for (const n of ["r1", "r2", "r1"]) {
    t.events.length = 0;
    t.subirRiel(n, 1400);
    let lock = null;
    for (let i = 0; i < 240 * 8 && !lock; i++) {
      t.step(DT);
      lock = t.events.find((e) => e.kind === "lock");
    }
    assert.ok(lock, `${n} reaches the lock`);
    assert.equal(lock.riel, n, "lock names its rail");
    assert.equal(lock.puntos, 3000, "balcony prize");
    for (let i = 0; i < 240 * 2 && t.modo === "lock"; i++) t.step(DT);
    assert.equal(t.riel.nombre, "palcoIzq", "single exit");
    for (let i = 0; i < 240 * 6 && t.modo !== "mesa"; i++) t.step(DT);
    assert.equal(t.modo, "mesa", "ball leaves the exit onto the table");
  }
  assert.equal(t.stats.sinfonias, 1, "third visit gives the symphony");
}

console.log("prueba_palco: todo bien");
