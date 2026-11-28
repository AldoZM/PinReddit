import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  SHAPES,
  capRadius,
  createDrive,
  createLiquid,
  driveStep,
  level,
  liquidDots,
  look,
  stepLiquid,
  surfaceNormal,
  type LiquidSpec,
} from './liquid.ts';

const spec = (fill: number): LiquidSpec => ({ fill, ramp: ['ffffff', 'aaaaaa', '777777', '333333'], floaters: [] });
const gelatina: LiquidSpec = {
  fill: 0.75,
  ramp: ['2ce8f5', '0099db', '124e89', '193c3e'],
  floaters: [
    { shape: 'dagger', cols: ['c0cbdc', 'feae34'], off: -0.25, pos: 0.2 },
    { shape: 'coin', cols: ['feae34', 'fee761'], off: 0.3, pos: 0.3 },
  ],
};
const steps = (n: number, f: () => void) => {
  for (let i = 0; i < n; i++) f();
};

void test('level of half a sphere is the center, fuller sits lower', () => {
  assert.ok(Math.abs(level(0.5)) < 1e-6);
  assert.ok(level(0.75) < level(0.42));
});

void test('the surface settles at rest', () => {
  const l = createLiquid(spec(0.5));
  l.theta = 0.8;
  steps(120, () => stepLiquid(l, 0, 0, 1 / 60, 720));
  assert.ok(Math.abs(l.theta) < 0.02, `theta ${l.theta}`);
});

void test('a sideways push tilts the surface the other way', () => {
  const a = createLiquid(spec(0.5));
  steps(60, () => stepLiquid(a, 2000, 0, 1 / 60, 720));
  assert.ok(a.theta < 0);
  const b = createLiquid(spec(0.5));
  steps(60, () => stepLiquid(b, -2000, 0, 1 / 60, 720));
  assert.ok(b.theta > 0);
});

void test('the wave amplitude is capped', () => {
  const l = createLiquid(spec(0.5));
  steps(200, () => stepLiquid(l, 0, 0, 1 / 60, 720, 0.12));
  assert.ok(l.amp <= 0.22);
});

void test('a huge dt stays stable', () => {
  const l = createLiquid(spec(0.5));
  l.theta = 0.8;
  stepLiquid(l, 3000, -3000, 5, 720, 0.12);
  assert.ok(Number.isFinite(l.theta));
  assert.ok(Math.abs(l.theta) < Math.PI);
});

void test('bubbles stay inside the glass', () => {
  const l = createLiquid(spec(0.6), 7);
  steps(300, () => stepLiquid(l, 0, 0, 1 / 60, 720));
  for (const b of l.bubbles) assert.ok(b.x * b.x + b.y * b.y < 0.9);
});

void test('look finds the liquid below, air above and nothing outside', () => {
  const l = createLiquid(spec(0.5));
  assert.equal(look(l, 0, 0.6)?.kind, 'body');
  assert.equal(look(l, 0, -0.6), null);
  assert.equal(look(l, 2, 0), null);
});

void test('surface normal at rest and cap radius', () => {
  const l = createLiquid(spec(0.5));
  const [x, y, z] = surfaceNormal(l);
  assert.ok(Math.abs(x) < 1e-3 && Math.abs(y + 0.55) < 1e-3 && Math.abs(z - 0.835) < 1e-3, `${x} ${y} ${z}`);
  assert.equal(capRadius(0), 1);
  assert.equal(capRadius(1), 0);
  assert.equal(capRadius(1.2), 0);
});

void test('liquid dots of gelatina are its floater pixels inside the ball', () => {
  const l = createLiquid(gelatina);
  const count = (rows: readonly string[]) => rows.join('').replace(/\./g, '').length;
  const dots = liquidDots(l);
  assert.equal(l.bubbles.length, 0);
  assert.equal(dots.length, count(SHAPES.dagger ?? []) + count(SHAPES.coin ?? []));
  for (const d of dots) assert.ok(d.x * d.x + d.y * d.y < 1);
});

void test('drive from the physics velocity: steady rolling makes no waves', () => {
  const d = createDrive();
  // same velocity every frame, frame times that jitter like 144 Hz with fixed physics steps
  const dts = [1 / 144, 1 / 120, 1 / 160, 1 / 144, 1 / 130];
  let kicks = 0;
  for (let i = 0; i < 50; i++) {
    const r = driveStep(d, 300, -400, dts[i % dts.length] ?? 1 / 144);
    kicks += r.kick > 0 ? 1 : 0;
    if (i > 0) assert.equal(Math.hypot(r.ax, r.ay), 0);
  }
  assert.equal(kicks, 0);
});

void test('drive from the physics velocity: a hit kicks the wave', () => {
  const d = createDrive();
  driveStep(d, 0, -400, 1 / 60);
  const r = driveStep(d, 0, 600, 1 / 60);
  assert.ok(r.kick > 0 && r.kick <= 0.12);
  assert.ok(r.ay > 0);
});
