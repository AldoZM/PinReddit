import { COMBO_VENTANA, nivelCombo, type NivelCombo } from './efectos.ts';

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

export const CENTRO_GLOBO = { x: 70, y: 40 };
export const RADIOS_GLOBO = { x: 52, y: 26 };
export const FASES_GLOBO = 6; // precomputed spin frames per level

const PUNTOS = 160; // polygon vertices
const GROSOR = 3; // outline thickness in px
const PARAMS: Record<NivelCombo, { picos: number; amp: number }> = {
  none: { picos: 0, amp: 0 },
  warm: { picos: 9, amp: 0.05 },
  hot: { picos: 11, amp: 0.1 },
  fever: { picos: 14, amp: 0.2 },
};

const frac = (v: number): number => v - Math.floor(v);
const tri = (u: number): number => Math.abs(frac(u) - 0.5) * 2;

function crearForma(nivel: NivelCombo, fase: number): FormaGlobo {
  const { picos, amp } = PARAMS[nivel];
  const px: number[] = [];
  const py: number[] = [];
  for (let i = 0; i < PUNTOS; i++) {
    const t = (i / PUNTOS) * 2 * Math.PI;
    const r = 1 + amp * (tri((t * picos) / (2 * Math.PI) + (fase * 0.8) / FASES_GLOBO) - 0.5) * 2;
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
      for (let x = 0; x < w; x++) {
        const xc = ox + x + 0.5;
        if (xc >= xa && xc < xb) relleno[y * w + x] = 1;
      }
    }
  }
  const dentro = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < w && y < h && relleno[y * w + x] === 1;
  // Outline: filled pixels with an empty pixel within Manhattan distance 3
  const borde: { x: number; y: number; a: number }[] = [];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (!dentro(x, y)) continue;
    let fuera = false;
    for (let dy = -GROSOR; dy <= GROSOR && !fuera; dy++) {
      const rest = GROSOR - Math.abs(dy);
      for (let dx = -rest; dx <= rest; dx++) {
        if (!dentro(x + dx, y + dy)) { fuera = true; break; }
      }
    }
    if (fuera) {
      const a = frac(Math.atan2(x + ox - CENTRO_GLOBO.x, -(y + oy - CENTRO_GLOBO.y)) / (2 * Math.PI));
      borde.push({ x, y, a });
    }
  }
  borde.sort((p, q) => p.a - q.a);
  const anillo = new Int16Array(borde.length * 2);
  borde.forEach((p, i) => { anillo[i * 2] = p.x; anillo[i * 2 + 1] = p.y; });
  return { w, h, ox, oy, relleno, anillo, n: borde.length };
}

export function crearFormasGlobo(): Record<NivelCombo, FormaGlobo[]> {
  const fases = (nivel: NivelCombo): FormaGlobo[] => Array.from({ length: FASES_GLOBO }, (_, f) => crearForma(nivel, f));
  return { none: fases('none'), warm: fases('warm'), hot: fases('hot'), fever: fases('fever') };
}

// Lit outline pixels for the remaining combo time
export function encendidos(n: number, comboTimer: number): number {
  return Math.round(n * Math.min(1, Math.max(0, comboTimer / COMBO_VENTANA)));
}

export function estiloGlobo(combo: number, comboTimer: number, ahoraMs: number): EstiloGlobo {
  const nivel = nivelCombo(combo);
  let estilo: EstiloGlobo;
  if (nivel === 'fever') {
    const cian = Math.floor(ahoraMs / 36) % 2 === 0;
    estilo = { contorno: cian ? '#2ce8f5' : '#ffffff', numero: '#2ce8f5', etiqueta: 'FEVER!', temblor: 2 };
  } else if (nivel === 'hot') {
    estilo = { contorno: '#f77622', numero: '#e43b44', etiqueta: 'HOT!', temblor: 1 };
  } else if (nivel === 'warm') {
    estilo = { contorno: '#feae34', numero: '#feae34', etiqueta: 'NICE', temblor: 0 };
  } else {
    estilo = { contorno: '#feae34', numero: '#feae34', etiqueta: '', temblor: 0 };
  }
  // Last quarter of the window: the outline blinks red at every level
  if (comboTimer / COMBO_VENTANA < 0.25 && Math.floor(ahoraMs / 50) % 2 === 1) estilo.contorno = '#e43b44';
  return estilo;
}

// Number zoom: 4 on the beat, 3 normally, stepping down until it fits (min 2)
export function zoomNumero(anchoNumeroZoom1: number, anchoHit: number, pulso: boolean): 2 | 3 | 4 {
  const limite = 2 * RADIOS_GLOBO.x - 8;
  const cabe = (z: number): boolean => anchoNumeroZoom1 * z + 3 + anchoHit <= limite;
  if (pulso && cabe(4)) return 4;
  if (cabe(3)) return 3;
  return 2;
}
