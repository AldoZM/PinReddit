import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { SPACING, buildGlyphs, layoutText, sliceStrip, textWidth } from './font.ts';

void test('sliceStrip finds the spans between separator columns', () => {
  assert.deepEqual(
    sliceStrip(10, (x) => x === 0 || x === 4 || x === 9),
    [
      { x: 1, w: 3 },
      { x: 5, w: 4 },
    ]
  );
});

const boxes = [
  { x: 1, w: 3 },
  { x: 5, w: 4 },
];

void test('buildGlyphs maps characters to boxes and refuses a count mismatch', () => {
  assert.equal(buildGlyphs('AB', boxes)?.size, 2);
  assert.equal(buildGlyphs('ABC', boxes), null);
});

void test('textWidth adds the glyph widths and the negative spacing between them', () => {
  const glyphs = buildGlyphs('AB', boxes);
  assert.ok(glyphs);
  assert.equal(textWidth('AB', glyphs), 3 + 4 + SPACING);
  assert.equal(textWidth('', glyphs), 0);
});

void test('a missing character is drawn as ?', () => {
  const glyphs = buildGlyphs('A?', boxes);
  assert.ok(glyphs);
  const out = layoutText('A€', glyphs);
  assert.equal(out.length, 2);
  assert.deepEqual(out[1]?.box, glyphs.get('?'));
  assert.equal(out[1]?.x, 3 + SPACING);
});

void test('the PinDungeon glyph list has 102 characters', () => {
  const text = readFileSync(new URL('../../../public/assets/fuente/fuente_glifos.txt', import.meta.url), 'utf8');
  assert.equal([...text].length, 102);
});
