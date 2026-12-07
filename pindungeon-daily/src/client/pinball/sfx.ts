// Pure sound-effect rules: which file to play and at what rate. The Web Audio part lives in audio.ts.

export type Manifest = { sounds?: Record<string, { files?: string[] }> };

export type Cue = { name: string; delay: number };
export type TableEvent = { kind: string; quedan?: number; riel?: string; vueltas?: number };

// seconds: the ball comes back to the lane after the drain sound (0.4 s)
export const SERVE_DELAY = 0.5;
// seconds: the record fanfare starts once the game over melody (1.5 s) ends
export const NEW_RECORD_DELAY = 1.6;
// rails that end in a big reward (juegoGemini.js GRANDES) also fire the knocker
const BIG_RAILS = new Set(['balcon', 'hotel']);

// table events (fisicaGemini.js) -> sounds in sfx_manifest.json
const EVENT_SOUND: Record<string, string> = {
  bumper: 'bumper_mech',
  blanco: 'target_mech',
  sling: 'sling',
  drain: 'drain',
  game_over: 'game_over',
  rail_in: 'rail_in',
  rail_back: 'rail_back',
  rail_out: 'rail_out',
  lock: 'lock_in',
  lock_fire: 'lock_fire',
  sinfonia: 'knocker', // balcony symphony bonus (the lock arrival already plays lock_in)
  kickout: 'kickout_in',
  kickout_fire: 'kickout_fire',
  skill: 'skill_shot',
};

export function eventCues(ev: TableEvent): Cue[] {
  if (ev.kind === 'valla') return [{ name: ev.quedan ? 'valla_save' : 'valla_break', delay: 0 }];
  // spinner: one tick per turn, each a little later than the last (up to 8)
  if (ev.kind === 'spinner') {
    const n = Math.max(1, Math.min(8, ev.vueltas ?? 1));
    return Array.from({ length: n }, (_, i) => ({ name: 'plunger_tick', delay: i * 0.05 + i * i * 0.004 }));
  }
  const name = EVENT_SOUND[ev.kind];
  if (!name) return [];
  const out = [{ name, delay: 0 }];
  if (ev.kind === 'drain') out.push({ name: 'ball_serve', delay: SERVE_DELAY });
  if (ev.kind === 'rail_out' && ev.riel && BIG_RAILS.has(ev.riel)) out.push({ name: 'knocker', delay: 0 });
  return out;
}

// sound name -> its files; sounds without files are left out
export function filesOf(m: Manifest): Record<string, string[]> {
  const out: Record<string, string[]> = {};
  for (const [name, s] of Object.entries(m.sounds ?? {})) {
    if (s.files?.length) out[name] = s.files;
  }
  return out;
}

// a random variation that is never the previous one (rnd in [0, 1))
export function pickVariation(count: number, last: number, rnd: number): number {
  if (count <= 1) return 0;
  if (last < 0 || last >= count) return Math.min(count - 1, Math.floor(rnd * count));
  const v = Math.min(count - 2, Math.floor(rnd * (count - 1)));
  return v >= last ? v + 1 : v;
}

// small random pitch change so repeats don't sound identical
export function rateJitter(rnd: number, cents = 30): number {
  return 2 ** (((rnd * 2 - 1) * cents) / 1200);
}

// plunger ratchet: 0.85 at 0 % up to 1.45 at 100 %, one step per 10 %
export function tickRate(pct: number): number {
  return 0.85 + 0.06 * Math.floor(Math.max(0, Math.min(100, pct)) / 10);
}

// while charging: the ratchet tick, and the stop at a full pull
export function chargeCue(pct: number): { name: string; rate: number } {
  return pct >= 100 ? { name: 'plunger_max', rate: 1 } : { name: 'plunger_tick', rate: tickRate(pct) };
}

export const HARD_PULL = 0.6;
export function releaseSound(charge: number): string {
  return charge >= HARD_PULL ? 'plunger_release_hard' : 'plunger_release_soft';
}
