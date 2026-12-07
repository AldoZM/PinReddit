// Web Audio player for the sound effects in public/assets/sfx (sfx_manifest.json).
// Sounds missing from the manifest are ignored, so new ones play as soon as their files land.
import { filesOf, pickVariation, rateJitter, type Manifest } from './sfx.ts';

const BASE = 'assets/sfx/';

export type Sfx = {
  play: (name: string, rate?: number, delay?: number, gain?: number) => void;
  // keeps a looping sound running while `on` is true (called every frame)
  loop: (name: string, on: boolean) => void;
};

// only: which sounds of the manifest to load (the menu takes just the ui_* ones); all by default
export function createSfx(only: (name: string) => boolean = () => true): Sfx {
  const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return { play: () => {}, loop: () => {} };
  const ctx = new AC({ latencyHint: 'interactive' });
  const out = ctx.createGain();
  out.connect(ctx.destination);
  const buffers: Record<string, AudioBuffer[]> = {};
  const last: Record<string, number> = {};
  const loops: Record<string, AudioBufferSourceNode> = {};

  // browsers start the context suspended until a key press or a tap
  const unlock = () => {
    if (ctx.state === 'suspended') void ctx.resume();
  };
  for (const ev of ['pointerdown', 'keydown', 'touchend']) addEventListener(ev, unlock, { capture: true });

  void fetch(BASE + 'sfx_manifest.json')
    .then((r) => r.json() as Promise<Manifest>)
    .then(async (m) => {
      for (const [name, files] of Object.entries(filesOf(m))) {
        if (!only(name)) continue;
        const decoded = await Promise.all(
          files.map((f) =>
            fetch(BASE + f)
              .then((r) => r.arrayBuffer())
              .then((b) => ctx.decodeAudioData(b))
              .catch(() => null),
          ),
        );
        const ok = decoded.filter((b): b is AudioBuffer => b !== null);
        if (ok.length) buffers[name] = ok;
      }
    })
    .catch(() => {});

  return {
    play(name, rate = 1, delay = 0, gain = 1) {
      const list = buffers[name];
      if (!list) return;
      unlock();
      const i = pickVariation(list.length, last[name] ?? -1, Math.random());
      last[name] = i;
      const src = ctx.createBufferSource();
      src.buffer = list[i] ?? null;
      src.playbackRate.value = rate * rateJitter(Math.random());
      if (gain === 1) src.connect(out);
      else {
        // per-sound level (menu buttons)
        const g = ctx.createGain();
        g.gain.value = gain;
        src.connect(g).connect(out);
      }
      src.start(ctx.currentTime + delay);
    },
    loop(name, on) {
      const cur = loops[name];
      if (!on) {
        if (cur) {
          cur.stop();
          delete loops[name];
        }
        return;
      }
      const buf = buffers[name]?.[0];
      if (cur || !buf) return;
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.loop = true;
      src.connect(out);
      src.start();
      loops[name] = src;
    },
  };
}
