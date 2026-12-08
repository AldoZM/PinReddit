// Liquid inside a glass ball: port of PinDungeon juego/src/liquid.lua.
// The surface tilts toward the apparent gravity with a damped spring, small waves fade out
// and bubbles rise against the gravity. Ball units: x right, y down (toward the flippers), radius 1.

export type Bubble = { x: number; y: number; v: number };
export type Floater = { shape: string; cols: [string, string]; off: number; pos: number };
export type LiquidSpec = { fill: number; ramp: [string, string, string, string]; floaters: Floater[] };
export type Liquid = {
  spec: LiquidSpec;
  theta: number;
  omega: number;
  amp: number;
  phase: number;
  d0: number;
  seed: number;
  bubbles: Bubble[];
  fl: number;
};

const K = 70;
const C = 5.5;
const WAVE_DECAY = 2.6;
const WAVE_K = 4.5;
const WAVE_W = 11;
const TILT_Z = 0.55;
const ACC_SHARE = 0.6;
const MAX_AMP = 0.22;
const MAX_DT = 0.05;
const TILT_K = Math.sqrt(1 - TILT_Z * TILT_Z);

// Things floating in the liquid: '#' first color, 'o' second color, '.' clear (ballrender.lua)
export const SHAPES: Record<string, readonly string[]> = {
  skull: ['.###.', '#o#o#', '#####', '.#.#.'],
  dagger: ['....#', '...#.', '..#..', 'oo...', 'o....'],
  coin: ['.##.', '#oo#', '#oo#', '.##.'],
  pearl: ['.#.', '#o#', '.#.'],
  wisp: ['.#.', '###', '#o#', '#.#'],
  soul: ['.#.', '#o#', '.#.'],
  // balls made for PinDungeon Daily (herramientas/bolas_nuevas.py)
  tri: ['#####', '.#o#.', '..#..'],
  pine: ['..#..', '.###.', '..#..', '.###.', '#####', '..o..'],
  fish: ['.##..#', '#o####', '.##..#'],
  blob: ['.##.', '####', '####', '.##.'],
  bug: ['#...#', '.###.', '#ooo#', '.###.', '#...#'],
};

// One shape pixel is 1/16 of the radius, as in the 32 px ball of PinDungeon
const SHAPE_PX = 1 / 16;

// xorshift, same sequence as the Lua version
const rand = (l: Liquid): number => {
  let x = l.seed | 0;
  x ^= x << 13;
  x ^= x >>> 17;
  x ^= x << 5;
  l.seed = x;
  return (((x % 100000) + 100000) % 100000) / 100000;
};

// Plane distance from the center so the liquid fills `fill` of the sphere (spherical cap)
export const level = (fill: number): number => {
  let lo = -1;
  let hi = 1;
  for (let i = 0; i < 40; i++) {
    const d = (lo + hi) / 2;
    const h = 1 - d;
    if ((h * h * (3 - h)) / 4 > fill) lo = d;
    else hi = d;
  }
  return (lo + hi) / 2;
};

export const createLiquid = (spec: LiquidSpec, seed = 1): Liquid => {
  let s = seed % 2147483647;
  if (s === 0) s = 1;
  return { spec, theta: 0, omega: 0, amp: 0, phase: 0, d0: level(spec.fill), seed: s, bubbles: [], fl: 0 };
};

// Gravity direction (gx, gy) and the surface direction (px, py)
export const dirs = (l: Liquid): [gx: number, gy: number, px: number, py: number] => {
  const gx = Math.sin(l.theta);
  const gy = Math.cos(l.theta);
  return [gx, gy, gy, -gx];
};

const depth3 = (l: Liquid, x: number, y: number, z: number): number => {
  const [gx, gy, px, py] = dirs(l);
  const s = x * px + y * py;
  return x * gx * TILT_K + y * gy * TILT_K - z * TILT_Z - l.d0 + l.amp * Math.sin(WAVE_K * s + l.phase);
};

// What the view ray meets through the glass at (qx, qy): the body seen through the front,
// the top surface seen from above, or null for air
export const look = (l: Liquid, qx: number, qy: number): { kind: 'body' | 'top'; depth: number } | null => {
  const r2 = qx * qx + qy * qy;
  if (r2 >= 1) return null;
  const zs = Math.sqrt(1 - r2);
  const df = depth3(l, qx, qy, zs);
  if (df > 0) return { kind: 'body', depth: df };
  const db = depth3(l, qx, qy, -zs);
  if (db > 0) return { kind: 'top', depth: db };
  return null;
};

const depth = (l: Liquid, qx: number, qy: number): number => look(l, qx, qy)?.depth ?? -1;

// ax, ay: ball acceleration (px/s2); g: table gravity; kick: extra wave from a hit
export const stepLiquid = (l: Liquid, ax: number, ay: number, dt: number, g: number, kick = 0): void => {
  const h = Math.min(Math.max(dt, 0), MAX_DT);
  const gx = -ax * ACC_SHARE;
  const gy = g - ay * ACC_SHARE;
  const target = Math.atan2(gx, gy);
  const tau = 2 * Math.PI;
  const err = ((((target - l.theta + Math.PI) % tau) + tau) % tau) - Math.PI;
  l.omega += (K * err - C * l.omega) * h;
  l.theta += l.omega * h;
  l.amp = Math.min(MAX_AMP, l.amp * Math.exp(-WAVE_DECAY * h) + kick + Math.abs(l.omega) * 0.004 * h * 60);
  l.phase += WAVE_W * h;
  const [dgx, dgy, px, py] = dirs(l);
  if (rand(l) < h * 7) {
    const s = (rand(l) - 0.5) * 1.2;
    l.bubbles.push({ x: dgx * 0.8 + px * s, y: dgy * 0.8 + py * s, v: 0.6 + rand(l) * 0.5 });
  }
  l.bubbles = l.bubbles.filter((b) => {
    const wob = Math.sin(l.phase + b.v * 9) * 0.15 * h;
    b.x = b.x - dgx * b.v * h - px * wob;
    b.y = b.y - dgy * b.v * h - py * wob;
    return depth(l, b.x, b.y) > 0.06 && b.x * b.x + b.y * b.y < 0.9;
  });
  if (l.spec.floaters.length > 0) l.fl += (l.omega * 0.06 - l.fl * 2) * h;
};

// Drives the liquid from the ball's velocity (px/s) frame by frame, as PinDungeon's ball.lua does with the
// physics body: acceleration from the velocity change and a wave kick on a hit
export type Drive = { vx: number; vy: number; ok: boolean };
export const createDrive = (): Drive => ({ vx: 0, vy: 0, ok: false });

export function driveStep(d: Drive, vx: number, vy: number, dt: number): { ax: number; ay: number; kick: number } {
  const first = !d.ok || dt <= 0;
  const dvx = vx - d.vx;
  const dvy = vy - d.vy;
  d.vx = vx;
  d.vy = vy;
  d.ok = true;
  if (first) return { ax: 0, ay: 0, kick: 0 };
  const dv = Math.hypot(dvx, dvy);
  return { ax: dvx / dt, ay: dvy / dt, kick: dv > 150 ? Math.min(0.12, dv / 5000) : 0 };
}

// Center of a floating thing, in ball units
export const floaterPos = (l: Liquid, f: Floater): [x: number, y: number] => {
  const [gx, gy, px, py] = dirs(l);
  const s = l.fl + f.off + 0.18 * Math.sin(l.phase * 0.21 + f.off * 5);
  return [gx * f.pos + px * s, gy * f.pos + py * s];
};

// Bubbles (ramp[0]) and the pixels of the floating things, in ball units
export const liquidDots = (l: Liquid): { x: number; y: number; color: string }[] => {
  const out: { x: number; y: number; color: string }[] = l.bubbles.map((b) => ({
    x: b.x,
    y: b.y,
    color: l.spec.ramp[0],
  }));
  for (const f of l.spec.floaters) {
    const rows = SHAPES[f.shape];
    if (!rows) continue;
    const [fx, fy] = floaterPos(l, f);
    const h = rows.length;
    rows.forEach((row, r) => {
      const w = row.length;
      for (let c = 0; c < w; c++) {
        const ch = row[c];
        if (ch === '.' || ch === undefined) continue;
        out.push({
          x: fx + (c + 0.5 - w / 2) * SHAPE_PX,
          y: fy + (r + 0.5 - h / 2) * SHAPE_PX,
          color: ch === '#' ? f.cols[0] : f.cols[1],
        });
      }
    });
  }
  return out;
};

// Normal pointing into the liquid, in three.js world axes (X = table x, Y = up, Z = table y)
export const surfaceNormal = (l: Liquid): [x: number, y: number, z: number] => {
  const [gx, gy, px, py] = dirs(l);
  const w = l.amp * Math.sin(l.phase) * 0.5;
  const x = gx * TILT_K + px * w;
  const y = -TILT_Z;
  const z = gy * TILT_K + py * w;
  const n = Math.hypot(x, y, z);
  return [x / n, y / n, z / n];
};

// Radius of the surface disc of a unit sphere cut at distance d from the center
export const capRadius = (d: number): number => (Math.abs(d) >= 1 ? 0 : Math.sqrt(1 - d * d));
