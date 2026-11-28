// Software-shaded rolling ball from a game ball texture (equirectangular, frames side by side), with
// three hard light bands and a dark outline so it reads as pixel art. No DOM: returns raw RGBA.
// Glass pixels (alpha < 255) can show a liquid that does not roll with the ball.

export type BallTexture = { w: number; h: number; frameW: number; data: Uint8ClampedArray };
export type LiquidView = {
  look: (qx: number, qy: number) => { kind: 'body' | 'top'; depth: number } | null;
  ramp: readonly string[];
  dots: { x: number; y: number; color: string }[];
};
export type ShadeOpts = { frame?: number; glow?: BallTexture | null; liquid?: LiquidView | null };

const LIGHT = [-0.5, -0.6, 0.62] as const;
const OUTLINE = [11, 10, 18] as const;

export const ballSize = (r: number) => Math.round(2 * r);

// 'rrggbb' or '#rrggbb' to [r, g, b]
const rgb = (hex: string): [number, number, number] => {
  const h = hex.startsWith('#') ? hex.slice(1) : hex;
  const n = parseInt(h, 16) || 0;
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

export function shadeBall(tex: BallTexture, r: number, spin: number, opts: ShadeOpts = {}): Uint8ClampedArray<ArrayBuffer> {
  const d = ballSize(r);
  const half = d / 2;
  const out = new Uint8ClampedArray(d * d * 4);
  const { glow, liquid } = opts;
  const frames = Math.max(1, Math.floor(tex.w / tex.frameW));
  const fx = ((((opts.frame ?? 0) % frames) + frames) % frames) * tex.frameW;
  const ramp = liquid ? liquid.ramp.map(rgb) : [];
  // pixels of glass that show liquid: only there the dots are painted
  const wet = liquid ? new Uint8Array(d * d) : null;
  for (let j = 0; j < d; j++)
    for (let i = 0; i < d; i++) {
      const nx = (i + 0.5 - half) / half;
      const ny = (j + 0.5 - half) / half;
      const q = nx * nx + ny * ny;
      if (q > 1) continue;
      const p = (j * d + i) * 4;
      out[p + 3] = 255;
      if (q > 0.86) {
        out.set(OUTLINE, p);
        continue;
      }
      const nz = Math.sqrt(1 - q);
      // turn around the vertical axis by spin, inside the current frame of the strip
      const lon = Math.atan2(nx, nz) + spin;
      const lat = Math.asin(-ny);
      const u = (((lon / (2 * Math.PI)) % 1) + 1) % 1;
      const v = 0.5 - lat / Math.PI;
      const tx = fx + Math.min(tex.frameW - 1, Math.floor(u * tex.frameW));
      const ty = Math.min(tex.h - 1, Math.floor(v * tex.h));
      const o = (ty * tex.w + tx) * 4;
      if (glow && glow.w === tex.w && glow.h === tex.h) {
        const gr = glow.data[o] ?? 0;
        const gg = glow.data[o + 1] ?? 0;
        const gb = glow.data[o + 2] ?? 0;
        if (gr + gg + gb > 0) {
          out[p] = gr;
          out[p + 1] = gg;
          out[p + 2] = gb;
          continue;
        }
      }
      const light = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2];
      if (liquid && wet && (tex.data[o + 3] ?? 255) < 255) {
        const hit = liquid.look(nx, ny);
        if (hit) {
          let t = hit.kind === 'top' ? (hit.depth < 0.5 ? 0 : 1) : hit.depth < 0.3 ? 1 : 2;
          if (hit.kind === 'body' && light < 0.05) t += 1;
          const c = ramp[Math.min(t, 3)] ?? ramp[ramp.length - 1] ?? [0, 0, 0];
          out[p] = c[0];
          out[p + 1] = c[1];
          out[p + 2] = c[2];
          wet[j * d + i] = 1;
          continue;
        }
      }
      const lit = 0.55 + 0.55 * Math.max(0, light);
      const band = lit > 0.95 ? 1.08 : lit > 0.7 ? 0.9 : 0.62;
      out[p] = (tex.data[o] ?? 0) * band;
      out[p + 1] = (tex.data[o + 1] ?? 0) * band;
      out[p + 2] = (tex.data[o + 2] ?? 0) * band;
    }
  // bubbles and floating things, one square each, only over wet glass
  if (liquid && wet) {
    const s = Math.max(1, Math.round(r / 16));
    for (const dot of liquid.dots) {
      const c = rgb(dot.color);
      const x0 = Math.round(half + dot.x * half - s / 2);
      const y0 = Math.round(half + dot.y * half - s / 2);
      for (let y = y0; y < y0 + s; y++)
        for (let x = x0; x < x0 + s; x++) {
          if (x < 0 || y < 0 || x >= d || y >= d || !wet[y * d + x]) continue;
          out.set(c, (y * d + x) * 4);
        }
    }
  }
  return out;
}
