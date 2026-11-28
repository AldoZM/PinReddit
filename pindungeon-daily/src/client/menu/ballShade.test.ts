import { test } from 'node:test';
import assert from 'node:assert/strict';
import { shadeBall, ballSize } from './ballShade.ts';

// 8 x 4 texture: left half red, right half blue, inside a 16-px-wide strip (2 frames)
const tex = { w: 16, h: 4, frameW: 8, data: new Uint8ClampedArray(16 * 4 * 4) };
for (let y = 0; y < 4; y++)
  for (let x = 0; x < 16; x++) {
    const o = (y * 16 + x) * 4;
    const red = x < 4;
    tex.data.set(x >= 8 ? [0, 255, 0, 255] : red ? [200, 0, 0, 255] : [0, 0, 200, 255], o);
  }

void test('ballSize rounds the diameter', () => {
  assert.equal(ballSize(17.5), 35);
  assert.equal(ballSize(10), 20);
});

void test('corners outside the sphere stay transparent', () => {
  const out = shadeBall(tex, 10, 0);
  assert.equal(out.length, 20 * 20 * 4);
  assert.equal(out[3], 0);
});

void test('the rim gets the dark outline', () => {
  const out = shadeBall(tex, 10, 0);
  const o = (10 * 20 + 0) * 4; // left edge, middle row
  assert.deepEqual([...out.slice(o, o + 4)], [11, 10, 18, 255]);
});

void test('only the first frame is sampled and spin moves the texture', () => {
  const center = (s: number) => {
    const out = shadeBall(tex, 10, s);
    const o = (10 * 20 + 10) * 4;
    return [...out.slice(o, o + 3)];
  };
  const a = center(0);
  const b = center(Math.PI);
  assert.equal(a[1], 0, 'never samples the green second frame');
  assert.notDeepEqual(a, b);
});

const solid = (w: number, h: number, frameW: number, px: (x: number) => number[]) => {
  const t = { w, h, frameW, data: new Uint8ClampedArray(w * h * 4) };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) t.data.set(px(x), (y * w + x) * 4);
  return t;
};
const at = (out: Uint8ClampedArray, i: number, j: number, d = 20) => [...out.slice((j * d + i) * 4, (j * d + i) * 4 + 3)];

void test('frame picks the matching part of the strip', () => {
  const strip = solid(16, 4, 8, (x) => (x < 8 ? [200, 0, 0, 255] : [0, 0, 200, 255]));
  const c = at(shadeBall(strip, 10, 0, { frame: 1 }), 10, 10);
  assert.equal(c[0], 0);
  assert.ok((c[2] ?? 0) > 0);
});

void test('a glowing pixel keeps the glow color without light bands', () => {
  const base = solid(8, 4, 8, () => [100, 100, 100, 255]);
  const glow = solid(8, 4, 8, () => [255, 255, 255, 255]);
  assert.deepEqual(at(shadeBall(base, 10, 0, { glow }), 10, 10), [255, 255, 255]);
});

type Hit = { kind: 'body' | 'top'; depth: number } | null;
const glassTex = solid(8, 4, 8, () => [192, 203, 220, 96]);
const ramp = ['ff0000', '00ff00', '0000ff', '333333'];

void test('glass shows the liquid where look finds it', () => {
  const liquid = {
    look: (_qx: number, qy: number): Hit => (qy > 0 ? { kind: 'body', depth: 0.1 } : null),
    ramp,
    dots: [],
  };
  const out = shadeBall(glassTex, 10, 0, { liquid });
  assert.deepEqual(at(out, 10, 15), [0, 255, 0]);
  assert.notDeepEqual(at(out, 10, 4), [0, 255, 0]);
});

void test('a liquid dot paints the center with its color', () => {
  const liquid = {
    look: (): Hit => ({ kind: 'body', depth: 0.1 }),
    ramp,
    dots: [{ x: 0, y: 0, color: 'fee761' }],
  };
  assert.deepEqual(at(shadeBall(glassTex, 10, 0, { liquid }), 10, 10), [254, 231, 97]);
});
