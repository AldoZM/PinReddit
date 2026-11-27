// Pixel-art drawing for the menu and the game intro: the game's 5 x 7 font, dungeon bricks, torches,
// chunky buttons, the shaded ball and the diamond wipe. Endesga 32 colors, like the table.
import { LETRA } from '../pinball/marcador.js';
import { shadeBall, ballSize, type BallTexture } from './ballShade';
import { wipeSize } from './nav';

export const C = {
  junta: '#181425',
  ladrillo: '#262b44',
  claro: '#3a4466',
  contorno: '#0b0a12',
  sombra: '#a22633',
  oro1: '#fee761',
  oro2: '#feae34',
  oro3: '#f77622',
  crema: '#ead4aa',
  rojo: '#e43b44',
  rojoLuz: '#ff5a63',
  rojoOsc: '#a22633',
  azul: '#0099db',
  azulLuz: '#2cb5f0',
  azulOsc: '#124e89',
  verde: '#3e8948',
  verdeLuz: '#55a85e',
  verdeOsc: '#265c42',
  pizarra: '#5a6988',
  pizarraLuz: '#8b9bb4',
  pizarraOsc: '#3a4466',
  madera: '#733e39',
  blanco: '#ffffff',
  gris: '#8b9bb4',
} as const;

export type G = CanvasRenderingContext2D;

// only characters the font has; accents are dropped
export const fontSafe = (s: string) =>
  s
    .toUpperCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Z0-9 ,.!/:+-]/g, '');

export const tw = (s: string, k: number) => Math.max(0, s.length * 6 * k - k);

export function text(g: G, s: string, x: number, y: number, k: number, color: string): void {
  g.fillStyle = color;
  for (const ch of s) {
    const gl = LETRA[ch] ?? LETRA[' '] ?? [];
    for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if ((gl[r] ?? 0) & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
    x += 6 * k;
  }
}

// text with a 1-step dark drop shadow
export function shadowText(g: G, s: string, x: number, y: number, k: number, color: string): void {
  text(g, s, x + Math.max(1, k / 2), y + Math.max(1, k / 2), k, C.contorno);
  text(g, s, x, y, k, color);
}

export const centered = (g: G, s: string, cx: number, y: number, k: number, color: string) =>
  shadowText(g, s, Math.round(cx - tw(s, k) / 2), y, k, color);

const OUTLINE_STEPS = [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1], [0, 2], [1, 2], [-1, 2]] as const;

// gold title letter: dark outline, red shadow and three hard gold bands
export function glyph(g: G, ch: string, x: number, y: number, k: number): void {
  for (const [ox, oy] of OUTLINE_STEPS) text(g, ch, x + (ox * k) / 2, y + (oy * k) / 2, k, C.contorno);
  text(g, ch, x, y + k / 2, k, C.sombra);
  for (const [y0, col] of [[-1, C.oro1], [2, C.oro2], [5, C.oro3]] as const) {
    g.save();
    g.beginPath();
    g.rect(x - k, y + y0 * k, 7 * k, 3 * k);
    g.clip();
    text(g, ch, x, y, k, col);
    g.restore();
  }
}

export function bricks(w: number, h: number, k: number): HTMLCanvasElement {
  const cv = document.createElement('canvas');
  cv.width = w;
  cv.height = h;
  const g = cv.getContext('2d');
  if (!g) return cv;
  for (let y = 0; y < h; y += k)
    for (let x = 0; x < w; x += k) {
      const row = Math.floor(y / (4 * k));
      const xx = x / k + (row % 2 ? 4 : 0);
      const joint = (y / k) % 4 === 3 || xx % 8 === 7;
      const which = Math.floor(xx / 8) * 31 + row * 17;
      g.fillStyle = joint ? C.junta : (which * 2654435761) % 7 === 0 ? C.claro : C.ladrillo;
      g.fillRect(x, y, k, k);
    }
  // darken so the logo and buttons stand out
  g.fillStyle = 'rgba(24,20,37,0.45)';
  g.fillRect(0, 0, w, h);
  return cv;
}

const FLAMES = [
  [[0, -1, C.oro3], [0, -2, C.oro2], [0, -3, C.oro1], [-1, -1, C.oro3], [1, -2, C.oro3]],
  [[0, -1, C.oro3], [0, -2, C.oro2], [1, -3, C.oro1], [1, -1, C.oro3], [-1, -2, C.oro3]],
  [[0, -1, C.oro3], [0, -2, C.oro2], [0, -3, C.oro2], [0, -4, C.oro1], [-1, -1, C.oro3], [1, -1, C.oro3]],
] as const;

export function torch(g: G, x: number, y: number, t: number, k: number): void {
  g.fillStyle = C.madera;
  g.fillRect(x - k, y, 3 * k, k);
  g.fillRect(x, y, k, 4 * k);
  for (const [dx, dy, c] of FLAMES[Math.floor(t * 9 + x) % 3] ?? []) {
    g.fillStyle = c;
    g.fillRect(x + dx * k, y + dy * k, k, k);
  }
}

export function glow(g: G, x: number, y: number, r: number, a: number): void {
  const grd = g.createRadialGradient(x, y, 0, x, y, r);
  grd.addColorStop(0, `rgba(254,174,52,${a})`);
  grd.addColorStop(1, 'rgba(254,174,52,0)');
  g.fillStyle = grd;
  g.fillRect(x - r, y - r, 2 * r, 2 * r);
}

export type Button = {
  id: string;
  label: string;
  x: number;
  y: number;
  w: number;
  h: number;
  color: string;
  light: string;
  dark: string;
  tk: number;
  icon?: 'left' | 'right';
};

export const inside = (p: { x: number; y: number }, b: Button) => p.x >= b.x && p.x < b.x + b.w && p.y >= b.y && p.y < b.y + b.h;

// chunky pixel button: outline, darker lip under it, and it sinks into the lip while pressed
export function button(g: G, b: Button, hover: boolean, down: boolean, k = 2): void {
  const off = down ? k : 0;
  g.fillStyle = C.contorno;
  g.fillRect(b.x - k, b.y - k + off, b.w + 2 * k, b.h + 2 * k);
  if (!down) {
    g.fillStyle = b.dark;
    g.fillRect(b.x, b.y + b.h, b.w, 2 * k);
    g.fillStyle = C.contorno;
    g.fillRect(b.x - k, b.y + b.h + 2 * k, b.w + 2 * k, k);
  }
  g.fillStyle = hover ? b.light : b.color;
  g.fillRect(b.x, b.y + off, b.w, b.h);
  g.fillStyle = 'rgba(255,255,255,0.35)';
  g.fillRect(b.x, b.y + off, b.w, k);
  const cx = b.x + b.w / 2;
  const cy = b.y + off + b.h / 2;
  if (b.icon) {
    // pixel triangle pointing left or right
    const s = Math.round(b.h * 0.22);
    const dir = b.icon === 'left' ? -1 : 1;
    for (const [col, dd] of [[C.contorno, 1], [C.blanco, 0]] as const)
      for (let i = 0; i <= s; i++) {
        g.fillStyle = col;
        g.fillRect(Math.round(cx + dir * (i - s / 2)) + dd, Math.round(cy - (s - i)) + dd, 1, 2 * (s - i) + 1);
      }
    return;
  }
  const lx = Math.round(cx - tw(b.label, b.tk) / 2);
  const ly = Math.round(cy - (7 * b.tk) / 2);
  text(g, b.label, lx + b.tk / 2, ly + b.tk / 2, b.tk, C.contorno);
  text(g, b.label, lx, ly, b.tk, C.blanco);
}

// one scratch canvas per ball diameter, reused every frame
const scratch = new Map<number, HTMLCanvasElement>();

// shaded ball centered on (cx, cy), optionally squashed (sx, sy) for bounces
export function drawBall(g: G, tex: BallTexture, cx: number, cy: number, r: number, spin: number, sx = 1, sy = 1): void {
  const d = ballSize(r);
  let c = scratch.get(d);
  if (!c) {
    c = document.createElement('canvas');
    c.width = c.height = d;
    scratch.set(d, c);
  }
  c.getContext('2d')?.putImageData(new ImageData(shadeBall(tex, r, spin), d, d), 0, 0);
  g.imageSmoothingEnabled = false;
  g.drawImage(c, Math.round(cx - r * sx), Math.round(cy - r * sy), Math.round(d * sx), Math.round(d * sy));
  // fixed cartoon glint toward the light
  g.fillStyle = 'rgba(255,255,255,0.85)';
  const dot = Math.max(2, Math.round(r / 9));
  g.fillRect(Math.round(cx - r * 0.45 * sx), Math.round(cy - r * 0.5 * sy), dot, dot);
}

// Diamond wipe: c = how covered (0..1) around (ox, oy); opening clears from that spot outward.
// Diamonds are stacked 2-px rows so the edges stay crisp.
export function drawWipe(g: G, w: number, h: number, c: number, ox: number, oy: number, opening = false, tile = 16): void {
  if (c <= 0) return;
  g.fillStyle = C.junta;
  if (c >= 1) {
    g.fillRect(0, 0, w, h);
    return;
  }
  const maxD = Math.max(ox, w - ox) + Math.max(oy, h - oy);
  for (let ty = tile / 2; ty < h + tile; ty += tile)
    for (let tx = tile / 2; tx < w + tile; tx += tile) {
      const hd = wipeSize(c, (Math.abs(tx - ox) + Math.abs(ty - oy)) / maxD, opening) * tile;
      if (hd <= 0) continue;
      for (let dy = -hd; dy < hd; dy += 2) {
        const hw = hd - Math.abs(dy + 1);
        if (hw > 0) g.fillRect(Math.round(tx - hw), Math.round(ty + dy), Math.round(2 * hw), 2);
      }
    }
}

// loads a ball texture (frames side by side, each twice as wide as tall) as raw pixels
export function loadBallTexture(id: string): Promise<BallTexture> {
  return new Promise((resolve, reject) => {
    const im = new Image();
    im.onload = () => {
      const cv = document.createElement('canvas');
      cv.width = im.width;
      cv.height = im.height;
      const g = cv.getContext('2d');
      if (!g) return reject(new Error('no 2d context'));
      g.drawImage(im, 0, 0);
      resolve({ w: im.width, h: im.height, frameW: Math.min(im.width, im.height * 2), data: g.getImageData(0, 0, im.width, im.height).data });
    };
    im.onerror = () => reject(new Error(`ball texture ${id} failed`));
    im.src = `assets/bolas/${id}.png`;
  });
}
