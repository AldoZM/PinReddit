// Plunger state: charge 0..1 while held (clamped at full), the release animation and the skill-shot band.
// Pure: no imports, so node --test can run it.

export type Phase = 'listo' | 'loading' | 'soltando';
export type Zone = 'low' | 'media' | 'high' | 'max' | 'skill';
export type Band = { min: number; max: number };
export type Launcher = { phase: Phase; charge: number; releasedFrom: number; tRelease: number; t: number };

export const VELOCITY = 0.5; // full charge after 2 s
export const T_RELEASE = 0.14; // release animation, s
export const DT_MAX = 0.1; // one slow frame can't skip the band
const SHAKE_FROM = 0.85;
const REBASE = -0.08; // the plunger shoots a little past rest

// Endesga 32 colors for the box next to the ball
export const ZONE_COLOR: Record<Zone, string> = {
  low: '#63c74d',
  media: '#fee761',
  high: '#f77622',
  max: '#ff0044',
  skill: '#2ce8f5',
};

export function createLauncher(): Launcher {
  return { phase: 'listo', charge: 0, releasedFrom: 0, tRelease: 0, t: 0 };
}

export function start(l: Launcher): void {
  l.phase = 'loading';
  l.charge = 0;
}

export function advance(l: Launcher, dt: number): void {
  const d = Math.min(Math.max(0, dt), DT_MAX);
  l.t += d;
  if (l.phase === 'loading') {
    l.charge = Math.min(1, l.charge + d * VELOCITY);
  } else if (l.phase === 'soltando') {
    l.tRelease = Math.min(1, l.tRelease + d / T_RELEASE);
    if (l.tRelease >= 1) l.phase = 'listo';
  }
}

// returns the charge to launch with
export function letGo(l: Launcher): number {
  const c = l.charge;
  l.phase = 'soltando';
  l.releasedFrom = c;
  l.tRelease = 0;
  l.charge = 0;
  return c;
}

export function percent(c: number): number {
  return Math.round(Math.max(0, Math.min(1, c)) * 100);
}

// on whole percents, like the physics and the display
export function inBand(c: number, f: Band | null): boolean {
  if (!f) return false;
  const p = percent(c);
  return p >= Math.round(f.min * 100) && p <= Math.round(f.max * 100);
}

export function zone(c: number, f: Band | null): Zone {
  if (inBand(c, f)) return 'skill';
  const p = percent(c);
  if (p >= 100) return 'max';
  if (p >= 71) return 'high';
  if (p >= 36) return 'media';
  return 'low';
}

// plunger head pull: 0 at rest, 1 fully pulled, slightly negative right after release
export function tug(l: Launcher): number {
  if (l.phase === 'loading') return l.charge;
  if (l.phase === 'listo') return 0;
  const u = l.tRelease;
  if (u < 0.35) return l.releasedFrom + (REBASE - l.releasedFrom) * (u / 0.35);
  const v = (u - 0.35) / 0.65;
  return REBASE * (1 - v) * (1 - v); // easeOutQuad back to rest
}

// -1..1 deterministic shake while holding above 85%
export function shake(l: Launcher): number {
  if (l.phase !== 'loading' || l.charge <= SHAKE_FROM) return 0;
  return Math.sin(l.t * 53) * ((l.charge - SHAKE_FROM) / (1 - SHAKE_FROM));
}

// what the displays show: the live charge, or the released one afterwards
export function shownCharge(l: Launcher): number {
  return l.phase === 'loading' ? l.charge : l.releasedFrom;
}
