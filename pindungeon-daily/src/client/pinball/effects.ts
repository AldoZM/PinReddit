// Pure visual feedback state: combo streak, floating score pop-ups, hitstop, camera trauma,
// shader flash/pulses and one-shot new-record detection. Zero DOM or three.js imports.

export const MAX_POPUPS = 20;
export const COMBO_WINDOW = 2.4; // seconds before a combo streak expires
export const BIG_HITSTOP = 0.042; // ~2.5 frames at 60 fps on major awards
export const LW_LOGICO = 288;
export const LH_LOGICO = 512;

const DT_MAX = 0.1;
const MARGEN_X = 24;
const MARGEN_Y_MIN = 22;
const MARGEN_Y_MAX = 480;
const OVERLAP_DIST = 22;
const OVERLAP_WINDOW = 0.25;
const SUMMARY_DUR = 1.5;

export type TierPopup = 0 | 1 | 2 | 3;
export type ComboLevel = 'none' | 'warm' | 'hot' | 'fever';

export type Popup = {
  id: number;
  text: string;
  sub: string | null;
  sx: number;
  sy: number;
  tier: TierPopup;
  t: number;
  dur: number;
  combo: number;
};

export type ComboSummary = {
  hits: number;
  puntos: number;
  t: number;
  dur: number;
};

export type VisualEvent = {
  kind: string;
  puntos?: number | undefined;
  sx?: number | undefined;
  sy?: number | undefined;
  wire?: string | undefined;
  remaining?: number | undefined;
  charge?: number | undefined;
  lights?: number | undefined;
};

export type EffectsState = {
  popups: Popup[];
  nextId: number;
  combo: number;
  comboTimer: number;
  comboPoints: number;
  comboPulse: number;
  summary: ComboSummary | null;
  comboClosedPending: boolean;
  hitstop: number;
  trauma: number;
  flash: number;
  flashColor: string;
  drainPulse: number;
  bestScore: number;
  recordBroken: boolean;
};

const DUR_TIER: Record<TierPopup, number> = {
  0: 0.42,
  1: 0.62,
  2: 0.85,
  3: 1.15,
};

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function withCommas(n: number): string {
  return Math.floor(n)
    .toString()
    .replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

export function createEffects(bestScore: number): EffectsState {
  return {
    popups: [],
    nextId: 1,
    combo: 0,
    comboTimer: 0,
    comboPoints: 0,
    comboPulse: 0,
    summary: null,
    comboClosedPending: false,
    hitstop: 0,
    trauma: 0,
    flash: 0,
    flashColor: '#ffffff',
    drainPulse: 0,
    bestScore: Math.max(0, Math.floor(bestScore)),
    recordBroken: false,
  };
}

export function pointsTier(puntos: number, kind: string): TierPopup {
  if (kind === 'gate') return 2;
  if (kind === 'sling' || puntos < 50) return 0;
  if (puntos < 250) return 1;
  if (puntos < 1500) return 2;
  return 3;
}

export function comboLevel(hits: number): ComboLevel {
  if (hits >= 10) return 'fever';
  if (hits >= 6) return 'hot';
  if (hits >= 3) return 'warm';
  return 'none';
}

// normalized 0..1 combo heat for board lights and torch flames
export function comboHeat(hits: number): number {
  return clamp((hits - 2) / 8, 0, 1);
}

// a 3+ combo creates a summary and raises the pending flag read by avanzarEfectos
function closeCombo(s: EffectsState): void {
  if (s.combo >= 3) {
    s.comboClosedPending = true;
    s.summary = { hits: s.combo, puntos: s.comboPoints, t: 0, dur: SUMMARY_DUR };
  }
  s.combo = 0;
  s.comboTimer = 0;
  s.comboPoints = 0;
  s.comboPulse = 0;
}

function createPopup(
  s: EffectsState,
  text: string,
  sub: string | null,
  sxRaw: number,
  syRaw: number,
  tier: TierPopup
): void {
  let sx = sxRaw;
  let sy = syRaw;
  // nudge new pop-up aside if a recent one occupies the same spot
  for (let i = s.popups.length - 1; i >= 0; i--) {
    const o = s.popups[i];
    if (!o || o.t >= OVERLAP_WINDOW) continue;
    if (Math.hypot(o.sx - sx, o.sy - sy) < OVERLAP_DIST) {
      sx += s.nextId % 2 === 0 ? 14 : -14;
      sy -= 10;
      break;
    }
  }
  sx = clamp(sx, MARGEN_X, LW_LOGICO - MARGEN_X);
  sy = clamp(sy, MARGEN_Y_MIN, MARGEN_Y_MAX);

  if (s.popups.length >= MAX_POPUPS) s.popups.shift();
  s.popups.push({
    id: s.nextId++,
    text,
    sub,
    sx,
    sy,
    tier,
    t: 0,
    dur: DUR_TIER[tier],
    combo: s.combo,
  });
}

function subLabel(ev: VisualEvent): string | null {
  // a lock with lamps is the piano balcony; Gemini's crypt has none
  if (ev.kind === 'lock') return ev.lights ? 'BALCONY!' : 'LOCK!';
  if (ev.kind === 'symphony') return 'SYMPHONY!';
  if (ev.kind === 'skill') return 'SKILL!';
  if (ev.kind === 'rail_out' && ev.wire === 'balcon') return 'BALCONY!';
  if (ev.kind === 'rail_out' && ev.wire === 'hotel') return 'ROOFTOP!';
  return null;
}

export function registerEvent(
  s: EffectsState,
  ev: VisualEvent
): { comboRose: boolean } {
  let comboRose = false;
  const puntos = ev.puntos ?? 0;

  if (ev.kind === 'drain' || ev.kind === 'game_over') {
    closeCombo(s);
    if (ev.kind === 'drain') s.drainPulse = 0.28;
    return { comboRose };
  }

  if (ev.kind === 'launch') {
    const charge = ev.charge ?? 0;
    if (charge >= 0.75) s.trauma = clamp(s.trauma + 0.22, 0, 1);
    return { comboRose };
  }

  if (ev.kind === 'rail_in' || ev.kind === 'portal') {
    s.trauma = clamp(s.trauma + 0.2, 0, 1);
    return { comboRose };
  }

  if (ev.kind === 'gate') {
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.75;
    createPopup(s, 'SAVED!', null, sx, sy, 2);
    s.trauma = clamp(s.trauma + 0.24, 0, 1);
    return { comboRose };
  }

  if (puntos > 0) {
    if (ev.kind === 'sling') {
      // slings refresh an active streak timer without inflating hit count
      if (s.combo > 0) {
        s.comboTimer = COMBO_WINDOW;
        s.comboPoints += puntos;
      }
    } else {
      s.combo += 1;
      s.comboTimer = COMBO_WINDOW;
      s.comboPoints += puntos;
      s.comboPulse = 0.16;
      s.summary = null;
      comboRose = true;
    }

    const tier = pointsTier(puntos, ev.kind);
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.45;
    createPopup(s, `+${withCommas(puntos)}`, subLabel(ev), sx, sy, tier);

    if (tier === 3) {
      s.trauma = clamp(s.trauma + 0.55, 0, 1);
      s.flash = 0.12;
      s.flashColor =
        ev.wire === 'balcon' || ev.wire === 'hotel' ? '#fee761' : '#2ce8f5';
      if (ev.kind === 'lock' || ev.kind === 'skill' || puntos >= 2500) {
        s.hitstop = Math.max(s.hitstop, BIG_HITSTOP);
      }
    } else if (ev.kind === 'kickout') {
      s.trauma = clamp(s.trauma + 0.24, 0, 1);
    }
  }

  return { comboRose };
}

export function advanceEffects(
  s: EffectsState,
  dt: number,
  currentScore: number
): { newRecord: boolean; comboClosed: boolean } {
  const d = clamp(dt, 0, DT_MAX);
  s.hitstop = Math.max(0, s.hitstop - d);
  s.trauma = Math.max(0, s.trauma - 4.5 * d);
  s.flash = Math.max(0, s.flash - d);
  s.drainPulse = Math.max(0, s.drainPulse - d);
  s.comboPulse = Math.max(0, s.comboPulse - d);

  if (s.combo > 0) {
    s.comboTimer = Math.max(0, s.comboTimer - d);
    if (s.comboTimer <= 0) closeCombo(s);
  }

  if (s.summary) {
    s.summary.t += d;
    if (s.summary.t >= s.summary.dur) s.summary = null;
  }

  // compact live pop-ups in place
  let w = 0;
  for (let i = 0; i < s.popups.length; i++) {
    const p = s.popups[i];
    if (!p) continue;
    p.t += d;
    if (p.t < p.dur) s.popups[w++] = p;
  }
  s.popups.length = w;

  const comboClosed = s.comboClosedPending;
  s.comboClosedPending = false;

  let newRecord = false;
  if (s.bestScore > 0 && !s.recordBroken && currentScore > s.bestScore) {
    s.recordBroken = true;
    newRecord = true;
    s.flash = Math.max(s.flash, 0.14);
    s.flashColor = '#fee761';
    s.trauma = clamp(s.trauma + 0.4, 0, 1);
  }

  return { newRecord, comboClosed };
}

// deterministic micro-shake offset in Three.js units (~1..3 logical px); exact zero at rest
export function cameraOffset(
  trauma: number,
  t: number
): { x: number; y: number; z: number } {
  if (trauma <= 0) return { x: 0, y: 0, z: 0 };
  const amp = trauma * trauma * 6;
  return {
    x: Math.sin(t * 73) * amp,
    y: Math.cos(t * 61) * amp * 0.6,
    z: Math.sin(t * 89) * amp * 0.5,
  };
}
