import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readRecords, recordGame, readChosenBall, saveChosenBall, readShared, saveShared } from './records.ts';

const memory = () => {
  const m = new Map<string, string>();
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) };
};
const broken = {
  getItem: (): string | null => {
    throw new Error('blocked');
  },
  setItem: (): void => {
    throw new Error('blocked');
  },
};

void test('records start at zero', () => {
  assert.deepEqual(readRecords(memory()), { best: 0, last: 0, games: 0 });
});

void test('recordGame keeps the best, the last and counts games', () => {
  const s = memory();
  assert.deepEqual(recordGame(s, 1200), { best: 1200, last: 1200, games: 1, newBest: true });
  assert.deepEqual(recordGame(s, 800), { best: 1200, last: 800, games: 2, newBest: false });
  assert.deepEqual(readRecords(s), { best: 1200, last: 800, games: 2 });
});

void test('a zero score is not a new best', () => {
  assert.equal(recordGame(memory(), 0).newBest, false);
});

void test('garbage in storage reads as zero', () => {
  const s = memory();
  s.setItem('pdd_best', 'abc');
  s.setItem('pdd_games', '-4');
  assert.deepEqual(readRecords(s), { best: 0, last: 0, games: 0 });
});

void test('blocked or missing storage never throws', () => {
  assert.deepEqual(readRecords(broken), { best: 0, last: 0, games: 0 });
  assert.equal(recordGame(broken, 500).best, 500);
  assert.deepEqual(readRecords(null), { best: 0, last: 0, games: 0 });
  assert.equal(readChosenBall(broken), null);
  saveChosenBall(broken, 'acero');
});

void test('the chosen ball uses the key the game reads', () => {
  const s = memory();
  saveChosenBall(s, 'ocho');
  assert.equal(s.getItem('pdd_bola'), 'ocho');
  assert.equal(readChosenBall(s), 'ocho');
});

void test('the shared score is kept per post and garbage reads as 0', () => {
  const m = memory();
  assert.equal(readShared(m, 't3_a'), 0);
  saveShared(m, 't3_a', 48250);
  assert.equal(readShared(m, 't3_a'), 48250);
  // sharing on Monday's post does not mark Tuesday's
  assert.equal(readShared(m, 't3_b'), 0);
  m.setItem('pdd_shared:t3_a', 'junk');
  assert.equal(readShared(m, 't3_a'), 0);
  assert.equal(readShared(broken, 't3_a'), 0);
});
