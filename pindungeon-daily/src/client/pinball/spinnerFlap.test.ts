import { test } from 'node:test';
import assert from 'node:assert/strict';
import { advanceFlap, rotateFlap, newFlap } from './spinnerFlap.ts';

const TURN = 2 * Math.PI;
const run = (a: ReturnType<typeof newFlap>, s: number) => {
  for (let i = 0; i < Math.round(s * 60); i++) advanceFlap(a, 1 / 60);
};

void test('a spinner flap turns about as many times as the table says, then hangs straight down', () => {
  const a = newFlap();
  rotateFlap(a, 3);
  run(a, 6);
  assert.ok(Math.abs(a.spin - 3 * TURN) < 0.6 * TURN, `turned ${(a.spin / TURN).toFixed(2)}`);
  assert.ok(Math.abs(a.spin / TURN - Math.round(a.spin / TURN)) < 0.01, 'rests hanging down');
  assert.equal(a.vel, 0);
});

void test('a flap at rest does not move', () => {
  const a = newFlap();
  run(a, 1);
  assert.equal(a.spin, 0);
});

void test('a new hit while spinning never slows the flap down', () => {
  const a = newFlap();
  rotateFlap(a, 8);
  const v = a.vel;
  rotateFlap(a, 1);
  assert.equal(a.vel, v);
});
