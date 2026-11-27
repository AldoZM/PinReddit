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
