// Windowless probe of the Gemini table. A bot launches and moves the flippers when the ball comes down near them.
// Measures: launches that reach the table, stuck spots (and where), where the balls are lost, ramps
// completas y regresos, bumpers, slingshots, blancos y kickouts.
// Uso: node tools/sim_table.mjs [LANZAMIENTOS] [gemini|nocturna|ciberciudad|espacio|templo|piano]
import { readFileSync } from "fs";
import { GeminiTable, PX } from "../src/client/pinball/tablePhysics.js";
import { readNightCityTable } from "../src/client/pinball/nightCityTable.js";
import { readAgyTable } from "../src/client/pinball/agyTable.js";
import { readPianoTable } from "../src/client/pinball/pianoTable.js";

// reader of each table (gemini uses the default one)
const READERS = { nocturna: readNightCityTable, ciberciudad: readAgyTable, espacio: readAgyTable, templo: readAgyTable, piano: readPianoTable };

const MAP = process.argv[3] || "gemini";
const payload = JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${MAP}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;
const LAUNCHES = Number(process.argv[2] || 200);
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

const t = new GeminiTable(payload, { balls: Infinity, read: READERS[MAP] });
// how the ball reaches each mouth: speed along the rail (px/s) and direction (degrees, 90 = up)
const mouths = Object.fromEntries(Object.entries(t.rails).filter(([, r]) => r.def.mouth).map(([n]) => [n, []]));
const enterMouth = t.enterMouth.bind(t);
t.enterMouth = (n) => {
  const v = t.ball.getLinearVelocity();
  const { t: tg } = t.rails[n].path.at(0);
  const along = (v.x * PX * tg[0] + v.y * PX * tg[1]) / Math.hypot(tg[0], tg[1]);
  mouths[n].push([Math.round(along), Math.round((Math.atan2(-v.y, v.x) * 180) / Math.PI)]);
  enterMouth(n);
};
const mesa = t.mesa;
let launches = 0;
let reach = 0;
let reachedTop = false;
let stuck = 0;
const stuckAt = [];
let time = 0;
let hold = [0, 0];
let still = 0;
let lastP = null;
let lastPlay = null;
const drains = { leftSide: 0, center: 0, rightSide: 0 };
let maxZ = 0;
let nudges = 0;
const nudgeAt = {};

while (launches < LAUNCHES && time < LAUNCHES * 60) {
  if (t.inLane && t.modo === "mesa") {
    t.launch(0.3 + 0.7 * rnd());
    launches++;
    reachedTop = false;
  }
  const p = t.ballPos();
  maxZ = Math.max(maxZ, p.z);
  if (!reachedTop && p.y < 200 * 1.28 && p.x < mesa.laneX) {
    reachedTop = true;
    reach++;
  }
  if (t.modo === "mesa") {
    const v = t.ball.getLinearVelocity();
    mesa.flipperDefs.forEach((f, i) => {
      const dx = p.x - f.x;
      const dy = p.y - f.y;
      const near = dy > -80 && dy < 35 && (f.right ? dx < 20 && dx > -f.span - 20 : dx > -20 && dx < f.span + 20);
      if (hold[i] <= 0 && near && v.y > 0 && rnd() < 0.5) hold[i] = 0.12 + 0.1 * rnd();
    });
    if (p.y < mesa.alto) lastPlay = p;
  }
  hold = hold.map((h, i) => {
    t.setFlipper(i, h > 0);
    return h - DT;
  });
  const drainsBefore = t.stats.drains;
  t.step(DT);
  for (const e of t.events.splice(0)) {
    if (e.kind !== "nudge") continue;
    nudges++;
    const q = t.ballPos();
    const k = `(${Math.round(q.x / 1.28 / 10) * 10},${Math.round(q.y / 1.28 / 10) * 10})`;
    nudgeAt[k] = (nudgeAt[k] || 0) + 1;
  }
  if (t.stats.drains > drainsBefore && lastPlay) {
    const x = lastPlay.x / 1.28;
    drains[x < 124 ? "leftSide" : x > 276 ? "rightSide" : "center"]++;
  }
  time += DT;
  // stuck: the ball barely moves for 3 s on the table, outside the lane
  if (t.modo === "mesa" && lastP && !t.inLane && Math.hypot(p.x - lastP.x, p.y - lastP.y) < 0.05) {
    still += DT;
    if (still > 3) {
      stuck++;
      stuckAt.push(`(${(p.x / 1.28).toFixed(0)},${(p.y / 1.28).toFixed(0)})`);
      still = 0;
      t.resetBall();
    }
  } else still = 0;
  lastP = p;
}
const s = t.stats;
console.log(`lanzamientos: ${launches}, reached the table: ${reach}, tiempo simulado: ${time.toFixed(0)} s`);
console.log(`atorones: ${stuck} ${stuckAt.slice(0, 12).join(" ")}`);
console.log(`balls lost: ${s.drains} (on the left ${drains.leftSide}, center ${drains.center}, right ${drains.rightSide})`);
const ramps = Object.keys(mouths).map((n) => `${n}: ${s[n]} complete out of ${s[n + "Attempts"]} toques`).join(" | ");
console.log(`rampas: ${ramps} | regresos: ${s.comebacks} | altura max ${(maxZ / 1.28).toFixed(0)}`);
const others = Object.entries(t.rails).filter(([, r]) => !r.def.mouth).map(([n]) => `${n} ${s[n]}`);
console.log(`rails without a mouth: ${others.join(", ")} | portales: ${(t.mesa.portals ?? []).map((p) => `${p.nombre} ${s[p.nombre]}`).join(", ") || "none"}`);
for (const [n, a] of Object.entries(mouths)) {
  const good = a.filter(([al]) => al >= 300).length;
  console.log(`boca ${n}: ${a.length} toques, ${good} with speed >= 300 along it; first ones: ${JSON.stringify(a.slice(0, 14))}`);
}
console.log(`empujones automaticos: ${nudges} ${JSON.stringify(Object.entries(nudgeAt).sort((a, b) => b[1] - a[1]).slice(0, 6))}`);
console.log(`points: ${t.score} (${Math.round(t.score / Math.max(1, launches))} per ball)`);
console.log(`bumpers: ${s.bumpers}, slingshots: ${s.slings}, blancos: ${s.targets}, kickouts: ${s.kickouts}`);
const alLock = Object.entries(t.rails).filter(([, r]) => r.def.fin === "lock").map(([n]) => n);
if (alLock.length) {
  const exits = t.lockConf.exits.map((n) => `${n} ${s[n] ?? 0}`).join(", ");
  console.log(`lock: ${alLock.reduce((a, n) => a + s[n], 0)} llegadas (${alLock.map((n) => `${n} ${s[n]}`).join(", ")}) | salidas: ${exits} | reintentos: ${s.lockRetries ?? 0} | sinfonias: ${s.symphonies}`);
}
