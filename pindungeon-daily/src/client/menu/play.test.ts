import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pickTable, readPlayChoice, savePlayChoice } from './play.ts';
import { TABLES, TABLE_NAMES } from '../../shared/tables.ts';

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
const ALL = TABLES;
const SIN_GEMINI = TABLES.filter((t) => t !== 'gemini');

void test('every table has its display name', () => {
  assert.deepEqual(TABLE_NAMES, {
    gemini: 'CRYPT TABLE',
    ciberciudad: 'NEON CITY',
    espacio: 'SPACE STATION',
    templo: 'JUNGLE TEMPLE',
    nocturna: 'NIGHT CITY',
    piano: 'GRAND PIANO',
  });
});

void test('a saved free choice reads back', () => {
  const s = memory();
  savePlayChoice(s, { mode: 'free', table: 'templo' });
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'free', table: 'templo' });
  savePlayChoice(s, { mode: 'daily' });
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
});

void test('nothing saved, garbage, unknown or unavailable table, or blocked storage read as daily', () => {
  assert.deepEqual(readPlayChoice(memory(), ALL), { mode: 'daily' });
  const s = memory();
  s.setItem('pdd_jugar', 'junk');
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
  s.setItem('pdd_jugar', 'free:luna');
  assert.deepEqual(readPlayChoice(s, ALL), { mode: 'daily' });
  s.setItem('pdd_jugar', 'free:gemini');
  assert.deepEqual(readPlayChoice(s, SIN_GEMINI), { mode: 'daily' });
  assert.deepEqual(readPlayChoice(broken, ALL), { mode: 'daily' });
  assert.deepEqual(readPlayChoice(null, ALL), { mode: 'daily' });
  savePlayChoice(broken, { mode: 'daily' }); // does not throw
});

const base: Parameters<typeof pickTable>[0] = { query: null, choice: { mode: 'daily' }, postTable: null, dayTable: 'espacio', available: ALL };

void test('pickTable: ?mesa= wins and counts as free play', () => {
  assert.deepEqual(pickTable({ ...base, query: 'templo', postTable: 'nocturna' }), { table: 'templo', mode: 'free' });
});

void test('pickTable: a free choice beats the post table', () => {
  assert.deepEqual(pickTable({ ...base, choice: { mode: 'free', table: 'gemini' }, postTable: 'nocturna' }), { table: 'gemini', mode: 'free' });
});

void test('pickTable: daily uses the post table, then the table of the day', () => {
  assert.deepEqual(pickTable({ ...base, postTable: 'nocturna' }), { table: 'nocturna', mode: 'daily' });
  assert.deepEqual(pickTable(base), { table: 'espacio', mode: 'daily' });
});

void test('pickTable skips tables this build does not have', () => {
  const sin = { ...base, available: SIN_GEMINI };
  assert.deepEqual(pickTable({ ...sin, query: 'gemini' }), { table: 'espacio', mode: 'daily' });
  assert.deepEqual(pickTable({ ...sin, dayTable: 'gemini' }), { table: 'ciberciudad', mode: 'daily' });
  assert.deepEqual(pickTable({ ...sin, query: 'xyz', postTable: 'xyz' }), { table: 'espacio', mode: 'daily' });
});
