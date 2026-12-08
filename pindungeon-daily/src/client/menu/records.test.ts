import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  dailyKey,
  readDailyBest,
  readTableBest,
  readRecords,
  recordGame,
  readChosenBall,
  saveChosenBall,
  readShared,
  saveShared,
} from './records.ts';
import type { Where } from './records.ts';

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
const TODAY: Where = { mode: 'daily', key: 't3_hoy' };

void test('dailyKey is the post, or the UTC date outside Reddit', () => {
  assert.equal(dailyKey('t3_abc', 0), 't3_abc');
  assert.equal(dailyKey(null, Date.UTC(2026, 10, 28, 23, 59)), '2026-11-28');
});

void test('records start at zero', () => {
  assert.deepEqual(readRecords(memory(), 't3_hoy'), { best: 0, last: 0, games: 0 });
});

void test('a daily game keeps the best of that post, the last and counts games', () => {
  const s = memory();
  assert.deepEqual(recordGame(s, 1200, TODAY), { best: 1200, last: 1200, games: 1, newBest: true });
  assert.deepEqual(recordGame(s, 800, TODAY), { best: 1200, last: 800, games: 2, newBest: false });
  assert.deepEqual(readRecords(s, 't3_hoy'), { best: 1200, last: 800, games: 2 });
});

void test("each post starts its own daily best", () => {
  const s = memory();
  recordGame(s, 5000, { mode: 'daily', key: 't3_lunes' });
  assert.equal(readDailyBest(s, 't3_martes'), 0);
  assert.equal(readRecords(s, 't3_martes').best, 0);
});

void test('free play keeps a best per table and never touches the daily best', () => {
  const s = memory();
  assert.deepEqual(recordGame(s, 9000, { mode: 'free', table: 'templo' }), { best: 9000, last: 9000, games: 1, newBest: true });
  recordGame(s, 300, { mode: 'free', table: 'espacio' });
  assert.equal(readTableBest(s, 'templo'), 9000);
  assert.equal(readTableBest(s, 'espacio'), 300);
  assert.equal(readTableBest(s, 'nocturna'), 0);
  assert.equal(readDailyBest(s, 't3_hoy'), 0);
  assert.equal(readRecords(s, 't3_hoy').games, 2);
});

void test('the old global best is ignored', () => {
  const s = memory();
  s.setItem('pdd_best', '99999');
  assert.equal(readRecords(s, 't3_hoy').best, 0);
});

void test('a zero score is not a new best', () => {
  assert.equal(recordGame(memory(), 0, TODAY).newBest, false);
});

void test('garbage in storage reads as zero', () => {
  const s = memory();
  s.setItem('pdd_best:t3_hoy', 'abc');
  s.setItem('pdd_best_mesa:templo', '-3');
  s.setItem('pdd_games', '-4');
  assert.deepEqual(readRecords(s, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(readTableBest(s, 'templo'), 0);
});

void test('blocked or missing storage never throws', () => {
  assert.deepEqual(readRecords(broken, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(recordGame(broken, 500, TODAY).best, 500);
  assert.equal(recordGame(broken, 500, { mode: 'free', table: 'templo' }).best, 500);
  assert.deepEqual(readRecords(null, 't3_hoy'), { best: 0, last: 0, games: 0 });
  assert.equal(readTableBest(null, 'templo'), 0);
  assert.equal(readChosenBall(broken), null);
  saveChosenBall(broken, 'blanca');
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
