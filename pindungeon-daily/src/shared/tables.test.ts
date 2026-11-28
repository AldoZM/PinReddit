import { test } from 'node:test';
import assert from 'node:assert/strict';
import { TABLES, isTable, tableOfDay } from './tables.ts';

const DAY = 86_400_000;

void test('five days in a row play the five tables, then the rotation starts again', () => {
  const start = Date.UTC(2026, 10, 28, 15);
  const week = Array.from({ length: 6 }, (_, i) => tableOfDay(start + i * DAY));
  assert.equal(new Set(week.slice(0, 5)).size, 5);
  assert.equal(week[5], week[0]);
});

void test('the table changes at midnight UTC, not during the day', () => {
  const midnight = Date.UTC(2026, 10, 28);
  assert.equal(tableOfDay(midnight), tableOfDay(midnight + DAY - 1));
  assert.notEqual(tableOfDay(midnight - 1), tableOfDay(midnight));
});

void test('only the five table ids are tables', () => {
  for (const t of TABLES) assert.ok(isTable(t));
  assert.ok(!isTable('mesa'));
  assert.ok(!isTable(3));
  assert.ok(!isTable(undefined));
});
