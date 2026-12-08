import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  COMBO_WINDOW,
  MAX_POPUPS,
  advanceEffects,
  comboHeat,
  createEffects,
  cameraOffset,
  comboLevel,
  registerEvent,
  pointsTier,
  type EffectsState,
} from './effects.ts';

function tick(s: EffectsState, seconds: number, score: number): void {
  let rest = seconds;
  while (rest > 1e-6) {
    const step = Math.min(0.05, rest);
    advanceEffects(s, step, score);
    rest -= step;
  }
}

void test('tier hierarchy maps score values and kinds to 0..3', () => {
  assert.equal(pointsTier(10, 'sling'), 0);
  assert.equal(pointsTier(100, 'bumper'), 1);
  assert.equal(pointsTier(250, 'target'), 2);
  assert.equal(pointsTier(1000, 'kickout'), 2);
  assert.equal(pointsTier(0, 'gate'), 2);
  assert.equal(pointsTier(1500, 'skill'), 3);
  assert.equal(pointsTier(10000, 'rail_out'), 3);
});

void test('combo increments on scoring hits while sling only refreshes timer', () => {
  const s = createEffects(0);
  const r1 = registerEvent(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  const r2 = registerEvent(s, { kind: 'target', puntos: 250, sx: 160, sy: 210 });
  assert.equal(r1.comboRose, true);
  assert.equal(r2.comboRose, true);
  assert.equal(s.combo, 2);
  assert.equal(s.comboPoints, 350);

  tick(s, 1.5, 350);
  assert.ok(s.comboTimer < 1.0);

  const rSling = registerEvent(s, { kind: 'sling', puntos: 10, sx: 90, sy: 380 });
  assert.equal(rSling.comboRose, false);
  assert.equal(s.combo, 2);
  assert.equal(s.comboTimer, COMBO_WINDOW);
  assert.equal(s.comboPoints, 360);

  registerEvent(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  assert.equal(s.combo, 3);
  assert.equal(comboLevel(s.combo), 'warm');
  assert.equal(comboLevel(6), 'hot');
  assert.equal(comboLevel(10), 'fever');
  assert.equal(comboHeat(2), 0);
  assert.equal(comboHeat(10), 1);
});

void test('combo expiration creates summary when hits >= 3 and resets state', () => {
  const s = createEffects(0);
  for (let i = 0; i < 4; i++) {
    registerEvent(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  }
  // single huge dt hitch is clamped to DT_MAX and does not wipe the combo
  advanceEffects(s, 5, 400);
  assert.equal(s.combo, 4);

  tick(s, COMBO_WINDOW + 0.1, 400);
  assert.equal(s.combo, 0);
  assert.equal(s.comboPoints, 0);
  assert.equal(s.summary?.hits, 4);
  assert.equal(s.summary?.puntos, 400);
  tick(s, 1.6, 400);
  assert.equal(s.summary, null);
});

void test('comboClosed fires once, only for 3+ combos', () => {
  const s = createEffects(0);
  for (let i = 0; i < 3; i++) registerEvent(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let times = 0;
  for (let t = 0; t < COMBO_WINDOW + 1; t += 0.05) if (advanceEffects(s, 0.05, 0).comboClosed) times++;
  assert.equal(times, 1);
  assert.ok(s.summary && s.summary.dur === 1.5);

  const d = createEffects(0);
  for (let i = 0; i < 2; i++) registerEvent(d, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let closed = false;
  for (let t = 0; t < COMBO_WINDOW + 1; t += 0.05) closed ||= advanceEffects(d, 0.05, 0).comboClosed;
  assert.equal(closed, false);
  assert.equal(d.summary, null);
});

void test('a new hit during the summary brings the live bubble back', () => {
  const s = createEffects(0);
  for (let i = 0; i < 3; i++) registerEvent(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  tick(s, COMBO_WINDOW + 0.1, 0);
  assert.ok(s.summary);
  registerEvent(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  assert.equal(s.summary, null);
  assert.equal(s.combo, 1);
});

void test('popup pool caps at MAX_POPUPS, separates close spawns, and clamps bounds', () => {
  const s = createEffects(0);
  registerEvent(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  registerEvent(s, { kind: 'bumper', puntos: 100, sx: 142, sy: 201 });
  const p0 = s.popups[0];
  const p1 = s.popups[1];
  assert.ok(p0 && p1);
  assert.notEqual(p0.sx, p1.sx);
  assert.ok(p1.sy < p0.sy);

  // clamp extremes into visible logical playfield
  registerEvent(s, { kind: 'target', puntos: 250, sx: -50, sy: 999 });
  const clamped = s.popups[s.popups.length - 1];
  assert.ok(clamped && clamped.sx >= 24 && clamped.sy <= 480);

  for (let i = 0; i < MAX_POPUPS + 8; i++) {
    registerEvent(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  }
  assert.equal(s.popups.length, MAX_POPUPS);
});

void test('big hits trigger hitstop, trauma and flash; camera returns to zero at rest', () => {
  const s = createEffects(0);
  registerEvent(s, { kind: 'lock', puntos: 2500, sx: 150, sy: 120 });
  assert.ok(s.hitstop > 0 && s.hitstop <= 0.06);
  assert.ok(s.trauma >= 0.45);
  assert.ok(s.flash > 0);
  assert.deepEqual(cameraOffset(0, 10), { x: 0, y: 0, z: 0 });
  const off = cameraOffset(0.6, 1.2);
  assert.ok(Math.abs(off.x) > 0 || Math.abs(off.y) > 0);

  registerEvent(s, { kind: 'drain' });
  assert.equal(s.combo, 0);
  assert.ok(s.drainPulse > 0);
});

void test('new record triggers once when score exceeds positive bestScore', () => {
  const s = createEffects(1000);
  assert.equal(advanceEffects(s, 0.016, 950).newRecord, false);
  assert.equal(advanceEffects(s, 0.016, 1000).newRecord, false);
  assert.equal(advanceEffects(s, 0.016, 1050).newRecord, true);
  assert.equal(advanceEffects(s, 0.016, 2000).newRecord, false);

  const noPrevious = createEffects(0);
  assert.equal(advanceEffects(noPrevious, 0.016, 500).newRecord, false);
});

void test('comboClosed also fires once when a drain closes a 3+ combo', () => {
  const s = createEffects(0);
  for (let i = 0; i < 3; i++) registerEvent(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  registerEvent(s, { kind: 'drain' });
  assert.ok(s.summary);
  assert.equal(advanceEffects(s, 0.05, 0).comboClosed, true);
  assert.equal(advanceEffects(s, 0.05, 0).comboClosed, false);
});

void test('the piano balcony lock and its symphony get their own floating labels; the crypt keeps LOCK!', () => {
  const s = createEffects(0);
  registerEvent(s, { kind: 'lock', puntos: 3000, lights: 1, sx: 100, sy: 100 });
  registerEvent(s, { kind: 'symphony', puntos: 15000, sx: 100, sy: 100 });
  registerEvent(s, { kind: 'lock', puntos: 2500, lights: 0, sx: 100, sy: 100 });
  assert.deepEqual(s.popups.map((p) => p.sub), ['BALCONY!', 'SYMPHONY!', 'LOCK!']);
});
