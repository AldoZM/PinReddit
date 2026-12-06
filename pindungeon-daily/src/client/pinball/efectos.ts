// Pure visual feedback state: combo streak, floating score pop-ups, hitstop, camera trauma,
// shader flash/pulses and one-shot new-record detection. Zero DOM or three.js imports.

export const MAX_POPUPS = 20;
export const COMBO_VENTANA = 2.4; // seconds before a combo streak expires
export const HITSTOP_GRANDE = 0.042; // ~2.5 frames at 60 fps on major awards
export const LW_LOGICO = 288;
export const LH_LOGICO = 512;

const DT_MAX = 0.1;
const MARGEN_X = 24;
const MARGEN_Y_MIN = 22;
const MARGEN_Y_MAX = 480;
const DIST_SOLAPE = 22;
const VENTANA_SOLAPE = 0.25;
const DUR_RESUMEN = 1.5;

export type TierPopup = 0 | 1 | 2 | 3;
export type NivelCombo = 'none' | 'warm' | 'hot' | 'fever';

export type Popup = {
  id: number;
  texto: string;
  sub: string | null;
  sx: number;
  sy: number;
  tier: TierPopup;
  t: number;
  dur: number;
  combo: number;
};

export type ResumenCombo = {
  hits: number;
  puntos: number;
  t: number;
  dur: number;
};

export type EventoVisual = {
  kind: string;
  puntos?: number | undefined;
  sx?: number | undefined;
  sy?: number | undefined;
  riel?: string | undefined;
  quedan?: number | undefined;
  carga?: number | undefined;
  luces?: number | undefined;
};

export type EstadoEfectos = {
  popups: Popup[];
  nextId: number;
  combo: number;
  comboTimer: number;
  comboPuntos: number;
  comboPulso: number;
  resumen: ResumenCombo | null;
  comboCerradoPendiente: boolean;
  hitstop: number;
  trauma: number;
  flash: number;
  flashColor: string;
  drainPulso: number;
  bestScore: number;
  recordRoto: boolean;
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

function conComas(n: number): string {
  return Math.floor(n)
    .toString()
    .replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

export function crearEfectos(bestScore: number): EstadoEfectos {
  return {
    popups: [],
    nextId: 1,
    combo: 0,
    comboTimer: 0,
    comboPuntos: 0,
    comboPulso: 0,
    resumen: null,
    comboCerradoPendiente: false,
    hitstop: 0,
    trauma: 0,
    flash: 0,
    flashColor: '#ffffff',
    drainPulso: 0,
    bestScore: Math.max(0, Math.floor(bestScore)),
    recordRoto: false,
  };
}

export function tierDePuntos(puntos: number, kind: string): TierPopup {
  if (kind === 'valla') return 2;
  if (kind === 'sling' || puntos < 50) return 0;
  if (puntos < 250) return 1;
  if (puntos < 1500) return 2;
  return 3;
}

export function nivelCombo(hits: number): NivelCombo {
  if (hits >= 10) return 'fever';
  if (hits >= 6) return 'hot';
  if (hits >= 3) return 'warm';
  return 'none';
}

// normalized 0..1 combo heat for board lights and torch flames
export function calorCombo(hits: number): number {
  return clamp((hits - 2) / 8, 0, 1);
}

// a 3+ combo creates a summary and raises the pending flag read by avanzarEfectos
function cerrarCombo(s: EstadoEfectos): void {
  if (s.combo >= 3) {
    s.comboCerradoPendiente = true;
    s.resumen = { hits: s.combo, puntos: s.comboPuntos, t: 0, dur: DUR_RESUMEN };
  }
  s.combo = 0;
  s.comboTimer = 0;
  s.comboPuntos = 0;
  s.comboPulso = 0;
}

function crearPopup(
  s: EstadoEfectos,
  texto: string,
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
    if (!o || o.t >= VENTANA_SOLAPE) continue;
    if (Math.hypot(o.sx - sx, o.sy - sy) < DIST_SOLAPE) {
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
    texto,
    sub,
    sx,
    sy,
    tier,
    t: 0,
    dur: DUR_TIER[tier],
    combo: s.combo,
  });
}

function subEtiqueta(ev: EventoVisual): string | null {
  // a lock with lamps is the piano balcony; Gemini's crypt has none
  if (ev.kind === 'lock') return ev.luces ? 'BALCONY!' : 'LOCK!';
  if (ev.kind === 'sinfonia') return 'SYMPHONY!';
  if (ev.kind === 'skill') return 'SKILL!';
  if (ev.kind === 'rail_out' && ev.riel === 'balcon') return 'BALCONY!';
  if (ev.kind === 'rail_out' && ev.riel === 'hotel') return 'ROOFTOP!';
  return null;
}

export function registrarEvento(
  s: EstadoEfectos,
  ev: EventoVisual
): { comboSubio: boolean } {
  let comboSubio = false;
  const puntos = ev.puntos ?? 0;

  if (ev.kind === 'drain' || ev.kind === 'game_over') {
    cerrarCombo(s);
    if (ev.kind === 'drain') s.drainPulso = 0.28;
    return { comboSubio };
  }

  if (ev.kind === 'launch') {
    const carga = ev.carga ?? 0;
    if (carga >= 0.75) s.trauma = clamp(s.trauma + 0.22, 0, 1);
    return { comboSubio };
  }

  if (ev.kind === 'rail_in' || ev.kind === 'portal') {
    s.trauma = clamp(s.trauma + 0.2, 0, 1);
    return { comboSubio };
  }

  if (ev.kind === 'valla') {
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.75;
    crearPopup(s, 'SAVED!', null, sx, sy, 2);
    s.trauma = clamp(s.trauma + 0.24, 0, 1);
    return { comboSubio };
  }

  if (puntos > 0) {
    if (ev.kind === 'sling') {
      // slings refresh an active streak timer without inflating hit count
      if (s.combo > 0) {
        s.comboTimer = COMBO_VENTANA;
        s.comboPuntos += puntos;
      }
    } else {
      s.combo += 1;
      s.comboTimer = COMBO_VENTANA;
      s.comboPuntos += puntos;
      s.comboPulso = 0.16;
      s.resumen = null;
      comboSubio = true;
    }

    const tier = tierDePuntos(puntos, ev.kind);
    const sx = ev.sx ?? LW_LOGICO / 2;
    const sy = ev.sy ?? LH_LOGICO * 0.45;
    crearPopup(s, `+${conComas(puntos)}`, subEtiqueta(ev), sx, sy, tier);

    if (tier === 3) {
      s.trauma = clamp(s.trauma + 0.55, 0, 1);
      s.flash = 0.12;
      s.flashColor =
        ev.riel === 'balcon' || ev.riel === 'hotel' ? '#fee761' : '#2ce8f5';
      if (ev.kind === 'lock' || ev.kind === 'skill' || puntos >= 2500) {
        s.hitstop = Math.max(s.hitstop, HITSTOP_GRANDE);
      }
    } else if (ev.kind === 'kickout') {
      s.trauma = clamp(s.trauma + 0.24, 0, 1);
    }
  }

  return { comboSubio };
}

export function avanzarEfectos(
  s: EstadoEfectos,
  dt: number,
  scoreActual: number
): { nuevoRecord: boolean; comboCerrado: boolean } {
  const d = clamp(dt, 0, DT_MAX);
  s.hitstop = Math.max(0, s.hitstop - d);
  s.trauma = Math.max(0, s.trauma - 4.5 * d);
  s.flash = Math.max(0, s.flash - d);
  s.drainPulso = Math.max(0, s.drainPulso - d);
  s.comboPulso = Math.max(0, s.comboPulso - d);

  if (s.combo > 0) {
    s.comboTimer = Math.max(0, s.comboTimer - d);
    if (s.comboTimer <= 0) cerrarCombo(s);
  }

  if (s.resumen) {
    s.resumen.t += d;
    if (s.resumen.t >= s.resumen.dur) s.resumen = null;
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

  const comboCerrado = s.comboCerradoPendiente;
  s.comboCerradoPendiente = false;

  let nuevoRecord = false;
  if (s.bestScore > 0 && !s.recordRoto && scoreActual > s.bestScore) {
    s.recordRoto = true;
    nuevoRecord = true;
    s.flash = Math.max(s.flash, 0.14);
    s.flashColor = '#fee761';
    s.trauma = clamp(s.trauma + 0.4, 0, 1);
  }

  return { nuevoRecord, comboCerrado };
}

// deterministic micro-shake offset in Three.js units (~1..3 logical px); exact zero at rest
export function desplazamientoCamara(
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
