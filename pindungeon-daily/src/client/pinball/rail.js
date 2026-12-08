// TECH TEST (to be thrown away): the ball on a 3D rail. Off the rail the ball uses the flat physics (planck);
// on the rail it follows a curve with height and its speed comes from gravity along the curve: it slows down
// going up and speeds up going down. It is the idea of PinDungeon's launcher rail and edge rail, with height.

// Sampled centripetal Catmull-Rom; arc length table to move at real speed.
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

  // point and (unit) tangent at a distance s (px) from the mouth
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

// Gravity in the table's frame (px/s^2): the component on the plane is that of a real table at 6.5
// degrees (~1.1 m/s^2 at this scale) and the normal comes from that same tilt. Climbing 100 px of rail costs
// the same as climbing ~ 870 px of table.
export const G_PLANE = 980;
// PinDungeon used 720; every speed was tuned there, so speeds scale by sqrt(g) to keep the same paths
export const G_SCALE = Math.sqrt(G_PLANE / 720);
export const TILT = (6.5 * Math.PI) / 180;
export const G_NORMAL = G_PLANE / Math.tan(TILT);
const ROLL_DAMP = 0.12 * G_SCALE; // 1/s, friction of the wire

export class RailRide {
  // zCost: how hard it is to climb (1 = real table at 6.5 degrees). On tall ramps it is lowered so a good flipper
  // shot completes them; the drawing still uses the full height.
  // motor: fixed speed in px/s (elevators, tunnels): does not slow down or speed up, always arrives
  constructor(path, zCost = 1, motor = 0) {
    this.path = path;
    this.zCost = zCost;
    this.motor = motor;
    this.s = 0;
    this.v = 0; // px/s along the rail (+ = toward the exit)
  }

  start(speedAlong) {
    this.s = 0;
    this.v = speedAlong;
  }

  // steps; returns null while still on the rail, or { where: "end" | "mouth", x, y, vx, vy } when leaving
  step(dt) {
    const { p, t } = this.path.at(this.s);
    // a motor drives the ball at a fixed speed; with motorHastaZ it lets go for good once the ball gets that
    // high, and the ball rolls on by itself
    if (this.motor && p[2] >= this.motorUntilZ) this.motor = 0;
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
