// Pure musical choreography and harmony rules for Mapa 06: Grand Piano.
// Maps ball displacement on every rail to public-domain piano masterpieces note-by-note,
// maps playfield hits (bumpers, targets, slingshots, portals, skill shot) to live popular
// chord progressions, and tracks the 8-note Octave Arc bonus meter.
// Zero browser/DOM dependencies so unit tests run directly in Node.

export type PianoTrigger = {
  /** MIDI note numbers to sound (1 note for melody/key, 2-5 notes for chords/arpeggios) */
  notes: readonly number[];
  /** Velocity 0..1 */
  velocity: number;
  /** Sustain duration in seconds */
  duration: number;
  /** Roll/arpeggio spread between notes in seconds (0 = simultaneous chord) */
  spread: number;
  /** Timbre hint for the Web Audio grand piano synth */
  style: 'piano' | 'harp' | 'organ' | 'soft';
  /** Physical R4 ramp white key index (0..12) when rolling on the keyboard ramp */
  keyIndex?: number;
};

export type RailProgressInput = {
  nombre: string;
  progress: number;
  v: number;
  climbFrac: number;
  /** the rail ends in the balcony lock: the whole ride is climb */
  alLock?: boolean;
};

export type RailStepResult = {
  triggers: PianoTrigger[];
  /** Active white key (0..12) on R4 keyboard ramp, if any */
  keyIndex: number | null;
  /** Active lamp index (0..2) on R3 Organ Loft bridge, if any */
  organLamp: number | null;
  /** True on the exact frame the ball crosses under the Grand Piano lid on R2 */
  lidPeak: boolean;
  /** Melody title to flash on the DMD when starting the descent phrase */
  melodyTitle: string | null;
};

export type PianoEventInput = {
  kind: string;
  nombre?: string;
  ref?: { nombre?: string };
  wire?: string;
  portal?: string;
  right?: boolean;
};

export type PianoEventResult = {
  triggers: PianoTrigger[];
  chordLabel: string | null;
  octaveStep: number;
  octaveCompleted: boolean;
  melodyTitle: string | null;
};

export type ChordDef = {
  label: string;
  bass: number;
  low: readonly number[];
  mid: readonly number[];
  high: readonly number[];
  full: readonly number[];
};

export type MelodyDef = {
  id: string;
  title: string;
  style: 'piano' | 'harp' | 'organ';
  notes: readonly number[];
};

// 13 physical white keys along R4_KeyboardFlankRamp (WhiteKey_0..12): C4 through A5
export const KEYBOARD_WHITE_MIDI: readonly number[] = [
  60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81,
];

const NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'] as const;

export function midiToFreq(midi: number): number {
  return 440 * 2 ** ((midi - 69) / 12);
}

export function pitchClass(midi: number): number {
  return ((Math.round(midi) % 12) + 12) % 12;
}

export function noteName(midi: number): string {
  const m = Math.round(midi);
  const octave = Math.floor(m / 12) - 1;
  return `${NOTE_NAMES[pitchClass(m)]}${octave}`;
}

// Popular chord progressions (harmonic progressions are not copyrightable and make every hit musical)
export const CHORD_PROGRESSIONS: readonly (readonly ChordDef[])[] = [
  // Pop Anthem: I - V - vi - IV (C - G - Am - F)
  [
    { label: 'CMAJ9', bass: 48, low: [48, 55, 60], mid: [60, 64, 67, 74], high: [72, 76, 79, 83], full: [48, 55, 64, 67, 74] },
    { label: 'G6', bass: 43, low: [43, 50, 55], mid: [59, 62, 67, 69], high: [71, 74, 79, 81], full: [43, 50, 59, 64, 71] },
    { label: 'AM9', bass: 45, low: [45, 52, 57], mid: [60, 64, 67, 71], high: [72, 76, 79, 83], full: [45, 52, 60, 64, 71] },
    { label: 'FMAJ9', bass: 41, low: [41, 48, 53], mid: [57, 60, 64, 67], high: [69, 72, 76, 79], full: [41, 48, 57, 64, 67] },
  ],
  // Jazz Club: ii9 - V13 - Imaj9 - VI7
  [
    { label: 'DM9', bass: 50, low: [50, 57, 60], mid: [60, 64, 65, 69], high: [72, 76, 77, 81], full: [50, 57, 60, 64, 69] },
    { label: 'G13', bass: 43, low: [43, 53, 59], mid: [59, 64, 65, 69], high: [71, 76, 79, 81], full: [43, 53, 59, 64, 69] },
    { label: 'CMAJ9', bass: 48, low: [48, 55, 59], mid: [59, 62, 64, 67], high: [71, 74, 76, 79], full: [48, 55, 59, 62, 67] },
    { label: 'A7', bass: 45, low: [45, 52, 55], mid: [61, 64, 67, 71], high: [73, 76, 79, 81], full: [45, 55, 61, 64, 71] },
  ],
  // Classical Romantic: i - VI - III - VII (Am - F - C - G)
  [
    { label: 'AM', bass: 45, low: [45, 52, 57], mid: [57, 60, 64, 69], high: [69, 72, 76, 81], full: [45, 52, 57, 60, 64] },
    { label: 'FMAJ7', bass: 41, low: [41, 48, 53], mid: [57, 60, 64, 69], high: [69, 72, 76, 81], full: [41, 48, 57, 60, 64] },
    { label: 'CMAJ7', bass: 48, low: [48, 55, 60], mid: [60, 64, 67, 71], high: [72, 76, 79, 83], full: [48, 55, 60, 64, 71] },
    { label: 'E7', bass: 40, low: [40, 47, 52], mid: [56, 59, 62, 64], high: [68, 71, 74, 76], full: [40, 47, 56, 62, 64] },
  ],
];

// Public-domain famous piano pieces (all composed before 1840 — 100% safe for Devpost)
export const RAIL_MELODIES: Record<string, MelodyDef> = {
  fur_elise: {
    id: 'fur_elise',
    title: 'FUR ELISE',
    style: 'piano',
    notes: [76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 68, 71, 72],
  },
  ode_to_joy: {
    id: 'ode_to_joy',
    title: 'ODE TO JOY',
    style: 'piano',
    notes: [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62, 64, 67, 72],
  },
  turkish_march: {
    id: 'turkish_march',
    title: 'TURKISH MARCH',
    style: 'organ',
    notes: [71, 69, 68, 69, 72, 74, 72, 71, 72, 76, 77, 76, 75, 76, 83, 81, 80, 81],
  },
  canon_in_d: {
    id: 'canon_in_d',
    title: 'CANON IN D',
    style: 'harp',
    notes: [78, 76, 74, 73, 71, 69, 71, 73, 74, 78, 81, 79, 78, 74, 78, 76, 74],
  },
  moonlight: {
    id: 'moonlight',
    title: 'MOONLIGHT',
    style: 'harp',
    notes: [61, 64, 68, 61, 64, 68, 61, 64, 68, 62, 66, 69, 63, 66, 72, 64, 68, 73],
  },
  nocturne: {
    id: 'nocturne',
    title: 'NOCTURNE',
    style: 'piano',
    notes: [67, 76, 74, 76, 74, 72, 71, 72, 74, 67, 79, 76, 74, 72, 71, 72, 76],
  },
};

const R4_DESCENT_ROTATION = ['fur_elise', 'ode_to_joy', 'turkish_march', 'canon_in_d'] as const;
const R1_ROTATION = ['fur_elise', 'nocturne'] as const;
const R2_DESCENT_ROTATION = ['canon_in_d', 'ode_to_joy'] as const;
const R3_ROTATION = ['turkish_march', 'ode_to_joy'] as const;
const BOOTH_PHRASE = 6; // notes a balcony exit plays

export const OCTAVE_TARGET = 8;

export type PianoState = {
  progIdx: number;
  chordIdx: number;
  hitsInChord: number;
  octaveCount: number;
  activeRail: string | null;
  lastClimbIdx: number;
  lastDescentIdx: number;
  passedPeak: boolean;
  railRuns: Record<string, number>;
  /** rail that brought the ball into the balcony lock: its exit plays that rail's descent */
  lockFrom: string | null;
};

export function createPianoState(): PianoState {
  return {
    progIdx: 0,
    chordIdx: 0,
    hitsInChord: 0,
    octaveCount: 0,
    activeRail: null,
    lastClimbIdx: -1,
    lastDescentIdx: -1,
    passedPeak: false,
    railRuns: {},
    lockFrom: null,
  };
}

export function resetRailTracking(state: PianoState): void {
  state.activeRail = null;
  state.lastClimbIdx = -1;
  state.lastDescentIdx = -1;
  state.passedPeak = false;
}

export function currentChord(state: PianoState): ChordDef {
  const prog = CHORD_PROGRESSIONS[state.progIdx % CHORD_PROGRESSIONS.length]!;
  return prog[state.chordIdx % prog.length]!;
}

export function advanceChord(state: PianoState, forceStep = false): ChordDef {
  state.hitsInChord++;
  if (forceStep || state.hitsInChord >= 3) {
    state.hitsInChord = 0;
    const prog = CHORD_PROGRESSIONS[state.progIdx % CHORD_PROGRESSIONS.length]!;
    state.chordIdx = (state.chordIdx + 1) % prog.length;
    if (state.chordIdx === 0) {
      state.progIdx = (state.progIdx + 1) % CHORD_PROGRESSIONS.length;
    }
  }
  return currentChord(state);
}

function pickMelody(railName: string, runIndex: number): MelodyDef {
  if (railName === 'r1') return RAIL_MELODIES[R1_ROTATION[runIndex % R1_ROTATION.length]!]!;
  if (railName === 'r2') return RAIL_MELODIES[R2_DESCENT_ROTATION[runIndex % R2_DESCENT_ROTATION.length]!]!;
  if (railName === 'r3') return RAIL_MELODIES[R3_ROTATION[runIndex % R3_ROTATION.length]!]!;
  if (railName === 'r4') return RAIL_MELODIES[R4_DESCENT_ROTATION[runIndex % R4_DESCENT_ROTATION.length]!]!;
  return RAIL_MELODIES.nocturne!;
}

function advanceOctave(state: PianoState): { octaveStep: number; octaveCompleted: boolean } {
  state.octaveCount++;
  if (state.octaveCount >= OCTAVE_TARGET) {
    state.octaveCount = 0;
    return { octaveStep: OCTAVE_TARGET, octaveCompleted: true };
  }
  return { octaveStep: state.octaveCount, octaveCompleted: false };
}

// Target index (0..8) mapped cleanly to ascending scale degrees in the current harmony
const TARGET_DEGREE: Record<string, number> = {
  Hazard_L1: 0,
  Hazard_L2: 1,
  Hazard_L3: 2,
  Hazard_L4: 3,
  Hazard_R1: 4,
  Hazard_R2: 5,
  Hazard_R3: 6,
  Chest_Center_1: 7,
  Chest_Center_2: 8,
};
const SCALE_C_MAJOR = [60, 62, 64, 65, 67, 69, 71, 72, 76] as const;

export function stepPianoRail(state: PianoState, rail: RailProgressInput | null): RailStepResult {
  if (!rail) {
    resetRailTracking(state);
    return { triggers: [], keyIndex: null, organLamp: null, lidPeak: false, melodyTitle: null };
  }

  const triggers: PianoTrigger[] = [];
  let keyIndex: number | null = null;
  let organLamp: number | null = null;
  let lidPeak = false;
  let melodyTitle: string | null = null;

  if (state.activeRail !== rail.nombre) {
    state.activeRail = rail.nombre;
    state.lastClimbIdx = -1;
    state.lastDescentIdx = -1;
    state.passedPeak = false;
    state.railRuns[rail.nombre] = (state.railRuns[rail.nombre] ?? 0) + 1;
  }

  // a balcony exit (palco*) is the descent half of the rail that brought the ball into the lock
  const fromBooth = rail.nombre.startsWith('booth');
  const nombre = fromBooth ? (state.lockFrom ?? 'r2') : rail.nombre;
  const runIdx = Math.max(0, (state.railRuns[nombre] ?? 1) - 1);
  const p = Math.max(0, Math.min(0.9999, rail.progress));
  const split = fromBooth ? 0 : rail.alLock ? 1 : Math.max(0.15, Math.min(0.85, rail.climbFrac));
  // a balcony exit is short (under a second): it plays the opening phrase of the descent, not the whole melody
  const phrase = (notes: readonly number[]) => (fromBooth ? notes.slice(0, BOOTH_PHRASE) : notes);
  const chord = currentChord(state);

  // R4: Emblematic 2-octave physical keyboard ramp + famous melody on the return wireform
  if (rail.nombre === 'r4') {
    if (p < split) {
      const localU = p / split;
      const idx = Math.max(0, Math.min(KEYBOARD_WHITE_MIDI.length - 1, Math.floor(localU * KEYBOARD_WHITE_MIDI.length)));
      keyIndex = idx;
      if (idx !== state.lastClimbIdx) {
        const midi = KEYBOARD_WHITE_MIDI[idx]!;
        const goingBack = rail.v < 0;
        // Add a subtle harmonic support note every 4th key so the glissando feels lush
        const notes = idx % 4 === 0 && !goingBack ? [midi - 12, midi] : [midi];
        triggers.push({
          notes,
          velocity: goingBack ? 0.58 : 0.78 + (idx / KEYBOARD_WHITE_MIDI.length) * 0.16,
          duration: 0.65,
          spread: 0,
          style: 'piano',
          keyIndex: idx,
        });
        state.lastClimbIdx = idx;
      }
    } else {
      const mel = pickMelody('r4', runIdx);
      if (!state.passedPeak) {
        state.passedPeak = true;
        melodyTitle = mel.title;
        // Peak resolution chord as the ball leaves the keyboard ramp onto the wireform
        triggers.push({
          notes: chord.high,
          velocity: 0.82,
          duration: 0.9,
          spread: 0.02,
          style: 'piano',
        });
      }
      const localU = (p - split) / (1 - split);
      const idx = Math.max(0, Math.min(mel.notes.length - 1, Math.floor(localU * mel.notes.length)));
      if (idx > state.lastDescentIdx) {
        triggers.push({
          notes: [mel.notes[idx]!],
          velocity: 0.76,
          duration: 0.55,
          spread: 0,
          style: mel.style,
        });
        state.lastDescentIdx = idx;
      }
    }
    return { triggers, keyIndex, organLamp, lidPeak, melodyTitle };
  }

  // R2: Grand Harp Center Ramp -> passes under open Grand Piano Lid -> Cross Symphony Wireform
  if (nombre === 'r2') {
    if (p < split) {
      const harp = RAIL_MELODIES.moonlight!;
      const localU = p / split;
      const climbCount = 8;
      const idx = Math.max(0, Math.min(climbCount - 1, Math.floor(localU * climbCount)));
      if (idx !== state.lastClimbIdx) {
        triggers.push({
          notes: [harp.notes[idx]!],
          velocity: 0.72,
          duration: 0.8,
          spread: 0,
          style: 'harp',
        });
        state.lastClimbIdx = idx;
      }
    } else {
      const mel = pickMelody('r2', runIdx);
      if (!state.passedPeak && fromBooth) {
        // the lock event already played the chord and lifted the lid
        state.passedPeak = true;
        melodyTitle = mel.title;
      } else if (!state.passedPeak) {
        state.passedPeak = true;
        lidPeak = true;
        melodyTitle = mel.title;
        const nextC = advanceChord(state, true);
        triggers.push({
          notes: nextC.full,
          velocity: 0.92,
          duration: 1.5,
          spread: 0.025,
          style: 'piano',
        });
      }
      const localU = (p - split) / (1 - split);
      const noteList = phrase(mel.notes);
      const idx = Math.max(0, Math.min(noteList.length - 1, Math.floor(localU * noteList.length)));
      if (idx > state.lastDescentIdx) {
        triggers.push({
          notes: [noteList[idx]!],
          velocity: 0.74,
          duration: 0.6,
          spread: 0,
          style: mel.style,
        });
        state.lastDescentIdx = idx;
      }
    }
    return { triggers, keyIndex, organLamp, lidPeak, melodyTitle };
  }

  // R3: Organ Loft Skybridge (3 lamps sequentially during climb) -> Right Cascade Wireform
  if (nombre === 'r3') {
    if (p < split) {
      const localU = p / split;
      organLamp = Math.max(0, Math.min(2, Math.floor(localU * 3)));
      const march = RAIL_MELODIES.turkish_march!;
      const climbNotes = 6;
      const idx = Math.max(0, Math.min(climbNotes - 1, Math.floor(localU * climbNotes)));
      if (idx !== state.lastClimbIdx) {
        triggers.push({
          notes: [march.notes[idx]!],
          velocity: 0.76,
          duration: 0.5,
          spread: 0,
          style: 'organ',
        });
        state.lastClimbIdx = idx;
      }
    } else {
      const mel = pickMelody('r3', runIdx);
      if (!state.passedPeak && fromBooth) {
        state.passedPeak = true;
        melodyTitle = mel.title;
      } else if (!state.passedPeak) {
        state.passedPeak = true;
        melodyTitle = mel.title;
        triggers.push({
          notes: chord.mid,
          velocity: 0.85,
          duration: 1.1,
          spread: 0.018,
          style: 'organ',
        });
      }
      const localU = (p - split) / (1 - split);
      const noteList = phrase(mel.notes);
      const idx = Math.max(0, Math.min(noteList.length - 1, Math.floor(localU * noteList.length)));
      if (idx > state.lastDescentIdx) {
        triggers.push({
          notes: [noteList[idx]!],
          velocity: 0.72,
          duration: 0.52,
          spread: 0,
          style: 'piano',
        });
        state.lastDescentIdx = idx;
      }
    }
    return { triggers, keyIndex, organLamp, lidPeak, melodyTitle };
  }

  // R1 played its whole melody on the way into the balcony: its exit adds nothing
  if (fromBooth) return { triggers, keyIndex, organLamp, lidPeak, melodyTitle };

  // R1 (Treble Spiral) & VUK (Resonance Scoop): full masterpiece melody across the rail
  const mel = pickMelody(nombre, runIdx);
  if (!state.passedPeak && p >= 0.05) {
    state.passedPeak = true;
    melodyTitle = mel.title;
  }
  const idx = Math.max(0, Math.min(mel.notes.length - 1, Math.floor(p * mel.notes.length)));
  if (idx !== state.lastDescentIdx) {
    const midi = mel.notes[idx]!;
    const notes = idx === 0 ? [chord.bass, midi] : [midi];
    triggers.push({
      notes,
      velocity: 0.75,
      duration: 0.65,
      spread: 0,
      style: mel.style,
    });
    state.lastDescentIdx = idx;
  }

  return { triggers, keyIndex, organLamp, lidPeak, melodyTitle };
}

export function pianoForEvent(state: PianoState, ev: PianoEventInput): PianoEventResult {
  const triggers: PianoTrigger[] = [];
  let chordLabel: string | null = null;
  let octaveStep = state.octaveCount;
  let octaveCompleted = false;
  let melodyTitle: string | null = null;

  switch (ev.kind) {
    case 'bumper': {
      const chord = advanceChord(state, false);
      chordLabel = chord.label;
      const name = ev.nombre ?? '';
      const voicing = /Treble/i.test(name)
        ? chord.high
        : /Bass/i.test(name)
          ? chord.low
          : chord.mid;
      triggers.push({
        notes: voicing,
        velocity: 0.85,
        duration: 0.85,
        spread: 0.012,
        style: 'piano',
      });
      ({ octaveStep, octaveCompleted } = advanceOctave(state));
      break;
    }

    case 'target': {
      const chord = currentChord(state);
      const targetName = ev.ref?.nombre ?? ev.nombre ?? '';
      const deg = TARGET_DEGREE[targetName] ?? state.octaveCount;
      const root = SCALE_C_MAJOR[deg % SCALE_C_MAJOR.length]!;
      // Harmonize target hit with a bright third or fifth above
      triggers.push({
        notes: [root, root + 4, root + 7],
        velocity: 0.76,
        duration: 0.75,
        spread: 0.015,
        style: 'piano',
      });
      chordLabel = chord.label;
      ({ octaveStep, octaveCompleted } = advanceOctave(state));
      break;
    }

    case 'sling': {
      const chord = currentChord(state);
      triggers.push({
        notes: [chord.mid[0]!, chord.mid[2] ?? chord.mid[1]!],
        velocity: 0.52,
        duration: 0.32,
        spread: 0,
        style: 'soft',
      });
      break;
    }

    case 'flipper': {
      const chord = currentChord(state);
      // Soft low acoustic piano touch: left flipper = root bass, right flipper = fifth
      const note = ev.right ? chord.bass + 7 : chord.bass;
      triggers.push({
        notes: [note],
        velocity: 0.3,
        duration: 0.2,
        spread: 0,
        style: 'soft',
      });
      break;
    }

    case 'rail_in': {
      const chord = currentChord(state);
      if (ev.wire === 'r4') melodyTitle = 'GLISSANDO!';
      else if (ev.wire === 'r2') melodyTitle = 'GRAND HARP';
      else if (ev.wire === 'r3') melodyTitle = 'ORGAN LOFT';
      else if (ev.wire === 'r1') melodyTitle = 'SOLOIST';
      triggers.push({
        notes: [chord.bass, chord.mid[0]!],
        velocity: 0.65,
        duration: 0.5,
        spread: 0.02,
        style: 'harp',
      });
      break;
    }

    case 'rail_out': {
      const chord = advanceChord(state, true);
      chordLabel = chord.label;
      triggers.push({
        notes: chord.full,
        velocity: 0.88,
        duration: 1.25,
        spread: 0.022,
        style: 'piano',
      });
      // a balcony exit landing keeps its chord; the arc already moved on the lock
      if (!ev.wire?.startsWith('booth')) ({ octaveStep, octaveCompleted } = advanceOctave(state));
      resetRailTracking(state);
      break;
    }

    case 'lock': {
      // balcony lock: one chord, one step of the octave arc; the exit plays the descent of ev.riel
      const chord = advanceChord(state, true);
      chordLabel = chord.label;
      triggers.push({
        notes: chord.full,
        velocity: 0.9,
        duration: 1.4,
        spread: 0.024,
        style: 'piano',
      });
      ({ octaveStep, octaveCompleted } = advanceOctave(state));
      state.lockFrom = ev.wire ?? null;
      resetRailTracking(state);
      break;
    }

    case 'rail_back': {
      resetRailTracking(state);
      break;
    }

    case 'portal': {
      // Dramatic suspense arpeggio while the Resonance Scoop charges
      triggers.push({
        notes: [57, 60, 63, 66, 69, 72],
        velocity: 0.78,
        duration: 0.9,
        spread: 0.055,
        style: 'harp',
      });
      melodyTitle = 'RESONANCE!';
      ({ octaveStep, octaveCompleted } = advanceOctave(state));
      break;
    }

    case 'gate': {
      // Protective bright fifth chime
      triggers.push({
        notes: [67, 74, 79],
        velocity: 0.75,
        duration: 0.7,
        spread: 0.02,
        style: 'piano',
      });
      break;
    }

    case 'skill': {
      // Radiant 2-octave Cmaj9 concert arpeggio fanfare
      triggers.push({
        notes: [60, 64, 67, 71, 74, 76, 79, 84],
        velocity: 0.9,
        duration: 1.4,
        spread: 0.032,
        style: 'piano',
      });
      chordLabel = 'SKILL CHORD!';
      ({ octaveStep, octaveCompleted } = advanceOctave(state));
      break;
    }

    case 'new_record': {
      triggers.push({
        notes: [60, 64, 67, 72, 76, 79, 84],
        velocity: 0.92,
        duration: 1.6,
        spread: 0.035,
        style: 'piano',
      });
      break;
    }

    case 'drain': {
      resetRailTracking(state);
      // Expressive minor descending cadence
      triggers.push({
        notes: [64, 60, 57, 52, 45],
        velocity: 0.68,
        duration: 1.0,
        spread: 0.07,
        style: 'piano',
      });
      break;
    }

    case 'game_over': {
      resetRailTracking(state);
      // Dramatic low concert piano resolution
      triggers.push({
        notes: [57, 60, 64, 52, 56, 59, 45, 52, 57],
        velocity: 0.75,
        duration: 1.5,
        spread: 0.085,
        style: 'piano',
      });
      break;
    }
  }

  // Completing the 8-note Octave Arc plays a glorious ascending concert fanfare!
  if (octaveCompleted) {
    triggers.push({
      notes: [60, 64, 67, 71, 72, 76, 79, 84],
      velocity: 0.95,
      duration: 1.6,
      spread: 0.028,
      style: 'piano',
    });
    melodyTitle = 'OCTAVE BONUS!';
  }

  return { triggers, chordLabel, octaveStep, octaveCompleted, melodyTitle };
}
