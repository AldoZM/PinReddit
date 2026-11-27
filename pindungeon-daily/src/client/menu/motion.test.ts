import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SETTLE_S, dropPose, pickBall, logicalSize, wrapIndex } from './motion.ts';

void test('drop starts fully above the rest spot and lands at 0.45 s', () => {
  assert.equal(dropPose(0, 120).y, -120);
  assert.ok(Math.abs(dropPose(0.449, 120).y) < 1);
});

void test('drop squashes on the first impact and reports it', () => {
  const p = dropPose(0.48, 120);
  assert.equal(p.y, 0);
  assert.ok(p.sx > 1 && p.sy < 1);
  assert.ok(p.impact);
  assert.equal(dropPose(0.6, 120).impact, false);
});

void test('drop bounces up between impacts', () => {
  assert.ok(dropPose(0.68, 120).y < -15);
  assert.ok(dropPose(0.96, 120).y < -3);
});

void test('ball rests still until it settles, then spin eases in and keeps going', () => {
  const rest = dropPose(SETTLE_S, 120);
  assert.deepEqual([rest.y, rest.sx, rest.sy, rest.spin], [0, 1, 1, 0]);
  const a = dropPose(SETTLE_S + 0.3, 120).spin;
  const b = dropPose(SETTLE_S + 0.6, 120).spin;
  const c = dropPose(SETTLE_S + 2, 120).spin;
  assert.ok(a > 0 && b > a && c > b);
  // continuous where the ease-in ends
  assert.ok(Math.abs(dropPose(SETTLE_S + 0.6001, 120).spin - b) < 0.01);
});

void test('pickBall returns null for an empty list', () => {
  assert.equal(pickBall([], () => 0), null);
});

void test('pickBall uses the random value to choose', () => {
  assert.equal(pickBall(['a', 'b', 'c'], () => 0), 'a');
  assert.equal(pickBall(['a', 'b', 'c'], () => 0.99), 'c');
});

void test('pickBall never repeats the ball it must avoid when there is another', () => {
  for (const r of [0, 0.34, 0.5, 0.99]) assert.notEqual(pickBall(['a', 'b', 'c'], () => r, 'b'), 'b');
  assert.equal(pickBall(['a'], () => 0.5, 'a'), 'a');
});

void test('logicalSize keeps at least 400 x 320 and grows along the extra side', () => {
  assert.deepEqual(logicalSize(400, 320), { w: 400, h: 320 });
  assert.deepEqual(logicalSize(800, 640), { w: 400, h: 320 });
  assert.deepEqual(logicalSize(400, 520), { w: 400, h: 520 });
  assert.deepEqual(logicalSize(1000, 500), { w: 640, h: 320 });
});

void test('logicalSize survives a zero-sized viewport', () => {
  assert.deepEqual(logicalSize(0, 0), { w: 400, h: 320 });
});

void test('wrapIndex wraps both ways', () => {
  assert.equal(wrapIndex(-1, 50), 49);
  assert.equal(wrapIndex(50, 50), 0);
  assert.equal(wrapIndex(7, 50), 7);
});
