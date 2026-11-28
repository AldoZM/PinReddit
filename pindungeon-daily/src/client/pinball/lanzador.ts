// Plunger state: charge 0..1 while held (clamped at full), the release animation and the skill-shot band.
// Pure: no imports, so node --test can run it.

export type Fase = 'listo' | 'cargando' | 'soltando';
export type Zona = 'baja' | 'media' | 'alta' | 'max' | 'skill';
export type Franja = { min: number; max: number };
export type Lanzador = { fase: Fase; carga: number; soltadoDesde: number; tSoltar: number; t: number };

export const VELOCIDAD = 0.5; // full charge after 2 s
export const T_SOLTAR = 0.14; // release animation, s
export const DT_MAX = 0.1; // one slow frame can't skip the band
const TEMBLOR_DESDE = 0.85;
const REBASE = -0.08; // the plunger shoots a little past rest

// Endesga 32 colors for the box next to the ball
export const COLOR_ZONA: Record<Zona, string> = {
  baja: '#63c74d',
  media: '#fee761',
  alta: '#f77622',
  max: '#ff0044',
  skill: '#2ce8f5',
};

export function crearLanzador(): Lanzador {
  return { fase: 'listo', carga: 0, soltadoDesde: 0, tSoltar: 0, t: 0 };
}

export function empezar(l: Lanzador): void {
  l.fase = 'cargando';
  l.carga = 0;
}

export function avanzar(l: Lanzador, dt: number): void {
  const d = Math.min(Math.max(0, dt), DT_MAX);
  l.t += d;
  if (l.fase === 'cargando') {
    l.carga = Math.min(1, l.carga + d * VELOCIDAD);
  } else if (l.fase === 'soltando') {
    l.tSoltar = Math.min(1, l.tSoltar + d / T_SOLTAR);
    if (l.tSoltar >= 1) l.fase = 'listo';
  }
}

// returns the charge to launch with
export function soltar(l: Lanzador): number {
  const c = l.carga;
  l.fase = 'soltando';
  l.soltadoDesde = c;
  l.tSoltar = 0;
  l.carga = 0;
  return c;
}

export function porcentaje(c: number): number {
  return Math.round(Math.max(0, Math.min(1, c)) * 100);
}

// on whole percents, like the physics and the display
export function enFranja(c: number, f: Franja | null): boolean {
  if (!f) return false;
  const p = porcentaje(c);
  return p >= Math.round(f.min * 100) && p <= Math.round(f.max * 100);
}

export function zona(c: number, f: Franja | null): Zona {
  if (enFranja(c, f)) return 'skill';
  const p = porcentaje(c);
  if (p >= 100) return 'max';
  if (p >= 71) return 'alta';
  if (p >= 36) return 'media';
  return 'baja';
}

// plunger head pull: 0 at rest, 1 fully pulled, slightly negative right after release
export function tiron(l: Lanzador): number {
  if (l.fase === 'cargando') return l.carga;
  if (l.fase === 'listo') return 0;
  const u = l.tSoltar;
  if (u < 0.35) return l.soltadoDesde + (REBASE - l.soltadoDesde) * (u / 0.35);
  const v = (u - 0.35) / 0.65;
  return REBASE * (1 - v) * (1 - v); // easeOutQuad back to rest
}

// -1..1 deterministic shake while holding above 85%
export function temblor(l: Lanzador): number {
  if (l.fase !== 'cargando' || l.carga <= TEMBLOR_DESDE) return 0;
  return Math.sin(l.t * 53) * ((l.carga - TEMBLOR_DESDE) / (1 - TEMBLOR_DESDE));
}

// what the displays show: the live charge, or the released one afterwards
export function cargaMostrada(l: Lanzador): number {
  return l.fase === 'cargando' ? l.carga : l.soltadoDesde;
}
