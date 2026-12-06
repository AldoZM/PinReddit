// Sonda sin ventana de la mesa de Gemini. Un bot lanza y mueve las paletas cuando la bola baja cerca.
// Mide: lanzamientos que llegan a la mesa, atorones (y donde), por donde se pierden las bolas, rampas
// completas y regresos, bumpers, slingshots, blancos y kickouts.
// Uso: node herramientas/sim_gemini.mjs [LANZAMIENTOS] [gemini|nocturna|ciberciudad|espacio|templo|piano]
import { readFileSync } from "fs";
import { MesaGemini, PX } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

// reader of each table (gemini uses the default one)
const LECTORES = { nocturna: leerMesaNocturna, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, piano: leerMesaPiano };

const MAPA = process.argv[3] || "gemini";
const datos = JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${MAPA}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;
const LAUNCHES = Number(process.argv[2] || 200);
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

const t = new MesaGemini(datos, { bolas: Infinity, leer: LECTORES[MAPA] });
// como llega la bola a cada boca: rapidez a lo largo del riel (px/s) y direccion (grados, 90 = hacia arriba)
const bocas = Object.fromEntries(Object.entries(t.rieles).filter(([, r]) => r.def.boca).map(([n]) => [n, []]));
const entrarBoca = t.entrarBoca.bind(t);
t.entrarBoca = (n) => {
  const v = t.ball.getLinearVelocity();
  const { t: tg } = t.rieles[n].path.at(0);
  const along = (v.x * PX * tg[0] + v.y * PX * tg[1]) / Math.hypot(tg[0], tg[1]);
  bocas[n].push([Math.round(along), Math.round((Math.atan2(-v.y, v.x) * 180) / Math.PI)]);
  entrarBoca(n);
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
const drains = { izq: 0, centro: 0, der: 0 };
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
  if (!reachedTop && p.y < 200 * 1.28 && p.x < mesa.carrilX) {
    reachedTop = true;
    reach++;
  }
  if (t.modo === "mesa") {
    const v = t.ball.getLinearVelocity();
    mesa.paletas.forEach((f, i) => {
      const dx = p.x - f.x;
      const dy = p.y - f.y;
      const near = dy > -80 && dy < 35 && (f.right ? dx < 20 && dx > -f.largo - 20 : dx > -20 && dx < f.largo + 20);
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
    drains[x < 124 ? "izq" : x > 276 ? "der" : "centro"]++;
  }
  time += DT;
  // atoron: la bola casi no se mueve 3 s en la mesa, fuera del carril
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
console.log(`lanzamientos: ${launches}, llegaron a la mesa: ${reach}, tiempo simulado: ${time.toFixed(0)} s`);
console.log(`atorones: ${stuck} ${stuckAt.slice(0, 12).join(" ")}`);
console.log(`bolas perdidas: ${s.drains} (por la izquierda ${drains.izq}, centro ${drains.centro}, derecha ${drains.der})`);
const rampas = Object.keys(bocas).map((n) => `${n}: ${s[n]} completas de ${s[n + "Intentos"]} toques`).join(" | ");
console.log(`rampas: ${rampas} | regresos: ${s.regresos} | altura max ${(maxZ / 1.28).toFixed(0)}`);
const otros = Object.entries(t.rieles).filter(([, r]) => !r.def.boca).map(([n]) => `${n} ${s[n]}`);
console.log(`rieles sin boca: ${otros.join(", ")} | portales: ${(t.mesa.portales ?? []).map((p) => `${p.nombre} ${s[p.nombre]}`).join(", ") || "ninguno"}`);
for (const [n, a] of Object.entries(bocas)) {
  const buenas = a.filter(([al]) => al >= 300).length;
  console.log(`boca ${n}: ${a.length} toques, ${buenas} con rapidez >= 300 a lo largo; primeros: ${JSON.stringify(a.slice(0, 14))}`);
}
console.log(`empujones automaticos: ${nudges} ${JSON.stringify(Object.entries(nudgeAt).sort((a, b) => b[1] - a[1]).slice(0, 6))}`);
console.log(`puntos: ${t.score} (${Math.round(t.score / Math.max(1, launches))} por bola)`);
console.log(`bumpers: ${s.bumpers}, slingshots: ${s.slings}, blancos: ${s.blancos}, kickouts: ${s.kickouts}`);
const alLock = Object.entries(t.rieles).filter(([, r]) => r.def.fin === "lock").map(([n]) => n);
if (alLock.length) {
  const salidas = t.lockConf.salidas.map((n) => `${n} ${s[n] ?? 0}`).join(", ");
  console.log(`lock: ${alLock.reduce((a, n) => a + s[n], 0)} llegadas (${alLock.map((n) => `${n} ${s[n]}`).join(", ")}) | salidas: ${salidas} | reintentos: ${s.lockReintentos ?? 0} | sinfonias: ${s.sinfonias}`);
}
