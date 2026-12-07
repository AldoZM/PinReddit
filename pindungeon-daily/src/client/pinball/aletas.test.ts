import { test } from 'node:test';
import assert from 'node:assert/strict';
import { avanzarAleta, girarAleta, nuevaAleta } from './aletas.ts';

const VUELTA = 2 * Math.PI;
const correr = (a: ReturnType<typeof nuevaAleta>, s: number) => {
  for (let i = 0; i < Math.round(s * 60); i++) avanzarAleta(a, 1 / 60);
};

void test('a spinner flap turns about as many times as the table says, then hangs straight down', () => {
  const a = nuevaAleta();
  girarAleta(a, 3);
  correr(a, 6);
  assert.ok(Math.abs(a.giro - 3 * VUELTA) < 0.6 * VUELTA, `turned ${(a.giro / VUELTA).toFixed(2)}`);
  assert.ok(Math.abs(a.giro / VUELTA - Math.round(a.giro / VUELTA)) < 0.01, 'rests hanging down');
  assert.equal(a.vel, 0);
});

void test('a flap at rest does not move', () => {
  const a = nuevaAleta();
  correr(a, 1);
  assert.equal(a.giro, 0);
});

void test('a new hit while spinning never slows the flap down', () => {
  const a = nuevaAleta();
  girarAleta(a, 8);
  const v = a.vel;
  girarAleta(a, 1);
  assert.equal(a.vel, v);
});
