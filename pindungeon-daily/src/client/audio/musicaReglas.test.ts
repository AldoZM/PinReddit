import assert from 'node:assert/strict';
import test from 'node:test';
import { TABLES } from '../../shared/tables.ts';
import type { KeyStore } from '../menu/records.ts';
import {
  TRACK_IDS,
  TRACKS,
  computeLoopBounds,
  duckProfileForEvent,
  pickAudioOrder,
  readMuted,
  saveMuted,
  trackForTable,
  trackUrls,
} from './musicaReglas.ts';

function memStore(): KeyStore {
  const m = new Map<string, string>();
  return {
    getItem: (k) => m.get(k) ?? null,
    setItem: (k, v) => {
      m.set(k, v);
    },
  };
}

void test('every daily table maps to its dedicated song track and piano is pre-mapped', () => {
  for (const t of TABLES) {
    const id = trackForTable(t);
    assert.notEqual(id, 'main_theme', `table ${t} should have its own song`);
    assert.ok(TRACKS[id], `missing track info for ${id}`);
  }
  assert.equal(trackForTable('piano'), 'bgm_piano');
  assert.equal(trackForTable(null), 'main_theme');
  assert.equal(trackForTable('unknown_table'), 'main_theme');
});

void test('all 7 tracks have valid tempos, durations, and web URLs', () => {
  assert.equal(TRACK_IDS.length, 7);
  for (const id of TRACK_IDS) {
    const info = TRACKS[id];
    assert.ok(info.bpm >= 100 && info.bpm <= 160);
    assert.ok(info.loopSec > 40 && info.loopSec < 65);
    const urls = trackUrls(id);
    assert.equal(urls.ogg, `assets/music/${id}.ogg`);
    assert.equal(urls.m4a, `assets/music/${id}.m4a`);
  }
});

void test('pickAudioOrder prefers opus when supported and m4a on Safari/iOS', () => {
  assert.deepEqual(pickAudioOrder(true), ['ogg', 'm4a']);
  assert.deepEqual(pickAudioOrder(false), ['m4a', 'ogg']);
});

void test('duckProfileForEvent ducks major moments and ignores rapid hits', () => {
  assert.ok(duckProfileForEvent('game_over') !== null);
  assert.ok(duckProfileForEvent('new_record') !== null);
  assert.ok(duckProfileForEvent('lock') !== null);
  assert.ok(duckProfileForEvent('portal') !== null);
  assert.ok(duckProfileForEvent('skill') !== null);
  assert.ok(duckProfileForEvent('rail_out', 'balcon') !== null);
  assert.ok(duckProfileForEvent('rail_out', 'hotel') !== null);
  assert.equal(duckProfileForEvent('rail_out', 'domo'), null);
  assert.equal(duckProfileForEvent('bumper'), null);
  assert.equal(duckProfileForEvent('sling'), null);
});

void test('computeLoopBounds keeps exact opus length and trims AAC priming padding', () => {
  assert.deepEqual(computeLoopBounds(60.002, 60.0), { start: 0, end: 60.002 });
  const aac = computeLoopBounds(60.065, 60.0);
  assert.equal(aac.start, 0.044);
  assert.ok(Math.abs(aac.end - 60.044) < 1e-6);
  assert.deepEqual(computeLoopBounds(0, 60.0), { start: 0, end: 0 });
});

void test('mute state persists and survives blocked storage', () => {
  const s = memStore();
  assert.equal(readMuted(s), false);
  saveMuted(s, true);
  assert.equal(readMuted(s), true);
  saveMuted(s, false);
  assert.equal(readMuted(s), false);

  const broken: KeyStore = {
    getItem: () => {
      throw new Error('blocked');
    },
    setItem: () => {
      throw new Error('blocked');
    },
  };
  assert.equal(readMuted(broken), false);
  assert.doesNotThrow(() => saveMuted(broken, true));
});
