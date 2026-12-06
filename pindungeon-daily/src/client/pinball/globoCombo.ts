import { COMBO_VENTANA } from './efectos.ts';

export type FormaGlobo = {
  w: number;
  h: number;
  ox: number;
  oy: number;
  relleno: Uint8Array;
  anillo: Int16Array;
  n: number;
};

export type EstiloGlobo = { contorno: string; numero: string; etiqueta: string; temblor: number };

export type RangoGlobo = {
  desde: number;
  palabra: string;
  familia: 'oro' | 'naranja' | 'cian' | 'magenta' | 'arcoiris';
  picos: number;
  amp: number;
  temblor: number;
};

// Shapes per [rank][phase] at three sizes; a rank not built yet has empty lists
export type FormasGlobo = {
  normal: FormaGlobo[][];
  inflada: FormaGlobo[][];
  desinflada: FormaGlobo[][];
  compartidas: Map<string, FormaGlobo[]>; // phases by spikes|amplitude|size
};

export const CENTRO_GLOBO = { x: 70, y: 40 };
export const RADIOS_GLOBO = { x: 52, y: 26 };
export const FASES_GLOBO = 6; // precomputed spin frames per rank

// Approved rank table: mocking (lowercase), cool, then freak (uppercase from 9); stays FREAK!!! after 60
export const RANGOS_GLOBO: readonly RangoGlobo[] = [
  { desde: 2, palabra: '', familia: 'oro', picos: 0, amp: 0, temblor: 0 },
  { desde: 3, palabra: 'meh...', familia: 'oro', picos: 9, amp: 0.03, temblor: 0 },
  { desde: 4, palabra: 'cute.', familia: 'oro', picos: 10, amp: 0.038, temblor: 0 },
  { desde: 5, palabra: 'okay i guess', familia: 'oro', picos: 10, amp: 0.047, temblor: 0 },
  { desde: 6, palabra: 'yawn...', familia: 'oro', picos: 10, amp: 0.056, temblor: 0 },
  { desde: 7, palabra: 'lucky shot?', familia: 'oro', picos: 11, amp: 0.064, temblor: 0 },
  { desde: 8, palabra: 'kinda ok?', familia: 'oro', picos: 11, amp: 0.073, temblor: 0 },
  { desde: 9, palabra: 'NOT BAD', familia: 'naranja', picos: 11, amp: 0.081, temblor: 1 },
  { desde: 10, palabra: 'DECENT', familia: 'naranja', picos: 12, amp: 0.089, temblor: 1 },
  { desde: 11, palabra: 'SMOOTH', familia: 'naranja', picos: 12, amp: 0.098, temblor: 1 },
  { desde: 12, palabra: 'NEAT!', familia: 'naranja', picos: 12, amp: 0.107, temblor: 1 },
  { desde: 13, palabra: 'SLICK!', familia: 'cian', picos: 13, amp: 0.115, temblor: 2 },
  { desde: 14, palabra: 'SHARP!', familia: 'cian', picos: 13, amp: 0.124, temblor: 2 },
  { desde: 15, palabra: 'STYLISH!', familia: 'cian', picos: 14, amp: 0.132, temblor: 2 },
  { desde: 17, palabra: 'SLAYING!', familia: 'cian', picos: 14, amp: 0.149, temblor: 2 },
  { desde: 19, palabra: 'ON FIRE!', familia: 'cian', picos: 15, amp: 0.166, temblor: 2 },
  { desde: 21, palabra: 'UNSTOPPABLE', familia: 'cian', picos: 16, amp: 0.183, temblor: 2 },
  { desde: 23, palabra: 'UNHINGED', familia: 'magenta', picos: 16, amp: 0.2, temblor: 2 },
  { desde: 25, palabra: 'FERAL!!', familia: 'magenta', picos: 17, amp: 0.2, temblor: 3 },
  { desde: 27, palabra: 'DERANGED', familia: 'magenta', picos: 18, amp: 0.2, temblor: 3 },
  { desde: 29, palabra: 'MONSTROUS', familia: 'magenta', picos: 18, amp: 0.2, temblor: 3 },
  { desde: 32, palabra: 'CURSED', familia: 'arcoiris', picos: 19, amp: 0.2, temblor: 3 },
  { desde: 35, palabra: 'FORBIDDEN', familia: 'arcoiris', picos: 21, amp: 0.2, temblor: 3 },
  { desde: 38, palabra: 'UNHOLY!!', familia: 'arcoiris', picos: 22, amp: 0.2, temblor: 3 },
  { desde: 41, palabra: 'ABYSSAL', familia: 'arcoiris', picos: 23, amp: 0.2, temblor: 3 },
  { desde: 44, palabra: 'GROTESQUE', familia: 'arcoiris', picos: 24, amp: 0.2, temblor: 3 },
  { desde: 48, palabra: 'ELDRITCH', familia: 'arcoiris', picos: 24, amp: 0.2, temblor: 3 },
  { desde: 52, palabra: 'WHAT ARE YOU', familia: 'arcoiris', picos: 24, amp: 0.2, temblor: 3 },
  { desde: 56, palabra: '???!!!', familia: 'arcoiris', picos: 24, amp: 0.2, temblor: 3 },
  { desde: 60, palabra: 'FREAK!!!', familia: 'arcoiris', picos: 24, amp: 0.2, temblor: 3 },
];

// Many colors at high combo (Endesga 32), more of them in use as the combo grows
export const PALETA_FRENESI: readonly string[] = [
  '#ff0044', '#f77622', '#fee761', '#63c74d', '#2ce8f5', '#0099db', '#b55088', '#f6757a', '#feae34', '#e43b44',
];
const DESDE_COLORES = 23; // first combo with many colors

const ORO = '#feae34';
const NARANJA = '#f77622';
const ROJO = '#e43b44';
const CIAN = '#2ce8f5';
const BLANCO = '#ffffff';
const MAGENTA = '#ff0044';
const ARCOIRIS = [ORO, NARANJA, ROJO, CIAN, '#63c74d'];
const SIN_FRENESI = 12; // last combo with no frenzy
const RESPIRO = 0.05; // breathing: radii +-5 % with frenzy

const PUNTOS = 160; // polygon vertices
const GROSOR = 3; // outline thickness in px

// Index of the last rank reached by this combo (0 below 2)
export function indiceRango(combo: number): number {
  let idx = 0;
  RANGOS_GLOBO.forEach((r, i) => { if (combo >= r.desde) idx = i; });
  return idx;
}

// Visual frenzy 0..1: starts after 12 hits, peaks at 45
export function frenesi(combo: number): number {
  return Math.min(1, Math.max(0, (combo - SIN_FRENESI) / 33));
}

// Palette colors in use: none below 23, then 4 growing to all 10 at 45
export function coloresEnUso(combo: number): number {
  if (combo < DESDE_COLORES) return 0;
  return Math.min(PALETA_FRENESI.length, 4 + Math.round((6 * (combo - DESDE_COLORES)) / 22));
}

// k-th color of the palette in use, wrapping (k may be negative)
export function colorFrenesi(combo: number, k: number): string {
  const nc = Math.max(1, coloresEnUso(combo));
  return PALETA_FRENESI[((k % nc) + nc) % nc] ?? MAGENTA;
}

const frac = (v: number): number => v - Math.floor(v);
const tri = (u: number): number => Math.abs(frac(u) - 0.5) * 2;

function crearForma({ picos, amp }: RangoGlobo, fase: number, escala: number): FormaGlobo {
  const px: number[] = [];
  const py: number[] = [];
  for (let i = 0; i < PUNTOS; i++) {
    const t = (i / PUNTOS) * 2 * Math.PI;
    const r = escala + escala * amp * (tri((t * picos) / (2 * Math.PI) + fase / FASES_GLOBO) - 0.5) * 2;
    px.push(CENTRO_GLOBO.x + RADIOS_GLOBO.x * r * Math.cos(t));
    py.push(CENTRO_GLOBO.y + RADIOS_GLOBO.y * r * Math.sin(t));
  }
  // Box with a 3 px margin, clipped to x >= 0, y >= 0
  const ox = Math.max(0, Math.floor(Math.min(...px)) - GROSOR);
  const oy = Math.max(0, Math.floor(Math.min(...py)) - GROSOR);
  const w = Math.ceil(Math.max(...px)) + GROSOR - ox + 1;
  const h = Math.ceil(Math.max(...py)) + GROSOR - oy + 1;
  const relleno = new Uint8Array(w * h);
  // Even-odd fill, sampling at pixel centers
  for (let y = 0; y < h; y++) {
    const yc = oy + y + 0.5;
    const xs: number[] = [];
    for (let i = 0; i < PUNTOS; i++) {
      const j = (i + 1) % PUNTOS;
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
      for (let x = x0; x < x1; x++) relleno[y * w + x] = 1;
    }
  }
  // Manhattan distance to the nearest empty pixel (outside the box counts as empty), two passes
  const dist = new Int16Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    if (relleno[i] !== 1) continue;
    const izq = x > 0 ? (dist[i - 1] ?? 0) : 0;
    const arr = y > 0 ? (dist[i - w] ?? 0) : 0;
    dist[i] = Math.min(izq, arr) + 1;
  }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) {
    const i = y * w + x;
    if (relleno[i] !== 1) continue;
    const der = x < w - 1 ? (dist[i + 1] ?? 0) : 0;
    const aba = y < h - 1 ? (dist[i + w] ?? 0) : 0;
    dist[i] = Math.min(dist[i] ?? 0, der + 1, aba + 1);
  }
  // Outline: filled pixels with an empty pixel within Manhattan distance 3
  const borde: { x: number; y: number; a: number }[] = [];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const d = dist[y * w + x] ?? 0;
    if (d >= 1 && d <= GROSOR) {
      const a = frac(Math.atan2(x + ox - CENTRO_GLOBO.x, -(y + oy - CENTRO_GLOBO.y)) / (2 * Math.PI));
      borde.push({ x, y, a });
    }
  }
  borde.sort((p, q) => p.a - q.a);
  const anillo = new Int16Array(borde.length * 2);
  borde.forEach((p, i) => { anillo[i * 2] = p.x; anillo[i * 2 + 1] = p.y; });
  return { w, h, ox, oy, relleno, anillo, n: borde.length };
}

// A rank can breathe if its last combo already has frenzy (the last rank goes on forever)
const conFrenesi = (i: number): boolean => frenesi((RANGOS_GLOBO[i + 1]?.desde ?? Infinity) - 1) > 0;

export function rangoListo(formas: FormasGlobo, i: number): boolean {
  return (formas.normal[i]?.length ?? 0) > 0;
}

const clave = (r: RangoGlobo, escala: number): string => `${r.picos}|${r.amp}|${escala}`;

// Spin phases of one (spikes, amplitude, size), built once and shared by every rank that uses them
function fases(formas: FormasGlobo, r: RangoGlobo, escala: number): FormaGlobo[] {
  const hecha = formas.compartidas.get(clave(r, escala));
  if (hecha) return hecha;
  const lista = Array.from({ length: FASES_GLOBO }, (_, f) => crearForma(r, f, escala));
  formas.compartidas.set(clave(r, escala), lista);
  return lista;
}

// Sizes a rank needs: ranks that never reach frenzy only use the normal one
const escalas = (i: number): number[] => (conFrenesi(i) ? [1, 1 + RESPIRO, 1 - RESPIRO] : [1]);

// Builds rank i (all its sizes) if it is missing; true if it was missing
export function asegurarRango(formas: FormasGlobo, i: number): boolean {
  const r = RANGOS_GLOBO[i];
  if (!r || rangoListo(formas, i)) return false;
  const normal = fases(formas, r, 1);
  const breathes = conFrenesi(i);
  // ranks that never reach frenzy reuse their normal shapes
  formas.inflada[i] = breathes ? fases(formas, r, 1 + RESPIRO) : normal;
  formas.desinflada[i] = breathes ? fases(formas, r, 1 - RESPIRO) : normal;
  formas.normal[i] = normal; // last: marks the rank ready
  return true;
}

// One step of the early-game build: the next missing size (its spin phases) of the next missing rank;
// the rank is linked once all its sizes exist. Returns the shapes just built ([] if it only linked
// shared ones), or null when every rank is ready
export function construirSiguiente(formas: FormasGlobo): FormaGlobo[] | null {
  for (let i = 0; i < RANGOS_GLOBO.length; i++) {
    const r = RANGOS_GLOBO[i];
    if (!r || rangoListo(formas, i)) continue;
    const faltan = escalas(i).filter((e) => !formas.compartidas.has(clave(r, e)));
    const hechas = faltan[0] === undefined ? [] : fases(formas, r, faltan[0]);
    if (faltan.length <= 1) asegurarRango(formas, i); // every size exists now: just links them
    return hechas;
  }
  return null;
}

// [rank][phase] at three sizes. Only ranks below frenzy (desde <= 12) are built here;
// the rest stay empty until construirSiguiente (step by step) or asegurarRango (at once) builds them
export function crearFormasGlobo(): FormasGlobo {
  const vacias = (): FormaGlobo[][] => RANGOS_GLOBO.map(() => []);
  const formas: FormasGlobo = { normal: vacias(), inflada: vacias(), desinflada: vacias(), compartidas: new Map() };
  RANGOS_GLOBO.forEach((r, i) => { if (r.desde <= SIN_FRENESI) asegurarRango(formas, i); });
  return formas;
}

// Lit outline pixels for the remaining combo time
export function encendidos(n: number, comboTimer: number): number {
  return Math.round(n * Math.min(1, Math.max(0, comboTimer / COMBO_VENTANA)));
}

// Last quarter of the window: the outline blinks red at every rank (wins over everything)
export function parpadeoRojo(comboTimer: number, ahoraMs: number): boolean {
  return comboTimer / COMBO_VENTANA < 0.25 && Math.floor(ahoraMs / 50) % 2 === 1;
}

export function estiloGlobo(combo: number, comboTimer: number, ahoraMs: number): EstiloGlobo {
  const rango = RANGOS_GLOBO[indiceRango(combo)] ?? RANGOS_GLOBO[0];
  const etiqueta = rango?.palabra ?? '';
  const temblor = rango?.temblor ?? 0;
  let contorno = ORO, numero = ORO;
  switch (rango?.familia) {
    case 'naranja':
      contorno = NARANJA; numero = ROJO;
      break;
    case 'cian':
      contorno = Math.floor(ahoraMs / 36) % 2 === 0 ? CIAN : BLANCO; numero = CIAN;
      break;
    case 'magenta':
      contorno = Math.floor(ahoraMs / 80) % 2 === 0 ? MAGENTA : ORO; numero = MAGENTA;
      break;
    case 'arcoiris':
      contorno = numero = ARCOIRIS[Math.floor(ahoraMs / 70) % ARCOIRIS.length] ?? ORO;
      break;
    default:
      break;
  }
  if (parpadeoRojo(comboTimer, ahoraMs)) contorno = ROJO;
  return { contorno, numero, etiqueta, temblor };
}

// Number zoom: 4 on the beat, 3 normally, stepping down until it fits (min 2)
export function zoomNumero(anchoNumeroZoom1: number, anchoHit: number, pulso: boolean): 2 | 3 | 4 {
  const limite = 2 * RADIOS_GLOBO.x - 8;
  const cabe = (z: number): boolean => anchoNumeroZoom1 * z + 3 + anchoHit <= limite;
  if (pulso && cabe(4)) return 4;
  if (cabe(3)) return 3;
  return 2;
}
