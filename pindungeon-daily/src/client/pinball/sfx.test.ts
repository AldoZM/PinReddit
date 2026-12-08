import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { chargeCue, eventCues, filesOf, NEW_RECORD_DELAY, pickVariation, rateJitter, releaseSound, SERVE_DELAY, tickRate } from './sfx.ts';

const manifest = JSON.parse(
  readFileSync(new URL('../../../public/assets/sfx/sfx_manifest.json', import.meta.url), 'utf8'),
);

void test('the shipped manifest gives flipper_up its three files', () => {
  assert.deepEqual(filesOf(manifest).flipper_up, [
    'sfx_flipper_up_01.m4a',
    'sfx_flipper_up_02.m4a',
    'sfx_flipper_up_03.m4a',
  ]);
});

void test('a manifest without sounds gives nothing to load', () => {
  assert.deepEqual(filesOf({}), {});
  assert.deepEqual(filesOf({ sounds: { x: { files: [] } } }), {});
});

void test('a variation never repeats the previous one', () => {
  for (const rnd of [0, 0.2, 0.5, 0.99]) {
    for (let last = 0; last < 3; last++) {
      const v = pickVariation(3, last, rnd);
      assert.ok(v >= 0 && v < 3, `${v}`);
      assert.notEqual(v, last);
    }
  }
  assert.equal(pickVariation(1, 0, 0.7), 0);
  assert.equal(pickVariation(2, -1, 0.99), 1);
});

void test('pitch jitter stays inside +-30 cents', () => {
  assert.equal(rateJitter(0.5), 1);
  assert.ok(Math.abs(rateJitter(0) - 2 ** (-30 / 1200)) < 1e-12);
  assert.ok(Math.abs(rateJitter(1) - 2 ** (30 / 1200)) < 1e-12);
});

void test('plunger tick rises from 0.85 to 1.45 in steps of 10 %', () => {
  assert.equal(tickRate(0), 0.85);
  assert.equal(tickRate(9), 0.85);
  assert.ok(Math.abs(tickRate(50) - 1.15) < 1e-12);
  assert.ok(Math.abs(tickRate(100) - 1.45) < 1e-12);
});

void test('a strong pull releases the hard plunger sound', () => {
  assert.equal(releaseSound(0.3), 'plunger_release_soft');
  assert.equal(releaseSound(0.6), 'plunger_release_hard');
});

const names = (ev: Parameters<typeof eventCues>[0]) => eventCues(ev).map((c) => c.name);

void test('table events map to their sounds', () => {
  assert.deepEqual(names({ kind: 'bumper' }), ['bumper_mech']);
  assert.deepEqual(names({ kind: 'target' }), ['target_mech']);
  assert.deepEqual(names({ kind: 'sling' }), ['sling']);
  assert.deepEqual(names({ kind: 'game_over' }), ['game_over']);
  assert.deepEqual(names({ kind: 'rail_in', wire: 'domo' }), ['rail_in']);
  assert.deepEqual(names({ kind: 'rail_back', wire: 'domo' }), ['rail_back']);
  assert.deepEqual(names({ kind: 'rail_out', wire: 'domo' }), ['rail_out']);
  assert.deepEqual(names({ kind: 'lock' }), ['lock_in']);
  assert.deepEqual(names({ kind: 'lock_fire' }), ['lock_fire']);
  assert.deepEqual(names({ kind: 'kickout' }), ['kickout_in']);
  assert.deepEqual(names({ kind: 'kickout_fire' }), ['kickout_fire']);
  assert.deepEqual(names({ kind: 'skill' }), ['skill_shot']);
  assert.deepEqual(names({ kind: 'nudge' }), []);
});

void test('a drained ball is served again after the drain sound', () => {
  assert.deepEqual(eventCues({ kind: 'drain' }), [{ name: 'drain', delay: 0 }, { name: 'ball_serve', delay: SERVE_DELAY }]);
  assert.ok(SERVE_DELAY >= 0.4, 'the drain sound lasts 0.4 s');
});

void test('a gate that still stands saves, the last hit breaks it', () => {
  assert.deepEqual(names({ kind: 'gate', remaining: 1 }), ['valla_save']);
  assert.deepEqual(names({ kind: 'gate', remaining: 0 }), ['valla_break']);
});

void test('the big rails (balcony, rooftop) also fire the knocker', () => {
  assert.deepEqual(names({ kind: 'rail_out', wire: 'balcon' }), ['rail_out', 'knocker']);
  assert.deepEqual(names({ kind: 'rail_out', wire: 'hotel' }), ['rail_out', 'knocker']);
});

void test('a full pull plays plunger_max instead of the ratchet tick', () => {
  assert.deepEqual(chargeCue(90), { name: 'plunger_tick', rate: tickRate(90) });
  assert.deepEqual(chargeCue(100), { name: 'plunger_max', rate: 1 });
});

void test('the new record fanfare waits for the game over melody', () => {
  assert.ok(NEW_RECORD_DELAY >= 1.5, 'game_over lasts 1.5 s');
});

void test('the shipped manifest has every sound the game plays, and rail_loop loops', () => {
  const files = filesOf(manifest);
  const kinds = ['bumper', 'target', 'sling', 'drain', 'game_over', 'rail_in', 'rail_back', 'lock', 'lock_fire', 'kickout', 'kickout_fire', 'skill'];
  const played = new Set([
    ...kinds.flatMap((kind) => names({ kind })),
    ...names({ kind: 'gate', remaining: 1 }),
    ...names({ kind: 'gate', remaining: 0 }),
    ...names({ kind: 'rail_out', wire: 'balcon' }),
    'flipper_up', 'flipper_down', 'plunger_tick', 'plunger_max', 'plunger_release_soft', 'plunger_release_hard', 'new_record', 'rail_loop',
  ]);
  for (const n of played) assert.ok(files[n], `${n} missing from the manifest`);
  assert.equal(played.size, 25);
  assert.equal((manifest as { sounds: Record<string, { loop?: boolean }> }).sounds.rail_loop?.loop, true);
});

void test('the balcony symphony fires the knocker (the lock arrival already played lock_in)', () => {
  assert.deepEqual(names({ kind: 'symphony' }), ['knocker']);
});

void test('a spinner ticks once per turn, up to 8 ticks, each a little later', () => {
  const cues = eventCues({ kind: 'spinner', turns: 3 });
  assert.deepEqual(cues.map((c) => c.name), ['plunger_tick', 'plunger_tick', 'plunger_tick']);
  assert.ok(cues[0]!.delay === 0 && cues[1]!.delay > 0 && cues[2]!.delay > cues[1]!.delay);
  assert.equal(eventCues({ kind: 'spinner', turns: 20 }).length, 8);
});
