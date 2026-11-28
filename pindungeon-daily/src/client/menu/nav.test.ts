import { test } from 'node:test';
import assert from 'node:assert/strict';
import { WIPE_S, createNav, navigate, stepNav, coverage, closeAll, reveal, wipeSize } from './nav.ts';

const run = (nav: ReturnType<typeof createNav>, seconds: number) => {
  let n = nav;
  for (let t = 0; t < seconds; t += 1 / 60) n = stepNav(n, 1 / 60);
  return n;
};

void test('a new nav sits idle on the title, uncovered', () => {
  const n = createNav();
  assert.equal(n.screen, 'title');
  assert.equal(coverage(n), 0);
});

void test('navigate covers the screen, swaps it while covered, then uncovers', () => {
  let n = navigate(createNav(), 'balls');
  assert.equal(n.screen, 'title');
  n = run(n, WIPE_S * 0.5);
  assert.ok(coverage(n) > 0.3 && coverage(n) < 0.7);
  assert.equal(n.screen, 'title');
  n = run(n, WIPE_S * 0.6);
  assert.equal(n.screen, 'balls');
  n = run(n, WIPE_S * 1.2);
  assert.equal(n.phase, 'idle');
  assert.equal(coverage(n), 0);
});

void test('navigate is ignored while a wipe runs or toward the same screen', () => {
  const busy = navigate(createNav(), 'balls');
  assert.equal(navigate(busy, 'record'), busy);
  const idle = createNav();
  assert.equal(navigate(idle, 'title'), idle);
});

void test('closeAll stays covered until reveal', () => {
  let n = run(closeAll(createNav()), WIPE_S * 3);
  assert.equal(n.phase, 'covered');
  assert.equal(coverage(n), 1);
  n = reveal(n, 'title');
  assert.equal(n.phase, 'opening');
  n = run(n, WIPE_S * 1.2);
  assert.equal(coverage(n), 0);
});

void test('reveal halfway through a close opens from the same coverage without a jump', () => {
  const half = run(closeAll(createNav()), WIPE_S * 0.5);
  const back = reveal(half, 'title');
  assert.ok(Math.abs(coverage(back) - coverage(half)) < 1e-9);
});

void test('wipeSize is empty at 0, full everywhere at 1, and the origin fills first', () => {
  assert.equal(wipeSize(0, 0), 0);
  assert.equal(wipeSize(1, 1), 1);
  assert.equal(wipeSize(1, 0), 1);
  assert.ok(wipeSize(0.4, 0) > wipeSize(0.4, 0.6));
});

void test('an opening wipe clears the origin first and the edges last', () => {
  assert.equal(wipeSize(0.4, 0, true), 0);
  assert.ok(wipeSize(0.4, 1, true) > 0);
  assert.equal(wipeSize(1, 0, true), 1);
  assert.equal(wipeSize(1, 1, true), 1);
});

void test('record can open the share screen', () => {
  assert.equal(navigate(createNav('record'), 'share').phase, 'closing');
});

void test('the play screen opens from the title and goes back', () => {
  let n = run(navigate(createNav(), 'play'), WIPE_S * 2.5);
  assert.equal(n.screen, 'play');
  assert.equal(coverage(n), 0);
  n = run(navigate(n, 'title'), WIPE_S * 2.5);
  assert.equal(n.screen, 'title');
});
