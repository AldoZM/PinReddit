import { COMBO_WINDOW } from './effects.ts';

export type BalloonShape = {
  w: number;
  h: number;
  ox: number;
  oy: number;
  fill: Uint8Array;
  ring: Int16Array;
  n: number;
};

export type BalloonStyle = { outline: string; numeral: string; label: string; shake: number };

export type BalloonRange = {
  since: number;
  word: string;
  family: 'oro' | 'naranja' | 'cyan' | 'magenta' | 'arcoiris';
  spikes: number;
  amp: number;
  shake: number;
};

// Shapes per [rank][phase] at three sizes; a rank not built yet has empty lists
export type BalloonShapes = {
  normal: BalloonShape[][];
  inflated: BalloonShape[][];
  deflated: BalloonShape[][];
  shared: Map<string, BalloonShape[]>; // phases by spikes|amplitude|size
};

export const BALLOON_CENTER = { x: 70, y: 40 };
export const BALLOON_RADII = { x: 52, y: 26 };
export const BALLOON_PHASES = 6; // precomputed spin frames per rank

// Approved rank table: mocking (lowercase), cool, then freak (uppercase from 9); stays FREAK!!! after 60
export const BALLOON_RANGES: readonly BalloonRange[] = [
  { since: 2, word: '', family: 'oro', spikes: 0, amp: 0, shake: 0 },
  { since: 3, word: 'meh...', family: 'oro', spikes: 9, amp: 0.03, shake: 0 },
  { since: 4, word: 'cute.', family: 'oro', spikes: 10, amp: 0.038, shake: 0 },
  { since: 5, word: 'okay i guess', family: 'oro', spikes: 10, amp: 0.047, shake: 0 },
  { since: 6, word: 'yawn...', family: 'oro', spikes: 10, amp: 0.056, shake: 0 },
  { since: 7, word: 'lucky shot?', family: 'oro', spikes: 11, amp: 0.064, shake: 0 },
  { since: 8, word: 'kinda ok?', family: 'oro', spikes: 11, amp: 0.073, shake: 0 },
  { since: 9, word: 'NOT BAD', family: 'naranja', spikes: 11, amp: 0.081, shake: 1 },
  { since: 10, word: 'DECENT', family: 'naranja', spikes: 12, amp: 0.089, shake: 1 },
  { since: 11, word: 'SMOOTH', family: 'naranja', spikes: 12, amp: 0.098, shake: 1 },
  { since: 12, word: 'NEAT!', family: 'naranja', spikes: 12, amp: 0.107, shake: 1 },
  { since: 13, word: 'SLICK!', family: 'cyan', spikes: 13, amp: 0.115, shake: 2 },
  { since: 14, word: 'SHARP!', family: 'cyan', spikes: 13, amp: 0.124, shake: 2 },
  { since: 15, word: 'STYLISH!', family: 'cyan', spikes: 14, amp: 0.132, shake: 2 },
  { since: 17, word: 'SLAYING!', family: 'cyan', spikes: 14, amp: 0.149, shake: 2 },
  { since: 19, word: 'ON FIRE!', family: 'cyan', spikes: 15, amp: 0.166, shake: 2 },
  { since: 21, word: 'UNSTOPPABLE', family: 'cyan', spikes: 16, amp: 0.183, shake: 2 },
  { since: 23, word: 'UNHINGED', family: 'magenta', spikes: 16, amp: 0.2, shake: 2 },
  { since: 25, word: 'FERAL!!', family: 'magenta', spikes: 17, amp: 0.2, shake: 3 },
  { since: 27, word: 'DERANGED', family: 'magenta', spikes: 18, amp: 0.2, shake: 3 },
  { since: 29, word: 'MONSTROUS', family: 'magenta', spikes: 18, amp: 0.2, shake: 3 },
  { since: 32, word: 'CURSED', family: 'arcoiris', spikes: 19, amp: 0.2, shake: 3 },
  { since: 35, word: 'FORBIDDEN', family: 'arcoiris', spikes: 21, amp: 0.2, shake: 3 },
  { since: 38, word: 'UNHOLY!!', family: 'arcoiris', spikes: 22, amp: 0.2, shake: 3 },
  { since: 41, word: 'ABYSSAL', family: 'arcoiris', spikes: 23, amp: 0.2, shake: 3 },
  { since: 44, word: 'GROTESQUE', family: 'arcoiris', spikes: 24, amp: 0.2, shake: 3 },
  { since: 48, word: 'ELDRITCH', family: 'arcoiris', spikes: 24, amp: 0.2, shake: 3 },
  { since: 52, word: 'WHAT ARE YOU', family: 'arcoiris', spikes: 24, amp: 0.2, shake: 3 },
  { since: 56, word: '???!!!', family: 'arcoiris', spikes: 24, amp: 0.2, shake: 3 },
  { since: 60, word: 'FREAK!!!', family: 'arcoiris', spikes: 24, amp: 0.2, shake: 3 },
];

// Many colors at high combo (Endesga 32), more of them in use as the combo grows
export const FRENZY_PALETTE: readonly string[] = [
  '#ff0044', '#f77622', '#fee761', '#63c74d', '#2ce8f5', '#0099db', '#b55088', '#f6757a', '#feae34', '#e43b44',
];
const FROM_COLORS = 23; // first combo with many colors

const GOLD = '#feae34';
const ORANGE = '#f77622';
const RED = '#e43b44';
const CYAN = '#2ce8f5';
const WHITE = '#ffffff';
const MAGENTA = '#ff0044';
const RAINBOW = [GOLD, ORANGE, RED, CYAN, '#63c74d'];
const NO_FRENZY = 12; // last combo with no frenzy
const BREATH = 0.05; // breathing: radii +-5 % with frenzy

const POINTS = 160; // polygon vertices
const THICKNESS = 3; // outline thickness in px

// Index of the last rank reached by this combo (0 below 2)
export function rangeIndex(combo: number): number {
  let idx = 0;
  BALLOON_RANGES.forEach((r, i) => { if (combo >= r.since) idx = i; });
  return idx;
}

// Visual frenzy 0..1: starts after 12 hits, peaks at 45
export function frenzy(combo: number): number {
  return Math.min(1, Math.max(0, (combo - NO_FRENZY) / 33));
}

// Palette colors in use: none below 23, then 4 growing to all 10 at 45
export function colorsInUse(combo: number): number {
  if (combo < FROM_COLORS) return 0;
  return Math.min(FRENZY_PALETTE.length, 4 + Math.round((6 * (combo - FROM_COLORS)) / 22));
}

// k-th color of the palette in use, wrapping (k may be negative)
export function frenzyColor(combo: number, k: number): string {
  const nc = Math.max(1, colorsInUse(combo));
  return FRENZY_PALETTE[((k % nc) + nc) % nc] ?? MAGENTA;
}

const frac = (v: number): number => v - Math.floor(v);
const tri = (u: number): number => Math.abs(frac(u) - 0.5) * 2;

function createShape({ spikes, amp }: BalloonRange, phase: number, scale: number): BalloonShape {
  const px: number[] = [];
  const py: number[] = [];
  for (let i = 0; i < POINTS; i++) {
    const t = (i / POINTS) * 2 * Math.PI;
    const r = scale + scale * amp * (tri((t * spikes) / (2 * Math.PI) + phase / BALLOON_PHASES) - 0.5) * 2;
    px.push(BALLOON_CENTER.x + BALLOON_RADII.x * r * Math.cos(t));
    py.push(BALLOON_CENTER.y + BALLOON_RADII.y * r * Math.sin(t));
  }
  // Box with a 3 px margin, clipped to x >= 0, y >= 0
  const ox = Math.max(0, Math.floor(Math.min(...px)) - THICKNESS);
  const oy = Math.max(0, Math.floor(Math.min(...py)) - THICKNESS);
  const w = Math.ceil(Math.max(...px)) + THICKNESS - ox + 1;
  const h = Math.ceil(Math.max(...py)) + THICKNESS - oy + 1;
  const fill = new Uint8Array(w * h);
  // Even-odd fill, sampling at pixel centers
  for (let y = 0; y < h; y++) {
    const yc = oy + y + 0.5;
    const xs: number[] = [];
    for (let i = 0; i < POINTS; i++) {
      const j = (i + 1) % POINTS;
      const ya = py[i] ?? 0, yb = py[j] ?? 0;
      if ((ya <= yc) !== (yb <= yc)) {
        const xa = px[i] ?? 0, xb = px[j] ?? 0;
        xs.push(xa + ((yc - ya) / (yb - ya)) * (xb - xa));
      }
    }
    xs.sort((a, b) => a - b);
    for (let k = 0; k + 1 < xs.length; k += 2) {
      const xa = xs[k] ?? 0, xb = xs[k + 1] ?? 0;
      // pixel centers ox + x + 0.5 inside [xa, xb)
      const x0 = Math.max(0, Math.ceil(xa - ox - 0.5));
      const x1 = Math.min(w, Math.ceil(xb - ox - 0.5));
      for (let x = x0; x < x1; x++) fill[y * w + x] = 1;
    }
  }
  // Manhattan distance to the nearest empty pixel (outside the box counts as empty), two passes
  const dist = new Int16Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    if (fill[i] !== 1) continue;
    const left = x > 0 ? (dist[i - 1] ?? 0) : 0;
    const up = y > 0 ? (dist[i - w] ?? 0) : 0;
    dist[i] = Math.min(left, up) + 1;
  }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) {
    const i = y * w + x;
    if (fill[i] !== 1) continue;
    const right = x < w - 1 ? (dist[i + 1] ?? 0) : 0;
    const down = y < h - 1 ? (dist[i + w] ?? 0) : 0;
    dist[i] = Math.min(dist[i] ?? 0, right + 1, down + 1);
  }
  // Outline: filled pixels with an empty pixel within Manhattan distance 3
  const edge: { x: number; y: number; a: number }[] = [];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const d = dist[y * w + x] ?? 0;
    if (d >= 1 && d <= THICKNESS) {
      const a = frac(Math.atan2(x + ox - BALLOON_CENTER.x, -(y + oy - BALLOON_CENTER.y)) / (2 * Math.PI));
      edge.push({ x, y, a });
    }
  }
  edge.sort((p, q) => p.a - q.a);
  const ring = new Int16Array(edge.length * 2);
  edge.forEach((p, i) => { ring[i * 2] = p.x; ring[i * 2 + 1] = p.y; });
  return { w, h, ox, oy, fill, ring, n: edge.length };
}

// A rank can breathe if its last combo already has frenzy (the last rank goes on forever)
const withFrenzy = (i: number): boolean => frenzy((BALLOON_RANGES[i + 1]?.since ?? Infinity) - 1) > 0;

export function rangeReady(shapes: BalloonShapes, i: number): boolean {
  return (shapes.normal[i]?.length ?? 0) > 0;
}

const key = (r: BalloonRange, scale: number): string => `${r.spikes}|${r.amp}|${scale}`;

// Spin phases of one (spikes, amplitude, size), built once and shared by every rank that uses them
function phases(shapes: BalloonShapes, r: BalloonRange, scale: number): BalloonShape[] {
  const isDone = shapes.shared.get(key(r, scale));
  if (isDone) return isDone;
  const list = Array.from({ length: BALLOON_PHASES }, (_, f) => createShape(r, f, scale));
  shapes.shared.set(key(r, scale), list);
  return list;
}

// Sizes a rank needs: ranks that never reach frenzy only use the normal one
const scales = (i: number): number[] => (withFrenzy(i) ? [1, 1 + BREATH, 1 - BREATH] : [1]);

// Builds rank i (all its sizes) if it is missing; true if it was missing
export function ensureRange(shapes: BalloonShapes, i: number): boolean {
  const r = BALLOON_RANGES[i];
  if (!r || rangeReady(shapes, i)) return false;
  const normal = phases(shapes, r, 1);
  const breathes = withFrenzy(i);
  // ranks that never reach frenzy reuse their normal shapes
  shapes.inflated[i] = breathes ? phases(shapes, r, 1 + BREATH) : normal;
  shapes.deflated[i] = breathes ? phases(shapes, r, 1 - BREATH) : normal;
  shapes.normal[i] = normal; // last: marks the rank ready
  return true;
}

// One step of the early-game build: the next missing size (its spin phases) of the next missing rank;
// the rank is linked once all its sizes exist. Returns the shapes just built ([] if it only linked
// shared ones), or null when every rank is ready
export function buildNext(shapes: BalloonShapes): BalloonShape[] | null {
  for (let i = 0; i < BALLOON_RANGES.length; i++) {
    const r = BALLOON_RANGES[i];
    if (!r || rangeReady(shapes, i)) continue;
    const missing = scales(i).filter((e) => !shapes.shared.has(key(r, e)));
    const doneOnes = missing[0] === undefined ? [] : phases(shapes, r, missing[0]);
    if (missing.length <= 1) ensureRange(shapes, i); // every size exists now: just links them
    return doneOnes;
  }
  return null;
}

// [rank][phase] at three sizes. Only ranks below frenzy (desde <= 12) are built here;
// the rest stay empty until construirSiguiente (step by step) or asegurarRango (at once) builds them
export function createBalloonShapes(): BalloonShapes {
  const empty = (): BalloonShape[][] => BALLOON_RANGES.map(() => []);
  const shapes: BalloonShapes = { normal: empty(), inflated: empty(), deflated: empty(), shared: new Map() };
  BALLOON_RANGES.forEach((r, i) => { if (r.since <= NO_FRENZY) ensureRange(shapes, i); });
  return shapes;
}

// Lit outline pixels for the remaining combo time
export function litOnes(n: number, comboTimer: number): number {
  return Math.round(n * Math.min(1, Math.max(0, comboTimer / COMBO_WINDOW)));
}

// Last quarter of the window: the outline blinks red at every rank (wins over everything)
export function redBlink(comboTimer: number, nowMs: number): boolean {
  return comboTimer / COMBO_WINDOW < 0.25 && Math.floor(nowMs / 50) % 2 === 1;
}

export function balloonStyle(combo: number, comboTimer: number, nowMs: number): BalloonStyle {
  const range = BALLOON_RANGES[rangeIndex(combo)] ?? BALLOON_RANGES[0];
  const label = range?.word ?? '';
  const shake = range?.shake ?? 0;
  let outline = GOLD, numeral = GOLD;
  switch (range?.family) {
    case 'naranja':
      outline = ORANGE; numeral = RED;
      break;
    case 'cyan':
      outline = Math.floor(nowMs / 36) % 2 === 0 ? CYAN : WHITE; numeral = CYAN;
      break;
    case 'magenta':
      outline = Math.floor(nowMs / 80) % 2 === 0 ? MAGENTA : GOLD; numeral = MAGENTA;
      break;
    case 'arcoiris':
      outline = numeral = RAINBOW[Math.floor(nowMs / 70) % RAINBOW.length] ?? GOLD;
      break;
    default:
      break;
  }
  if (redBlink(comboTimer, nowMs)) outline = RED;
  return { outline, numeral, label, shake };
}

// Number zoom: 4 on the beat, 3 normally, stepping down until it fits (min 2)
export function zoomNumber(zoom1NumberWidth: number, hitWidth: number, pulse: boolean): 2 | 3 | 4 {
  const limit = 2 * BALLOON_RADII.x - 8;
  const fits = (z: number): boolean => zoom1NumberWidth * z + 3 + hitWidth <= limit;
  if (pulse && fits(4)) return 4;
  if (fits(3)) return 3;
  return 2;
}
