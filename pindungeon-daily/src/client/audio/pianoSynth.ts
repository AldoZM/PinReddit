// Expressive Web Audio API Concert Grand Piano synthesizer for Mapa 06: Grand Piano.
// Zero extra asset downloads, ultra-low latency, mobile-safe voice cap,
// concert-hall stereo shimmer bus, and dynamics compressor so big chords never clip.
import { midiToFreq, type PianoTrigger } from './pianoReglas';

export type PianoSynth = {
  play(triggers: readonly PianoTrigger[]): void;
  setMuted(muted: boolean): void;
  destroy(): void;
};

const MAX_VOICES = 18;
const MASTER_LEVEL = 0.56;

function createAudioContext(): AudioContext | null {
  try {
    const Ctor =
      globalThis.AudioContext ??
      (Reflect.get(globalThis, 'webkitAudioContext') as typeof AudioContext | undefined);
    return Ctor ? new Ctor() : null;
  } catch {
    return null;
  }
}

export function createPianoSynth(initialMuted = false): PianoSynth {
  let ctx: AudioContext | null = null;
  let busIn: GainNode | null = null;
  let master: GainNode | null = null;
  let muted = initialMuted;
  let destroyed = false;
  let activeVoices = 0;

  function ensureGraph(): AudioContext | null {
    if (destroyed) return null;
    if (!ctx) {
      ctx = createAudioContext();
      if (!ctx) return null;

      busIn = ctx.createGain();
      busIn.gain.value = 1.0;

      // Dynamics compressor keeps lush 5-8 note arpeggio chords punchy and clip-free on mobile speakers
      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -12;
      comp.knee.value = 18;
      comp.ratio.value = 4.5;
      comp.attack.value = 0.004;
      comp.release.value = 0.14;

      master = ctx.createGain();
      master.gain.value = muted ? 0 : MASTER_LEVEL;

      // Dry path
      busIn.connect(comp);

      // Lightweight concert-hall stereo shimmer (dual short warm reflections, near-zero CPU)
      const wetFilter = ctx.createBiquadFilter();
      wetFilter.type = 'lowpass';
      wetFilter.frequency.value = 2300;
      const wetGain = ctx.createGain();
      wetGain.gain.value = 0.18;

      const d1 = ctx.createDelay(0.2);
      d1.delayTime.value = 0.058;
      const d2 = ctx.createDelay(0.2);
      d2.delayTime.value = 0.093;
      const fb = ctx.createGain();
      fb.gain.value = 0.22;

      busIn.connect(wetFilter);
      wetFilter.connect(d1);
      d1.connect(d2);
      d2.connect(fb);
      fb.connect(wetFilter);
      d1.connect(wetGain);
      d2.connect(wetGain);
      wetGain.connect(comp);

      comp.connect(master);
      master.connect(ctx.destination);
    }
    return ctx;
  }

  function unlock(): void {
    if (destroyed) return;
    const ac = ensureGraph();
    if (ac && ac.state === 'suspended') {
      void ac.resume().catch(() => {});
    }
  }

  addEventListener('pointerdown', unlock, { passive: true });
  addEventListener('keydown', unlock, { passive: true });
  addEventListener('touchstart', unlock, { passive: true });

  function triggerNote(
    ac: AudioContext,
    dest: AudioNode,
    midi: number,
    when: number,
    velocity: number,
    duration: number,
    style: PianoTrigger['style'],
  ): void {
    if (activeVoices >= MAX_VOICES) return;
    const freq = midiToFreq(midi);
    const vel = Math.max(0.08, Math.min(1, velocity));
    const dur = Math.max(0.14, Math.min(2.2, duration));

    // Filter envelope gives the signature acoustic piano hammer brightness -> warm sustain
    const filter = ac.createBiquadFilter();
    filter.type = 'lowpass';
    const peakCut =
      style === 'soft'
        ? Math.min(2600, freq * 3.2)
        : style === 'organ'
          ? Math.min(4800, freq * 5.2)
          : Math.min(8200, freq * (3.6 + vel * 5.2));
    const tailCut = Math.max(380, freq * (style === 'organ' ? 2.4 : 1.35));
    filter.frequency.setValueAtTime(peakCut, when);
    filter.frequency.exponentialRampToValueAtTime(tailCut, when + Math.min(dur * 0.6, 0.42));
    filter.Q.value = style === 'harp' ? 1.4 : 0.7;

    const env = ac.createGain();
    const peakGain = vel * (style === 'soft' ? 0.24 : style === 'organ' ? 0.22 : 0.28);
    const attack = style === 'organ' ? 0.016 : style === 'harp' ? 0.008 : 0.004;
    env.gain.setValueAtTime(0.0001, when);
    env.gain.linearRampToValueAtTime(peakGain, when + attack);
    if (style === 'organ') {
      env.gain.setValueAtTime(peakGain * 0.88, when + dur * 0.65);
      env.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    } else {
      env.gain.exponentialRampToValueAtTime(peakGain * 0.42, when + Math.min(0.16, dur * 0.35));
      env.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    }

    filter.connect(env);
    env.connect(dest);

    const oscs: OscillatorNode[] = [];
    const addOsc = (type: OscillatorType, mult: number, detuneCents: number, level: number) => {
      const o = ac.createOscillator();
      const g = ac.createGain();
      o.type = type;
      o.frequency.setValueAtTime(freq * mult, when);
      if (detuneCents !== 0) o.detune.setValueAtTime(detuneCents, when);
      g.gain.setValueAtTime(level, when);
      // Higher partials decay naturally faster on a real piano string
      if (mult > 1.5 && style !== 'organ') {
        g.gain.exponentialRampToValueAtTime(0.001, when + Math.min(dur * 0.55, 0.45));
      }
      o.connect(g);
      g.connect(filter);
      o.start(when);
      o.stop(when + dur + 0.03);
      oscs.push(o);
    };

    if (style === 'piano') {
      // Unison string pair + warm 2nd harmonic + gentle 3rd harmonic sparkle
      addOsc('triangle', 1, 0, 0.62);
      addOsc('sine', 1, 2.4, 0.42);
      addOsc('sine', 2, -1.5, 0.26);
      if (midi < 78) addOsc('sine', 3, 1.2, 0.1);
    } else if (style === 'harp') {
      addOsc('triangle', 1, 0, 0.65);
      addOsc('sine', 2, 1.8, 0.32);
    } else if (style === 'organ') {
      addOsc('sawtooth', 1, 0, 0.38);
      addOsc('sine', 2, 1.5, 0.3);
      if (midi >= 48) addOsc('sine', 0.5, 0, 0.24);
    } else {
      addOsc('sine', 1, 0, 0.65);
      addOsc('triangle', 1, 1.5, 0.35);
    }

    activeVoices++;
    const last = oscs[0];
    if (last) {
      last.onended = () => {
        activeVoices = Math.max(0, activeVoices - 1);
        try {
          filter.disconnect();
          env.disconnect();
        } catch {
          // ignore cleanup errors
        }
      };
    }
  }

  return {
    play(triggers: readonly PianoTrigger[]): void {
      if (destroyed || muted || triggers.length === 0) return;
      const ac = ensureGraph();
      if (!ac || !busIn) return;
      if (ac.state !== 'running') {
        if (ac.state === 'suspended') void ac.resume().catch(() => {});
        return;
      }
      const now = ac.currentTime + 0.004;
      for (const trig of triggers) {
        const count = trig.notes.length;
        // Gently scale per-note gain for big chords so 5-note chords sit evenly with single melody notes
        const chordScale = count > 2 ? 1 / Math.sqrt(count * 0.65) : 1;
        for (let i = 0; i < count; i++) {
          const midi = trig.notes[i]!;
          const when = now + i * trig.spread;
          triggerNote(ac, busIn, midi, when, trig.velocity * chordScale, trig.duration, trig.style);
        }
      }
    },

    setMuted(next: boolean): void {
      muted = next;
      if (ctx && master) {
        const now = ctx.currentTime;
        try {
          master.gain.cancelScheduledValues(now);
          master.gain.setValueAtTime(master.gain.value, now);
          master.gain.linearRampToValueAtTime(muted ? 0 : MASTER_LEVEL, now + 0.04);
        } catch {
          master.gain.value = muted ? 0 : MASTER_LEVEL;
        }
      }
    },

    destroy(): void {
      destroyed = true;
      removeEventListener('pointerdown', unlock);
      removeEventListener('keydown', unlock);
      removeEventListener('touchstart', unlock);
      if (ctx) {
        void ctx.close().catch(() => {});
        ctx = null;
        busIn = null;
        master = null;
      }
    },
  };
}
