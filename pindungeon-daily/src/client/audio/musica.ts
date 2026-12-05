// Gapless Web Audio API background music player for PinDungeon Daily.
// Handles Safari/iOS/Reddit WebView gesture unlock, Opus/AAC format selection,
// seamless RAM looping, smooth fade-in/out, event ducking, tab-visibility pause,
// and persisted mute state across menu and game views.
import { browserStore } from '../menu/records';
import {
  TRACKS,
  computeLoopBounds,
  duckProfileForEvent,
  pickAudioOrder,
  readMuted,
  saveMuted,
  trackUrls,
  type TrackId,
} from './musicaReglas';

export type MusicPlayer = {
  setTrack(id: TrackId): void;
  getTrack(): TrackId | null;
  isMuted(): boolean;
  setMuted(muted: boolean): void;
  toggleMute(): boolean;
  duck(eventKind: string, riel?: string): void;
  pause(): void;
  resume(): void;
  onChange(cb: (muted: boolean) => void): () => void;
  destroy(): void;
};

const BGM_BASE_GAIN = 0.42; // Leaves clean headroom for pinball SFX and mobile speakers

function supportsOpus(): boolean {
  try {
    const a = document.createElement('audio');
    return a.canPlayType('audio/ogg; codecs="opus"') !== '';
  } catch {
    return false;
  }
}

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

export function createMusicPlayer(initialTrack?: TrackId): MusicPlayer {
  const store = browserStore();
  let muted = readMuted(store);
  let currentTrack: TrackId | null = initialTrack ?? null;
  let paused = false;
  let destroyed = false;
  let unlocked = false;

  let ctx: AudioContext | null = null;
  let masterGain: GainNode | null = null;
  let duckGain: GainNode | null = null;
  let source: AudioBufferSourceNode | null = null;
  let playingTrack: TrackId | null = null;
  let loadSeq = 0;

  const buffers = new Map<TrackId, AudioBuffer>();
  const listeners = new Set<(m: boolean) => void>();
  const opus = supportsOpus();

  function emit(): void {
    for (const cb of listeners) cb(muted);
  }

  function ensureContext(): AudioContext | null {
    if (destroyed) return null;
    if (!ctx) {
      ctx = createAudioContext();
      if (!ctx) return null;
      duckGain = ctx.createGain();
      duckGain.gain.value = 1.0;
      masterGain = ctx.createGain();
      masterGain.gain.value = muted || paused ? 0.0 : BGM_BASE_GAIN;
      duckGain.connect(masterGain);
      masterGain.connect(ctx.destination);
    }
    return ctx;
  }

  function stopSource(): void {
    if (source) {
      try {
        source.stop();
        source.disconnect();
      } catch {
        // already stopped
      }
      source = null;
      playingTrack = null;
    }
  }

  function rampMaster(target: number, fadeSec: number): void {
    if (!ctx || !masterGain) return;
    const now = ctx.currentTime;
    try {
      masterGain.gain.cancelScheduledValues(now);
      masterGain.gain.setValueAtTime(masterGain.gain.value, now);
      masterGain.gain.linearRampToValueAtTime(target, now + Math.max(0.01, fadeSec));
    } catch {
      masterGain.gain.value = target;
    }
  }

  async function fetchAndDecode(id: TrackId, ac: AudioContext): Promise<AudioBuffer | null> {
    const cached = buffers.get(id);
    if (cached) return cached;
    const urls = trackUrls(id);
    for (const ext of pickAudioOrder(opus)) {
      try {
        const res = await fetch(urls[ext]);
        if (!res.ok) continue;
        const arr = await res.arrayBuffer();
        const decoded = await ac.decodeAudioData(arr.slice(0));
        buffers.set(id, decoded);
        return decoded;
      } catch {
        // try next format fallback
      }
    }
    return null;
  }

  async function startTrack(id: TrackId): Promise<void> {
    if (destroyed || muted || paused) return;
    const ac = ensureContext();
    if (!ac) return;
    if (ac.state === 'suspended') {
      try {
        await ac.resume();
      } catch {
        return; // still waiting for a real user gesture
      }
    }
    if (ac.state !== 'running') return;
    unlocked = true;
    if (playingTrack === id && source) return;

    const seq = ++loadSeq;
    const buf = await fetchAndDecode(id, ac);
    if (!buf || destroyed || muted || paused || seq !== loadSeq || currentTrack !== id) return;
    if (!duckGain || !masterGain) return;

    stopSource();
    const src = ac.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    const bounds = computeLoopBounds(buf.duration, TRACKS[id].loopSec);
    if (bounds.end > bounds.start) {
      src.loopStart = bounds.start;
      src.loopEnd = bounds.end;
    }
    src.connect(duckGain);

    // Smooth fade-in from 0 so music enters cleanly
    const now = ac.currentTime;
    masterGain.gain.cancelScheduledValues(now);
    masterGain.gain.setValueAtTime(0.0, now);
    masterGain.gain.linearRampToValueAtTime(BGM_BASE_GAIN, now + 0.45);
    src.start(now, bounds.start);
    source = src;
    playingTrack = id;
  }

  function unlockFromGesture(): void {
    if (destroyed) return;
    const ac = ensureContext();
    if (!ac) return;
    if (ac.state === 'suspended') {
      void ac
        .resume()
        .then(() => {
          unlocked = true;
          if (currentTrack && !muted && !paused) void startTrack(currentTrack);
        })
        .catch(() => {});
    } else {
      unlocked = true;
      if (currentTrack && !muted && !paused && !source) void startTrack(currentTrack);
    }
  }

  const onVis = () => {
    if (destroyed) return;
    if (document.hidden) {
      rampMaster(0.0, 0.12);
      if (ctx && ctx.state === 'running') void ctx.suspend().catch(() => {});
    } else if (!paused && !muted) {
      if (ctx && ctx.state === 'suspended') {
        void ctx
          .resume()
          .then(() => {
            if (currentTrack && !source) void startTrack(currentTrack);
            else rampMaster(BGM_BASE_GAIN, 0.25);
          })
          .catch(() => {});
      } else if (currentTrack && !source && unlocked) {
        void startTrack(currentTrack);
      } else {
        rampMaster(BGM_BASE_GAIN, 0.25);
      }
    }
  };

  addEventListener('pointerdown', unlockFromGesture, { passive: true });
  addEventListener('keydown', unlockFromGesture, { passive: true });
  addEventListener('touchstart', unlockFromGesture, { passive: true });
  document.addEventListener('visibilitychange', onVis);

  // Try starting immediately if the browser/webview already permits autoplay
  if (currentTrack && !muted) {
    void startTrack(currentTrack);
  }

  return {
    setTrack(id: TrackId): void {
      if (currentTrack === id && playingTrack === id && source) return;
      currentTrack = id;
      stopSource();
      if (!muted && !paused) void startTrack(id);
    },
    getTrack(): TrackId | null {
      return currentTrack;
    },
    isMuted(): boolean {
      return muted;
    },
    setMuted(next: boolean): void {
      if (muted === next) return;
      muted = next;
      saveMuted(store, muted);
      if (muted) {
        rampMaster(0.0, 0.12);
        loadSeq++;
        setTimeout(() => {
          if (muted) stopSource();
        }, 140);
      } else if (!paused && currentTrack) {
        void startTrack(currentTrack);
      }
      emit();
    },
    toggleMute(): boolean {
      this.setMuted(!muted);
      return muted;
    },
    duck(eventKind: string, riel?: string): void {
      if (destroyed || muted || paused || !ctx || !duckGain) return;
      const prof = duckProfileForEvent(eventKind, riel);
      if (!prof) return;
      const now = ctx.currentTime;
      try {
        duckGain.gain.cancelScheduledValues(now);
        duckGain.gain.setValueAtTime(duckGain.gain.value, now);
        duckGain.gain.linearRampToValueAtTime(prof.gain, now + 0.04);
        duckGain.gain.setValueAtTime(prof.gain, now + 0.04 + prof.holdSec);
        duckGain.gain.linearRampToValueAtTime(1.0, now + 0.04 + prof.holdSec + prof.releaseSec);
      } catch {
        duckGain.gain.value = 1.0;
      }
    },
    pause(): void {
      if (paused) return;
      paused = true;
      rampMaster(0.0, 0.15);
      loadSeq++;
      setTimeout(() => {
        if (paused) stopSource();
      }, 170);
    },
    resume(): void {
      if (!paused) return;
      paused = false;
      // Refresh mute preference in case the player toggled it on another view (menu <-> game)
      muted = readMuted(store);
      emit();
      if (!muted && currentTrack) void startTrack(currentTrack);
    },
    onChange(cb: (m: boolean) => void): () => void {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
    destroy(): void {
      destroyed = true;
      loadSeq++;
      stopSource();
      removeEventListener('pointerdown', unlockFromGesture);
      removeEventListener('keydown', unlockFromGesture);
      removeEventListener('touchstart', unlockFromGesture);
      document.removeEventListener('visibilitychange', onVis);
      if (ctx) {
        void ctx.close().catch(() => {});
        ctx = null;
      }
    },
  };
}
