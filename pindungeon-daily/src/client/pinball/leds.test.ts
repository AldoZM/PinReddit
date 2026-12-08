import { test } from 'node:test';
import assert from 'node:assert/strict';
import { N_LEDS, inStripe, ledState, comboLedState } from './leds.ts';

const F = { min: 0.72, max: 0.84 };

const lit = (
  pct: number,
  band: typeof F | null,
  flash = false,
  blink = false
) => ledState({ visible: true, pct, band }, flash, blink);

void test('band covers leds 14 to 16', () => {
  assert.deepEqual(
    [13, 14, 15, 16, 17].map((i) => inStripe(i, F)),
    [false, true, true, true, false]
  );
  assert.equal(inStripe(15, null), false);
});

void test('hidden charge lights nothing', () => {
  const leds = ledState({ visible: false, pct: 80, band: F }, false, false);
  assert.equal(leds.length, N_LEDS);
  assert.equal(leds.filter((l) => l.modo === 'prendido').length, 0);
  assert.deepEqual(
    [14, 15, 16].map((i) => leds[i]?.modo),
    ['stripe', 'stripe', 'stripe']
  );
  assert.equal(leds[13]?.modo, 'off');
  assert.equal(leds[14]?.color, null);
});

void test('half charge lights 10 leds green then yellow', () => {
  const leds = lit(50, null);
  const on = leds.flatMap((l, i) => (l.modo === 'prendido' ? [i] : []));
  assert.deepEqual(on, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
  for (let i = 0; i <= 6; i++) assert.equal(leds[i]?.color, '#63c74d');
  for (let i = 7; i <= 9; i++) assert.equal(leds[i]?.color, '#fee761');
  assert.equal(leds.filter((l) => l.modo === 'stripe').length, 0);
});

void test('band leds glow cyan while the skill shot is on', () => {
  const leds = lit(80, F);
  assert.equal(leds.filter((l) => l.modo === 'prendido').length, 16);
  assert.equal(leds[14]?.color, '#2ce8f5');
  assert.equal(leds[15]?.color, '#2ce8f5');
  assert.equal(leds[13]?.color, '#fee761');
  assert.equal(leds[16]?.modo, 'stripe');
});

void test('full charge is red on top and blinks', () => {
  const leds = lit(100, null);
  assert.equal(leds.filter((l) => l.modo === 'prendido').length, 20);
  assert.equal(leds[19]?.color, '#ff0044');
  const off = lit(100, null, false, true);
  assert.equal(off.filter((l) => l.modo === 'prendido').length, 0);
});

void test('skill flash lights them all', () => {
  const cyan = ledState(
    { visible: false, pct: 0, band: null },
    true,
    false
  );
  assert.equal(
    cyan.filter((l) => l.modo === 'prendido' && l.color === '#2ce8f5').length,
    20
  );
  const white = ledState(
    { visible: false, pct: 0, band: null },
    true,
    true
  );
  assert.equal(
    white.filter((l) => l.modo === 'prendido' && l.color === '#ffffff').length,
    20
  );
});

void test('combo off lights no left rail leds', () => {
  const low = comboLedState({ hits: 1, progressValue: 1, level: 'none' }, false);
  assert.equal(low.length, N_LEDS);
  assert.equal(low.filter((l) => l.modo === 'prendido').length, 0);

  const empty = comboLedState({ hits: 5, progressValue: 0, level: 'warm' }, false);
  assert.equal(empty.filter((l) => l.modo === 'prendido').length, 0);
});

void test('warm combo lights leds proportionally to remaining timer in gold', () => {
  const leds = comboLedState({ hits: 4, progressValue: 0.5, level: 'warm' }, false);
  const on = leds.flatMap((l, i) => (l.modo === 'prendido' ? [i] : []));
  assert.deepEqual(on, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
  for (let i = 0; i < 10; i++) assert.equal(leds[i]?.color, '#fee761');
});

void test('hot combo grades orange to red along lit leds', () => {
  const leds = comboLedState({ hits: 7, progressValue: 1, level: 'hot' }, false);
  assert.equal(leds.filter((l) => l.modo === 'prendido').length, 20);
  assert.equal(leds[0]?.color, '#f77622');
  assert.equal(leds[19]?.color, '#e43b44');
});

void test('fever combo alternates cyan and white across active leds', () => {
  const a = comboLedState({ hits: 10, progressValue: 0.75, level: 'fever' }, false);
  const b = comboLedState({ hits: 10, progressValue: 0.75, level: 'fever' }, true);
  assert.equal(a.filter((l) => l.modo === 'prendido').length, 15);
  assert.equal(a[0]?.color, '#2ce8f5');
  assert.equal(a[1]?.color, '#ffffff');
  assert.equal(b[0]?.color, '#ffffff');
  assert.equal(b[1]?.color, '#2ce8f5');
});
