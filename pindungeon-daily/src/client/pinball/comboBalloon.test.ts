import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COMBO_WINDOW } from './effects.ts';
import {
  BALLOON_CENTER,
  BALLOON_PHASES,
  FRENZY_PALETTE,
  BALLOON_RANGES,
  ensureRange,
  frenzyColor,
  colorsInUse,
  buildNext,
  createBalloonShapes,
  litOnes,
  balloonStyle,
  frenzy,
  rangeIndex,
  redBlink,
  rangeReady,
  zoomNumber,
  type BalloonShape,
} from './comboBalloon.ts';

// Every rank built, so the shape tests walk all of them
const SHAPES = createBalloonShapes();
while (buildNext(SHAPES));

// First phase of a rank, failing loudly instead of casting
function firstOne(range: number): BalloonShape {
  const f = SHAPES.normal[range]?.[0];
  if (!f) throw new Error(`no shape for rank ${range}`);
  return f;
}

function at(a: Int16Array, i: number): number {
  const v = a[i];
  if (v === undefined) throw new Error(`index ${i} out of range`);
  return v;
}

// Filled bounding box of a shape
function caja(f: BalloonShape): { w: number; h: number } {
  let x0 = f.w, x1 = -1, y0 = f.h, y1 = -1;
  for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) if (f.fill[y * f.w + x]) {
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  return { w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

void test('every shape of every rank stays inside #fx and under its size limit', () => {
  const versions = [
    { nombre: 'normal', list: SHAPES.normal, maxW: 126, maxH: 64 },
    { nombre: 'inflated', list: SHAPES.inflated, maxW: 132, maxH: 68 },
    { nombre: 'deflated', list: SHAPES.deflated, maxW: 126, maxH: 64 },
  ];
  for (const { nombre, list, maxW, maxH } of versions) {
    assert.equal(list.length, BALLOON_RANGES.length, nombre);
    list.forEach((phases, r) => {
      assert.equal(phases.length, BALLOON_PHASES, `${nombre} ${r}`);
      for (const f of phases) {
        assert.ok(f.ox >= 0 && f.oy >= 0, `${nombre} ${r}`);
        const { w, h } = caja(f);
        assert.ok(w <= maxW && h <= maxH, `${nombre} ${r} ${w}x${h}`);
        assert.equal(f.ring.length, f.n * 2);
      }
    });
  }
});

void test('breathing shapes: bigger and smaller for ranks that can reach frenzy, aliases below', () => {
  BALLOON_RANGES.forEach((r, i) => {
    const n = SHAPES.normal[i], inf = SHAPES.inflated[i], des = SHAPES.deflated[i];
    if (!n || !inf || !des) throw new Error(`missing rank ${i}`);
    if (r.since < 13) {
      assert.equal(inf, n, `rank ${i}`); // no frenzy: reuse the normal shapes
      assert.equal(des, n, `rank ${i}`);
      return;
    }
    n.forEach((f, phase) => {
      const a = caja(f), b = caja(inf[phase] ?? f), c = caja(des[phase] ?? f);
      assert.ok(b.w > a.w && b.h > a.h, `inflada rank ${i} phase ${phase}`);
      assert.ok(c.w < a.w && c.h < a.h, `desinflada rank ${i} phase ${phase}`);
    });
  });
});

void test('ring starts at 12 o clock and runs clockwise in every rank, phase and size', () => {
  for (const list of [SHAPES.normal, SHAPES.inflated, SHAPES.deflated]) list.forEach((phases, r) => phases.forEach((f, phase) => {
    const ang = (i: number) => Math.atan2(at(f.ring, i * 2) + f.ox - BALLOON_CENTER.x, -(at(f.ring, i * 2 + 1) + f.oy - BALLOON_CENTER.y));
    const norm = (a: number) => (a / (2 * Math.PI) + 1) % 1;
    assert.ok(norm(ang(0)) < 0.02, `rank ${r} phase ${phase}`);    // first pixel near the top
    const q = norm(ang(Math.floor(f.n / 4)));
    assert.ok(q > 0.1 && q < 0.4, `rank ${r} phase ${phase} ${q}`); // a quarter in: right side
    for (let i = 1; i < f.n; i++) assert.ok(norm(ang(i)) >= norm(ang(i - 1)) - 1e-9);
  }));
});

void test('round shape has no spikes, the last rank has the most', () => {
  const area = (s: BalloonShape) => s.fill.reduce((a, v) => a + v, 0);
  const last = firstOne(BALLOON_RANGES.length - 1), middle = firstOne(rangeIndex(13)), rounded = firstOne(0);
  assert.ok(last.n > middle.n && middle.n > rounded.n); // spikier = longer outline
  assert.ok(area(rounded) > 0);
});

void test('ranks follow the approved table', () => {
  const p = (c: number) => BALLOON_RANGES[rangeIndex(c)]?.word;
  assert.equal(BALLOON_RANGES.length, 30);
  assert.equal(p(2), ''); assert.equal(p(3), 'meh...'); assert.equal(p(4), 'cute.');
  assert.equal(p(5), 'okay i guess'); assert.equal(p(8), 'kinda ok?'); assert.equal(p(9), 'NOT BAD');
  assert.equal(p(12), 'NEAT!'); assert.equal(p(16), 'STYLISH!'); assert.equal(p(22), 'UNSTOPPABLE');
  assert.equal(p(23), 'UNHINGED'); assert.equal(p(30), 'MONSTROUS'); assert.equal(p(32), 'CURSED');
  assert.equal(p(55), 'WHAT ARE YOU'); assert.equal(p(59), '???!!!');
  assert.equal(p(60), 'FREAK!!!'); assert.equal(p(99), 'FREAK!!!');
  assert.equal(rangeIndex(0), 0); assert.equal(rangeIndex(1), 0);
  for (const r of BALLOON_RANGES) {
    if (r.since < 9) assert.equal(r.word, r.word.toLowerCase());
    else assert.equal(r.word, r.word.toUpperCase());
  }
});

void test('frenzy starts after 12 and peaks at 45', () => {
  assert.equal(frenzy(12), 0); assert.ok(frenzy(13) > 0); assert.ok(frenzy(30) < 1);
  assert.equal(frenzy(45), 1); assert.equal(frenzy(80), 1);
});

void test('frenzy colors grow from 4 at 23 to 10 at 45', () => {
  assert.equal(colorsInUse(22), 0); assert.equal(colorsInUse(23), 4);
  assert.equal(colorsInUse(45), 10); assert.equal(colorsInUse(80), 10);
  assert.ok(colorsInUse(34) > 4 && colorsInUse(34) < 10);
  assert.deepEqual(FRENZY_PALETTE, ['#ff0044', '#f77622', '#fee761', '#63c74d', '#2ce8f5', '#0099db', '#b55088', '#f6757a', '#feae34', '#e43b44']);
  assert.equal(frenzyColor(23, 4), '#ff0044');   // wraps at nc = 4
  assert.equal(frenzyColor(23, -1), '#63c74d');  // negative k wraps positive
  assert.equal(frenzyColor(45, 9), '#e43b44');
});

void test('startup builds only ranks below 13, the rest one size per call or on demand, sharing equal shapes', () => {
  const f = createBalloonShapes();
  BALLOON_RANGES.forEach((r, i) => assert.equal(rangeReady(f, i), r.since < 13, `rank ${i}`));
  // next missing rank, one size (its spin phases) per call: normal, inflated, deflated
  const firstItem = rangeIndex(13);
  for (let step = 0; step < 3; step++) {
    assert.ok(!rangeReady(f, firstItem), `step ${step}`);
    assert.equal(buildNext(f)?.length, BALLOON_PHASES);
  }
  assert.ok(rangeReady(f, firstItem));
  assert.ok(!rangeReady(f, rangeIndex(14)));
  const last = rangeIndex(60);
  assert.equal(ensureRange(f, last), true);      // fallback: built when needed
  assert.equal(ensureRange(f, last), false);     // already there
  assert.equal(ensureRange(f, rangeIndex(44)), true);
  // same (spikes, amplitude, size): the very same shapes
  assert.equal(f.normal[rangeIndex(44)], f.normal[last]);
  assert.equal(f.inflated[rangeIndex(44)], f.inflated[last]);
  assert.equal(f.deflated[rangeIndex(44)], f.deflated[last]);
  ensureRange(f, rangeIndex(27)); ensureRange(f, rangeIndex(29));
  assert.equal(f.normal[rangeIndex(27)], f.normal[rangeIndex(29)]);
  assert.notEqual(f.normal[rangeIndex(25)], f.normal[rangeIndex(27)]);
  // a rank whose shapes already exist only links them: nothing new to draw
  const f2 = createBalloonShapes();
  ensureRange(f2, rangeIndex(44));
  while (!rangeReady(f2, rangeIndex(41))) buildNext(f2);
  assert.deepEqual(buildNext(f2), []);      // rank 48: same shapes as 44, linked in one call
  assert.ok(rangeReady(f2, rangeIndex(48)) && !rangeReady(f2, rangeIndex(52)));
  let steps = 0;
  while (buildNext(f)) steps++;
  assert.ok(steps > 0);
  BALLOON_RANGES.forEach((_, i) => assert.ok(rangeReady(f, i), `rank ${i}`));
  assert.equal(buildNext(f), null);
});

void test('lit pixels follow the timer, clamped', () => {
  assert.equal(litOnes(300, COMBO_WINDOW), 300);
  assert.equal(litOnes(300, COMBO_WINDOW + 1), 300);
  assert.equal(litOnes(300, COMBO_WINDOW / 2), 150);
  assert.equal(litOnes(300, 0), 0);
  assert.equal(litOnes(300, -1), 0);
});

void test('style carries the rank word and shake', () => {
  assert.deepEqual(balloonStyle(2, 2.4, 0), { outline: '#feae34', numeral: '#feae34', label: '', shake: 0 });
  assert.deepEqual(balloonStyle(3, 2.4, 0), { outline: '#feae34', numeral: '#feae34', label: 'meh...', shake: 0 });
  assert.equal(balloonStyle(9, 2.4, 0).shake, 1);
  assert.equal(balloonStyle(13, 2.4, 0).shake, 2);
  assert.equal(balloonStyle(31, 2.4, 0).shake, 3);
  assert.equal(balloonStyle(31, 2.4, 0).label, 'MONSTROUS');
  assert.equal(balloonStyle(61, 2.4, 0).label, 'FREAK!!!');
});

void test('colors per family', () => {
  assert.equal(balloonStyle(5, 2.4, 0).numeral, '#feae34');
  assert.deepEqual([balloonStyle(9, 2.4, 0).outline, balloonStyle(9, 2.4, 0).numeral], ['#f77622', '#e43b44']);
  assert.equal(balloonStyle(13, 2.4, 0).numeral, '#2ce8f5');
  assert.equal(balloonStyle(22, 2.4, 0).numeral, '#2ce8f5');
  assert.equal(balloonStyle(23, 2.4, 0).numeral, '#ff0044');
  const cyan = new Set([0, 36, 72, 108].map((t) => balloonStyle(13, 2.4, t).outline));
  assert.deepEqual(cyan, new Set(['#2ce8f5', '#ffffff']));      // cyan blinking white
  const magenta = new Set([0, 80, 160, 240].map((t) => balloonStyle(23, 2.4, t).outline));
  assert.deepEqual(magenta, new Set(['#ff0044', '#feae34']));   // magenta blinking gold
  const arc = new Set([0, 80, 160, 240, 320].map((t) => balloonStyle(32, 2.4, t).numeral));
  assert.ok(arc.size >= 4);                       // rainbow cycles
});

void test('red blink in the last quarter wins over every family', () => {
  // 0.4 s left of 2.4 is under 25 %; the blink is on in odd 50 ms slots
  assert.ok(redBlink(0.4, 50));
  assert.ok(!redBlink(0.4, 0));
  assert.ok(!redBlink(1.0, 50));               // 42 % left: no blink
  assert.equal(balloonStyle(13, 2.4, 50).outline, '#ffffff');  // cyan family would be white here...
  assert.equal(balloonStyle(13, 0.4, 50).outline, '#e43b44');  // ...but the blink turns it red
  assert.equal(balloonStyle(13, 0.4, 0).outline, '#2ce8f5');   // blink off: cyan again
  assert.equal(balloonStyle(32, 2.4, 50).outline, '#feae34');  // rainbow is gold at 50 ms...
  assert.equal(balloonStyle(32, 0.4, 50).outline, '#e43b44');  // ...the blink still wins
  assert.equal(balloonStyle(9, 0.4, 50).outline, '#e43b44');
  assert.equal(balloonStyle(9, 0.4, 50).numeral, '#e43b44');     // orange family number stays red
  assert.equal(balloonStyle(5, 0.4, 50).numeral, '#feae34');     // the blink only touches the outline
});

void test('number zoom: 4 on the beat, 3 normally, smaller when it would not fit', () => {
  // widths at zoom 1; the box is 2*52 - 8 = 96 px
  assert.equal(zoomNumber(8, 22, true), 4);    // "8": 32 + 3 + 22 = 57
  assert.equal(zoomNumber(16, 22, false), 3);  // "11": 48 + 3 + 22 = 73
  assert.equal(zoomNumber(16, 22, true), 4);   // "11" on the beat: 64 + 25 = 89 <= 96
  assert.equal(zoomNumber(24, 22, true), 2);   // "100" on the beat: 96 + 25 and 72 + 25 do not fit
  assert.equal(zoomNumber(24, 22, false), 2);  // "100": 72 + 25 = 97 > 96
});
