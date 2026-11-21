// PRUEBA TECNICA: sonda sin ventana. Un bot lanza y mueve las paletas cuando la bola baja cerca de ellas.
// Mide: si el lanzamiento llega a la mesa, atorones, toques de bumper y cuantas veces sube el riel.
import { Table, PX } from "./src/physics.js";
import { FLIPPERS } from "./src/table.js";

const DT = 1 / 240;
const LAUNCHES = Number(process.argv[2] || 200);
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const t = new Table();
let launches = 0;
let stuck = 0;
let maxRailZ = 0;
let time = 0;
let hold = [0, 0];
let still = 0;
let lastP = null;
let launchedReach = 0;
let reachedTop = false;

while (launches < LAUNCHES && time < LAUNCHES * 60) {
  if (t.inLane) {
    t.launch(0.3 + 0.7 * rnd());
    launches++;
    reachedTop = false;
  }
  const p = t.ballPos();
  if (!reachedTop && p.y < 200 && p.x < 448) {
    reachedTop = true;
    launchedReach++;
  }
  maxRailZ = Math.max(maxRailZ, p.z);
  if (!t.onRail) {
    const v = t.ball.getLinearVelocity();
    FLIPPERS.forEach((f, i) => {
      const dx = p.x - f.x;
      const dy = p.y - f.y;
      const near = dy > -70 && dy < 30 && (f.right ? dx < 20 && dx > -95 : dx > -20 && dx < 95);
      if (hold[i] <= 0 && near && v.y > 0 && rnd() < 0.5) hold[i] = 0.12 + 0.1 * rnd();
    });
  }
  hold = hold.map((h, i) => {
    t.setFlipper(i, h > 0);
    return h - DT;
  });
  t.step(DT);
  time += DT;
  // atoron: la bola casi no se mueve 3 s fuera del carril
  if (lastP && !t.inLane && Math.hypot(p.x - lastP.x, p.y - lastP.y) < 0.05) {
    still += DT;
    if (still > 3) {
      stuck++;
      still = 0;
      t.resetBall();
    }
  } else still = 0;
  lastP = p;
}
const s = t.stats;
console.log(`lanzamientos: ${launches}, llegaron a la mesa: ${launchedReach}`);
console.log(`tiempo simulado: ${time.toFixed(0)} s, atorones: ${stuck}, bolas perdidas: ${s.drains}`);
console.log(`bumpers: ${s.bumperHits}`);
console.log(`riel: entradas ${s.railTries}, subidas completas ${s.railRides}, se regreso ${s.railBacks}, altura max ${maxRailZ.toFixed(0)} px`);
