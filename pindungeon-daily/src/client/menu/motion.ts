// Pure motion and layout helpers for the start menu (no DOM, so node --test can run them).

// time when the logo ball stops bouncing and starts to roll
export const SETTLE_S = 1.15;

export type DropPose = { y: number; sx: number; sy: number; spin: number; impact: boolean };

// Intro of the logo ball: it falls from h0 px above its spot, squashes on impact, bounces twice,
// settles and then its spin eases in. y is the offset from the rest spot (negative = higher).
export function dropPose(tau: number, h0: number): DropPose {
  const arc = (a: number, b: number, h: number) => {
    const p = (tau - a) / (b - a);
    return -h * 4 * p * (1 - p);
  };
  let y = 0;
  let sx = 1;
  let sy = 1;
  let impact = false;
  if (tau < 0.45) {
    // gravity, a little stretched while it falls
    const p = Math.max(0, tau) / 0.45;
    y = -h0 * (1 - p * p);
    sy = 1 + 0.15 * p;
    sx = 1 - 0.08 * p;
  } else if (tau < 0.53) {
    sx = 1.2;
    sy = 0.76;
    impact = true;
  } else if (tau < 0.83) y = arc(0.53, 0.83, 22);
  else if (tau < 0.88) {
    sx = 1.12;
    sy = 0.86;
  } else if (tau < 1.04) y = arc(0.88, 1.04, 7);
  else if (tau < SETTLE_S) {
    sx = 1.05;
    sy = 0.94;
  }
  const s = tau - SETTLE_S;
  const spin = s <= 0 ? 0 : s < 0.6 ? 2 * s * s : 2.4 * (s - 0.3);
  return { y, sx, sy, spin, impact };
}

// one ball at random; avoids repeating the previous one when there is a choice
export function pickBall(ids: readonly string[], rand: () => number, avoid: string | null = null): string | null {
  const pool = ids.length > 1 && avoid !== null ? ids.filter((id) => id !== avoid) : ids;
  if (pool.length === 0) return null;
  return pool[Math.min(pool.length - 1, Math.floor(rand() * pool.length))] ?? null;
}

// Logical canvas size: at least 400 x 320 pixel-art px, growing along whichever side has extra room.
export function logicalSize(cssW: number, cssH: number): { w: number; h: number } {
  if (cssW <= 0 || cssH <= 0) return { w: 400, h: 320 };
  const s = Math.min(cssW / 400, cssH / 320);
  return { w: Math.round(cssW / s), h: Math.round(cssH / s) };
}

export const wrapIndex = (i: number, n: number) => ((i % n) + n) % n;
