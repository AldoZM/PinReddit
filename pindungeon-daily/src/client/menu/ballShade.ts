// Software-shaded rolling ball from a game ball texture (equirectangular, frames side by side), with
// three hard light bands and a dark outline so it reads as pixel art. No DOM: returns raw RGBA.

export type BallTexture = { w: number; h: number; frameW: number; data: Uint8ClampedArray };

const LIGHT = [-0.5, -0.6, 0.62] as const;
const OUTLINE = [11, 10, 18] as const;

export const ballSize = (r: number) => Math.round(2 * r);

export function shadeBall(tex: BallTexture, r: number, spin: number): Uint8ClampedArray<ArrayBuffer> {
  const d = ballSize(r);
  const half = d / 2;
  const out = new Uint8ClampedArray(d * d * 4);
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
      // turn around the vertical axis by spin; only the first frame of the strip is sampled
      const lon = Math.atan2(nx, nz) + spin;
      const lat = Math.asin(-ny);
      const u = (((lon / (2 * Math.PI)) % 1) + 1) % 1;
      const v = 0.5 - lat / Math.PI;
      const tx = Math.min(tex.frameW - 1, Math.floor(u * tex.frameW));
      const ty = Math.min(tex.h - 1, Math.floor(v * tex.h));
      const o = (ty * tex.w + tx) * 4;
      const lit = 0.55 + 0.55 * Math.max(0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]);
      const band = lit > 0.95 ? 1.08 : lit > 0.7 ? 0.9 : 0.62;
      out[p] = (tex.data[o] ?? 0) * band;
      out[p + 1] = (tex.data[o + 1] ?? 0) * band;
      out[p + 2] = (tex.data[o + 2] ?? 0) * band;
    }
  return out;
}
