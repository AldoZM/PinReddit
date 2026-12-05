// Pure music rules for PinDungeon Daily: track registry, table -> song mapping,
// event ducking profiles, seamless loop bounds, and persisted mute state.
// Zero browser/DOM dependencies so unit tests run directly in Node.
import type { KeyStore } from '../menu/records';

export const TRACK_IDS = [
  'main_theme',
  'bgm_gemini',
  'bgm_ciberciudad',
  'bgm_espacio',
  'bgm_templo',
  'bgm_nocturna',
  'bgm_piano',
] as const;

export type TrackId = (typeof TRACK_IDS)[number];

export type MusicTrackInfo = {
  id: TrackId;
  title: string;
  bpm: number;
  loopBars: number;
  loopSec: number;
};

export type DuckProfile = {
  gain: number;
  holdSec: number;
  releaseSec: number;
};

const barSec = (bpm: number, bars: number) => Number((((bars * 4) * 60) / bpm).toFixed(4));

export const TRACKS: Record<TrackId, MusicTrackInfo> = {
  main_theme: { id: 'main_theme', title: 'Main Theme', bpm: 122, loopBars: 24, loopSec: barSec(122, 24) },
  bgm_gemini: { id: 'bgm_gemini', title: 'Crypt Table', bpm: 134, loopBars: 32, loopSec: barSec(134, 32) },
  bgm_ciberciudad: { id: 'bgm_ciberciudad', title: 'Neon City', bpm: 128, loopBars: 32, loopSec: barSec(128, 32) },
  bgm_espacio: { id: 'bgm_espacio', title: 'Space Station', bpm: 132, loopBars: 32, loopSec: barSec(132, 32) },
  bgm_templo: { id: 'bgm_templo', title: 'Jungle Temple', bpm: 118, loopBars: 24, loopSec: barSec(118, 24) },
  bgm_nocturna: { id: 'bgm_nocturna', title: 'Night City', bpm: 114, loopBars: 24, loopSec: barSec(114, 24) },
  bgm_piano: { id: 'bgm_piano', title: 'Grand Piano', bpm: 136, loopBars: 32, loopSec: barSec(136, 32) },
};

const TABLE_TO_TRACK: Record<string, TrackId> = {
  gemini: 'bgm_gemini',
  ciberciudad: 'bgm_ciberciudad',
  espacio: 'bgm_espacio',
  templo: 'bgm_templo',
  nocturna: 'bgm_nocturna',
  piano: 'bgm_piano',
};

export function trackForTable(table: string | null | undefined): TrackId {
  if (!table) return 'main_theme';
  return TABLE_TO_TRACK[table] ?? 'main_theme';
}

export function trackUrls(id: TrackId, baseDir = 'assets/music'): { ogg: string; m4a: string } {
  const clean = baseDir.replace(/\/+$/, '');
  return {
    ogg: `${clean}/${id}.ogg`,
    m4a: `${clean}/${id}.m4a`,
  };
}

export function pickAudioOrder(canPlayOpus: boolean): readonly ('ogg' | 'm4a')[] {
  return canPlayOpus ? ['ogg', 'm4a'] : ['m4a', 'ogg'];
}

// Gentle music ducking only on major moments so rapid bumper/slingshot hits never pump the BGM.
export function duckProfileForEvent(kind: string, riel?: string): DuckProfile | null {
  switch (kind) {
    case 'game_over':
      return { gain: 0.28, holdSec: 1.4, releaseSec: 0.8 };
    case 'new_record':
      return { gain: 0.36, holdSec: 1.0, releaseSec: 0.5 };
    case 'lock':
      return { gain: 0.45, holdSec: 0.8, releaseSec: 0.45 };
    case 'portal':
      return { gain: 0.48, holdSec: 0.9, releaseSec: 0.45 };
    case 'skill':
      return { gain: 0.56, holdSec: 0.5, releaseSec: 0.35 };
    case 'drain':
      return { gain: 0.58, holdSec: 0.45, releaseSec: 0.35 };
    case 'piano_rail':
      return { gain: 0.5, holdSec: 0.6, releaseSec: 0.5 };
    case 'rail_out':
      if (riel === 'balcon' || riel === 'hotel' || riel === 'r2' || riel === 'r4') {
        return { gain: 0.42, holdSec: 0.9, releaseSec: 0.5 };
      }
      return null;
    default:
      return null;
  }
}

// Compute exact loop start/end points even when an AAC decoder leaves priming/padding samples.
export function computeLoopBounds(decodedDurationSec: number, expectedLoopSec: number): { start: number; end: number } {
  if (!Number.isFinite(decodedDurationSec) || decodedDurationSec <= 0) {
    return { start: 0, end: 0 };
  }
  const extra = decodedDurationSec - expectedLoopSec;
  if (extra <= 0.015) {
    return { start: 0, end: decodedDurationSec };
  }
  // Standard AAC-LC priming at 48kHz is ~2112 samples (~0.044s); clamp safely to available extra.
  const start = Math.min(0.044, extra);
  const end = Math.min(decodedDurationSec, start + expectedLoopSec);
  return { start, end };
}

const MUTE_KEY = 'pdd_music_muted';

export function readMuted(store: KeyStore | null): boolean {
  try {
    return store?.getItem(MUTE_KEY) === '1';
  } catch {
    return false;
  }
}

export function saveMuted(store: KeyStore | null, muted: boolean): void {
  try {
    store?.setItem(MUTE_KEY, muted ? '1' : '0');
  } catch {
    // storage blocked inside sandboxed webview: ignore gracefully
  }
}
