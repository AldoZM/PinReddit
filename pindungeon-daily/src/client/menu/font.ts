// PinDungeon's arcade pixel font: a strip of glyphs 15 px tall separated by magenta columns, plus the
// list of its characters in order. Pure layout here; draw.ts loads the images and draws.

export type GlyphBox = { x: number; w: number };

export const GLYPH_H = 15;
// the outline and the shadow of a letter sit under the next one
export const SPACING = -2;

// spans of columns that are not separators
export function sliceStrip(width: number, isSep: (x: number) => boolean): GlyphBox[] {
  const out: GlyphBox[] = [];
  let start = -1;
  for (let x = 0; x <= width; x++) {
    const sep = x === width || isSep(x);
    if (!sep && start < 0) start = x;
    if (sep && start >= 0) {
      out.push({ x: start, w: x - start });
      start = -1;
    }
  }
  return out;
}

export function buildGlyphs(chars: string, boxes: GlyphBox[]): Map<string, GlyphBox> | null {
  const list = [...chars];
  if (list.length !== boxes.length) return null;
  const m = new Map<string, GlyphBox>();
  list.forEach((ch, i) => {
    const b = boxes[i];
    if (b) m.set(ch, b);
  });
  return m;
}

// where each glyph goes, from x = 0; a character the font lacks is drawn as "?"
export function layoutText(s: string, glyphs: Map<string, GlyphBox>): { box: GlyphBox; x: number }[] {
  const out: { box: GlyphBox; x: number }[] = [];
  let x = 0;
  for (const ch of s) {
    const box = glyphs.get(ch) ?? glyphs.get('?');
    if (!box) continue;
    out.push({ box, x });
    x += box.w + SPACING;
  }
  return out;
}

export function textWidth(s: string, glyphs: Map<string, GlyphBox>): number {
  const parts = layoutText(s, glyphs);
  const lastPart = parts[parts.length - 1];
  return lastPart ? lastPart.x + lastPart.box.w : 0;
}
