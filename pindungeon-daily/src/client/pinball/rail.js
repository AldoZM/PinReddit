// PRUEBA TECNICA (se tira): la bola sobre un riel 3D. Fuera del riel la bola usa la fisica plana (planck);
// en el riel sigue una curva con altura y su velocidad sale de la gravedad a lo largo de la curva: frena al
// subir y acelera al bajar. Es la idea del riel del lanzador y del riel de borde de PinDungeon, con altura.

// Catmull-Rom centripeta muestreada; tabla de largo de arco para moverse a velocidad real.
function catmull(p0, p1, p2, p3, t) {
  const t2 = t * t;
  const t3 = t2 * t;
  const out = [];
  for (let k = 0; k < 3; k++) {
    out.push(
      0.5 *
        (2 * p1[k] +
          (-p0[k] + p2[k]) * t +
          (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
          (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
    );
  }
  return out;
}

export class RailPath {
  constructor(points, samplesPerSeg = 40) {
    const pts = [points[0], ...points, points[points.length - 1]];
    this.samples = [];
    for (let i = 1; i < pts.length - 2; i++) {
      for (let j = 0; j < samplesPerSeg; j++) {
        this.samples.push(catmull(pts[i - 1], pts[i], pts[i + 1], pts[i + 2], j / samplesPerSeg));
      }
    }
    this.samples.push(points[points.length - 1].slice());
    this.lengths = [0];
    for (let i = 1; i < this.samples.length; i++) {
      const a = this.samples[i - 1];
      const b = this.samples[i];
      this.lengths.push(this.lengths[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]));
    }
    this.length = this.lengths[this.lengths.length - 1];
  }

  // punto y tangente (unitaria) a una distancia s (px) desde la boca
  at(s) {
    s = Math.max(0, Math.min(this.length, s));
    let lo = 0;
    let hi = this.lengths.length - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (this.lengths[mid] <= s) lo = mid;
      else hi = mid;
    }
    const a = this.samples[lo];
    const b = this.samples[hi];
    const seg = this.lengths[hi] - this.lengths[lo] || 1;
    const u = (s - this.lengths[lo]) / seg;
    const p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
    const t = [(b[0] - a[0]) / seg, (b[1] - a[1]) / seg, (b[2] - a[2]) / seg];
    return { p, t };
  }
}

// Gravedad en el marco de la mesa (px/s^2): la componente sobre el plano es la de una mesa real de 6.5
// grados (~1.1 m/s^2 a esta escala) y la normal sale de esa misma inclinacion. Subir 100 px de riel cuesta
// lo mismo que subir ~ 870 px de mesa.
export const G_PLANE = 980;
// PinDungeon used 720; every speed was tuned there, so speeds scale by sqrt(g) to keep the same paths
export const G_SCALE = Math.sqrt(G_PLANE / 720);
export const TILT = (6.5 * Math.PI) / 180;
export const G_NORMAL = G_PLANE / Math.tan(TILT);
const ROLL_DAMP = 0.12 * G_SCALE; // 1/s, rozamiento del alambre

export class RailRide {
  // zCost: cuanto cuesta subir (1 = mesa real de 6.5 grados). En rampas altas se baja para que un buen tiro
  // de paleta las complete; el dibujo sigue usando la altura completa.
  // motor: rapidez fija en px/s (elevadores, tuneles): no frena ni acelera, siempre llega
  constructor(path, zCost = 1, motor = 0) {
    this.path = path;
    this.zCost = zCost;
    this.motor = motor;
    this.s = 0;
    this.v = 0; // px/s a lo largo del riel (+ = hacia la salida)
  }

  start(speedAlong) {
    this.s = 0;
    this.v = speedAlong;
  }

  // avanza; devuelve null mientras sigue en el riel, o { where: "end" | "mouth", x, y, vx, vy } al salir
  step(dt) {
    const { p, t } = this.path.at(this.s);
    // a motor drives the ball at a fixed speed; with motorHastaZ it lets go for good once the ball gets that
    // high, and the ball rolls on by itself
    if (this.motor && p[2] >= this.motorHastaZ) this.motor = 0;
    if (this.motor) this.v = this.motor;
    else {
      const a = G_PLANE * t[1] - G_NORMAL * this.zCost * t[2];
      this.v += (a - ROLL_DAMP * this.v) * dt;
    }
    this.s += this.v * dt;
    if (this.s >= this.path.length) {
      const end = this.path.at(this.path.length);
      return { where: "end", x: end.p[0], y: end.p[1], vx: this.v * end.t[0], vy: this.v * end.t[1] };
    }
    if (this.s <= 0 && this.v < 0) {
      const m = this.path.at(0);
      return { where: "mouth", x: m.p[0], y: m.p[1], vx: this.v * m.t[0], vy: this.v * m.t[1] };
    }
    return null;
  }

  position() {
    return this.path.at(this.s).p;
  }
}
