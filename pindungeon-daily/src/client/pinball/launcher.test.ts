import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  createLauncher,
  start,
  advance,
  letGo,
  percent,
  inBand,
  zone,
  tug,
  shake,
  shownCharge,
  VELOCITY,
  T_RELEASE,
  DT_MAX,
} from './launcher.ts';

const F = { min: 0.72, max: 0.84 };
const near = (a: number, b: number, tol = 1e-9) => assert.ok(Math.abs(a - b) <= tol, `${a} vs ${b}`);
function load(seg: number) {
  const l = createLauncher();
  start(l);
  for (let i = 0; i < Math.round(seg * 60); i++) advance(l, 1 / 60);
  return l;
}

void test('charge takes 2 s to reach 100% and stays there', () => {
  assert.equal(VELOCITY, 0.5);
  near(load(1).charge, 0.5);
  assert.equal(percent(load(2).charge), 100);
  assert.equal(load(3).charge, 1);
});

void test('an idle launcher does not charge', () => {
  const l = createLauncher();
  advance(l, 1);
  assert.equal(l.phase, 'listo');
  assert.equal(l.charge, 0);
});

void test('a long frame is clamped', () => {
  const l = createLauncher();
  start(l);
  advance(l, 5);
  near(l.charge, DT_MAX * VELOCITY);
});

void test('percent is the rounded whole number', () => {
  assert.equal(percent(0), 0);
  assert.equal(percent(0.746), 75);
  assert.equal(percent(1.2), 100);
  assert.equal(percent(-1), 0);
});

void test('band includes both edges', () => {
  assert.equal(inBand(0.72, F), true);
  assert.equal(inBand(0.84, F), true);
  assert.equal(inBand(0.71, F), false);
  assert.equal(inBand(0.85, F), false);
  assert.equal(inBand(0.78, null), false);
});

void test('zone limits', () => {
  assert.equal(zone(0.35, null), 'low');
  assert.equal(zone(0.36, null), 'media');
  assert.equal(zone(0.7, null), 'media');
  assert.equal(zone(0.71, null), 'high');
  assert.equal(zone(0.99, null), 'high');
  assert.equal(zone(1, null), 'max');
  assert.equal(zone(0.78, F), 'skill');
  assert.equal(zone(0.78, null), 'high');
  assert.equal(zone(1, F), 'max');
});

void test('release returns the charge and animates the plunger back in 0.14 s', () => {
  const l = load(1);
  const c = letGo(l);
  near(c, 0.5);
  assert.equal(l.phase, 'soltando');
  near(tug(l), 0.5);
  near(shownCharge(l), 0.5);
  advance(l, T_RELEASE * 0.35);
  near(tug(l), -0.08, 0.005); // overshoot
  advance(l, T_RELEASE);
  assert.equal(l.phase, 'listo');
  assert.equal(tug(l), 0);
  near(shownCharge(l), 0.5);
});

void test('pull follows the charge while holding', () => {
  const l = load(1);
  near(tug(l), 0.5);
  assert.equal(tug(createLauncher()), 0);
});

void test('shake only above 85% while charging', () => {
  assert.equal(shake(load(1)), 0);
  const l = load(2);
  const s = shake(l);
  assert.ok(s >= -1 && s <= 1);
  letGo(l);
  assert.equal(shake(l), 0);
});
