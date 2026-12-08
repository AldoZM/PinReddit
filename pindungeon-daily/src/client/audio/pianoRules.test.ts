import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  CHORD_PROGRESSIONS,
  KEYBOARD_WHITE_MIDI,
  OCTAVE_TARGET,
  RAIL_MELODIES,
  advanceChord,
  createPianoState,
  currentChord,
  midiToFreq,
  noteName,
  pianoForEvent,
  pitchClass,
  stepPianoRail,
} from './pianoRules.ts';

void test('MIDI helpers compute concert pitch frequencies, pitch classes, and names accurately', () => {
  assert.equal(midiToFreq(69), 440);
  assert.ok(Math.abs(midiToFreq(60) - 261.6256) < 0.001);
  assert.equal(pitchClass(60), 0); // C
  assert.equal(pitchClass(76), 4); // E
  assert.equal(noteName(60), 'C4');
  assert.equal(noteName(69), 'A4');
  assert.equal(noteName(75), 'D#5');
});

void test('all public-domain rail melodies have valid MIDI ranges and non-empty notes', () => {
  for (const mel of Object.values(RAIL_MELODIES)) {
    assert.ok(mel.title.length > 0);
    assert.ok(mel.notes.length >= 12);
    for (const n of mel.notes) {
      assert.ok(n >= 36 && n <= 96, `note ${n} out of piano range in ${mel.id}`);
    }
  }
  assert.equal(KEYBOARD_WHITE_MIDI.length, 13);
});

void test('R4 keyboard ramp plays all 13 physical white keys sequentially and reverses when rolling back', () => {
  const st = createPianoState();
  const seenKeys: number[] = [];
  const seenNotes: number[] = [];

  for (let i = 0; i < 13; i++) {
    const progress = (i + 0.5) / 13 * 0.45;
    const res = stepPianoRail(st, { nombre: 'r4', progress, v: 500, climbFrac: 0.45 });
    assert.equal(res.keyIndex, i);
    assert.equal(res.triggers.length, 1);
    seenKeys.push(res.triggers[0]!.keyIndex!);
    seenNotes.push(res.triggers[0]!.notes.at(-1)!);
  }
  assert.deepEqual(seenKeys, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]);
  assert.deepEqual(seenNotes, [...KEYBOARD_WHITE_MIDI]);

  // Staying on the same key does not double-trigger
  const same = stepPianoRail(st, { nombre: 'r4', progress: 0.44, v: 300, climbFrac: 0.45 });
  assert.equal(same.triggers.length, 0);

  // Rolling backwards triggers the descending key
  const back = stepPianoRail(st, { nombre: 'r4', progress: 0.4, v: -200, climbFrac: 0.45 });
  assert.equal(back.triggers.length, 1);
  assert.ok(back.keyIndex! < 12);
});

void test('R4 descent plays Für Elise on run 1 and rotates to Ode to Joy on run 2', () => {
  const st = createPianoState();
  const firstDescent = stepPianoRail(st, { nombre: 'r4', progress: 0.5, v: 400, climbFrac: 0.45 });
  assert.equal(firstDescent.melodyTitle, 'FUR ELISE');
  assert.ok(firstDescent.triggers.length >= 2); // peak chord + first melody note

  // Leave rail and re-enter for second run
  stepPianoRail(st, null);
  const secondDescent = stepPianoRail(st, { nombre: 'r4', progress: 0.5, v: 400, climbFrac: 0.45 });
  assert.equal(secondDescent.melodyTitle, 'ODE TO JOY');
});

void test('R2 Grand Harp triggers lidPeak and chord progression shift when crossing under the lid', () => {
  const st = createPianoState();
  const before = currentChord(st).label;
  const climb = stepPianoRail(st, { nombre: 'r2', progress: 0.1, v: 500, climbFrac: 0.4 });
  assert.equal(climb.lidPeak, false);
  assert.equal(climb.triggers[0]?.style, 'harp');

  const peak = stepPianoRail(st, { nombre: 'r2', progress: 0.42, v: 400, climbFrac: 0.4 });
  assert.equal(peak.lidPeak, true);
  assert.equal(peak.melodyTitle, 'CANON IN D');
  assert.notEqual(currentChord(st).label, before);

  // Crossing peak only fires lidPeak once per run
  const afterPeak = stepPianoRail(st, { nombre: 'r2', progress: 0.55, v: 400, climbFrac: 0.4 });
  assert.equal(afterPeak.lidPeak, false);
});

void test('R3 Organ Loft lights lamps 0, 1, 2 sequentially during climb', () => {
  const st = createPianoState();
  assert.equal(stepPianoRail(st, { nombre: 'r3', progress: 0.05, v: 400, climbFrac: 0.45 }).organLamp, 0);
  assert.equal(stepPianoRail(st, { nombre: 'r3', progress: 0.2, v: 400, climbFrac: 0.45 }).organLamp, 1);
  assert.equal(stepPianoRail(st, { nombre: 'r3', progress: 0.4, v: 400, climbFrac: 0.45 }).organLamp, 2);
});

void test('bumpers voice distinct registers and advance popular chord progressions smoothly', () => {
  const st = createPianoState();
  const treble = pianoForEvent(st, { kind: 'bumper', nombre: 'Bumper_Treble' });
  const alto = pianoForEvent(st, { kind: 'bumper', nombre: 'Bumper_Alto' });
  const bass = pianoForEvent(st, { kind: 'bumper', nombre: 'Bumper_Bass' });

  assert.ok(treble.triggers[0]!.notes[0]! > alto.triggers[0]!.notes[0]!);
  assert.ok(alto.triggers[0]!.notes[0]! > bass.triggers[0]!.notes[0]!);
  assert.ok(CHORD_PROGRESSIONS[0]!.some((c) => c.label === treble.chordLabel));

  // Forcing chord advance cycles through all chords and into the next progression
  const firstProg = st.progIdx;
  for (let i = 0; i < 4; i++) advanceChord(st, true);
  assert.notEqual(st.progIdx, firstProg);
});

void test('hitting 8 musical events completes the Octave Arc and triggers OCTAVE BONUS fanfare', () => {
  const st = createPianoState();
  for (let i = 1; i < OCTAVE_TARGET; i++) {
    const r = pianoForEvent(st, { kind: 'target', ref: { nombre: `Hazard_L${((i - 1) % 4) + 1}` } });
    assert.equal(r.octaveCompleted, false);
    assert.equal(r.octaveStep, i);
  }
  const eighth = pianoForEvent(st, { kind: 'bumper', nombre: 'Bumper_Treble' });
  assert.equal(eighth.octaveCompleted, true);
  assert.equal(eighth.octaveStep, OCTAVE_TARGET);
  assert.equal(eighth.melodyTitle, 'OCTAVE BONUS!');
  assert.equal(eighth.triggers.length, 2); // bumper chord + octave bonus fanfare
  assert.equal(st.octaveCount, 0); // wrapped cleanly for next octave
});

const R2_TITLES = [RAIL_MELODIES.canon_in_d!.title, RAIL_MELODIES.ode_to_joy!.title];
const R3_TITLES = [RAIL_MELODIES.turkish_march!.title, RAIL_MELODIES.ode_to_joy!.title];
const lockRail = (nombre: string, progress: number) => ({ nombre, progress, v: 300, climbFrac: 0.85, alLock: true });
const exitRail = (nombre: string, progress: number) => ({ nombre, progress, v: 300, climbFrac: 0.5 });

void test('a balcony lock plays one chord and advances the octave arc once', () => {
  const s = createPianoState();
  const before = s.octaveCount;
  const res = pianoForEvent(s, { kind: 'lock', wire: 'r2' });
  assert.equal(res.triggers.length, 1);
  assert.equal(res.octaveStep, before + 1);
});

void test('a rail into the lock is all climb: no lid peak or descent before the lock', () => {
  const s = createPianoState();
  const step = stepPianoRail(s, lockRail('r2', 0.95));
  assert.equal(step.lidPeak, false);
  assert.ok(step.triggers.length > 0 && step.triggers.every((t) => t.style === 'harp'));
});

void test('a balcony exit plays the descent of the rail that brought the ball, without a second chord', () => {
  const s = createPianoState();
  stepPianoRail(s, lockRail('r3', 0.5));
  pianoForEvent(s, { kind: 'lock', wire: 'r3' });
  const leftSide = stepPianoRail(s, exitRail('boothLeft', 0.05));
  assert.ok(R3_TITLES.includes(leftSide.melodyTitle ?? ''), `r3 melody, got ${leftSide.melodyTitle}`);
  assert.equal(leftSide.triggers.length, 1);
  assert.equal(leftSide.lidPeak, false);

  stepPianoRail(s, null);
  stepPianoRail(s, lockRail('r2', 0.5));
  pianoForEvent(s, { kind: 'lock', wire: 'r2' });
  const rightSide = stepPianoRail(s, exitRail('boothRight', 0.05));
  assert.ok(R2_TITLES.includes(rightSide.melodyTitle ?? ''), `r2 melody, got ${rightSide.melodyTitle}`);
});

void test('a whole balcony visit (lock, exit ride, landing) advances the octave arc exactly once', () => {
  const s = createPianoState();
  const before = s.octaveCount;
  stepPianoRail(s, lockRail('r2', 0.5));
  pianoForEvent(s, { kind: 'lock', wire: 'r2' });
  stepPianoRail(s, exitRail('boothRight', 0.5));
  const landing = pianoForEvent(s, { kind: 'rail_out', wire: 'boothRight' });
  assert.equal(s.octaveCount, before + 1);
  assert.equal(landing.triggers.length, 1, 'the landing still plays its chord');
});

void test('the side balcony exit after R1 adds no second melody (R1 played it all on the way in)', () => {
  const s = createPianoState();
  stepPianoRail(s, lockRail('r1', 0.5));
  pianoForEvent(s, { kind: 'lock', wire: 'r1' });
  const exit = stepPianoRail(s, exitRail('boothLeft', 0.3));
  assert.equal(exit.melodyTitle, null);
  assert.equal(exit.triggers.length, 0);
});

void test('a balcony exit plays a short phrase of the descent, not the whole melody squeezed', () => {
  const s = createPianoState();
  stepPianoRail(s, lockRail('r2', 0.5));
  pianoForEvent(s, { kind: 'lock', wire: 'r2' });
  let noteList = 0;
  for (let p = 0; p <= 1; p += 0.01) noteList += stepPianoRail(s, exitRail('boothLeft', p)).triggers.length;
  assert.ok(noteList >= 4 && noteList <= 8, `notes on the exit: ${noteList}`);
});
