// Player records and chosen ball, kept in the browser (localStorage) until the server keeps them.
// The daily best is kept per post (one table per day) and free play keeps a best per table; only the
// daily best is shared. Every access is guarded: storage can be missing or blocked inside Reddit's web view.
import type { TableId } from '../../shared/tables';

export type KeyStore = { getItem(key: string): string | null; setItem(key: string, value: string): void };
export type Records = { best: number; last: number; games: number };
// where a finished game counts: the daily table of a post (or of a UTC day outside Reddit), or free play
export type Where = { mode: 'daily'; key: string } | { mode: 'free'; table: TableId };

const KEYS = {
  daily: 'pdd_best:',
  table: 'pdd_best_mesa:',
  last: 'pdd_last',
  games: 'pdd_games',
  ball: 'pdd_bola',
  shared: 'pdd_shared:',
} as const;

function read(store: KeyStore | null, key: string): string | null {
  try {
    return store ? store.getItem(key) : null;
  } catch {
    return null;
  }
}
function write(store: KeyStore | null, key: string, value: string): void {
  try {
    store?.setItem(key, value);
  } catch {
    // no storage: nothing is remembered
  }
}
const count = (v: string | null) => {
  const n = Math.floor(Number(v));
  return Number.isFinite(n) && n > 0 ? n : 0;
};

export const dailyKey = (postId: string | null, nowMs: number): string => postId ?? new Date(nowMs).toISOString().slice(0, 10);

export const readDailyBest = (store: KeyStore | null, key: string) => count(read(store, KEYS.daily + key));
export const readTableBest = (store: KeyStore | null, table: TableId) => count(read(store, KEYS.table + table));

// best = today's best (the one RECORD shows and SHARE MY BEST posts); last and games count every mode
export function readRecords(store: KeyStore | null, key: string): Records {
  return { best: readDailyBest(store, key), last: count(read(store, KEYS.last)), games: count(read(store, KEYS.games)) };
}

export function recordGame(store: KeyStore | null, score: number, where: Where): Records & { newBest: boolean } {
  const k = where.mode === 'daily' ? KEYS.daily + where.key : KEYS.table + where.table;
  const before = count(read(store, k));
  const last = count(String(score));
  const newBest = last > before;
  const best = newBest ? last : before;
  const games = count(read(store, KEYS.games)) + 1;
  write(store, k, String(best));
  write(store, KEYS.last, String(last));
  write(store, KEYS.games, String(games));
  return { best, last, games, newBest };
}

// the game (juegoGemini.js) loads the ball saved under this same key
// ball used until the player picks one: the cue ball
export const DEFAULT_BALL = 'blanca';

export const readChosenBall = (store: KeyStore | null) => read(store, KEYS.ball);
export const saveChosenBall = (store: KeyStore | null, id: string) => write(store, KEYS.ball, id);

// best score already posted as a comment on this post (so SHARE MY BEST shows SHARED); each daily post
// starts unshared, like the server's shared:<postId>:<user>
export const readShared = (store: KeyStore | null, postId: string) => count(read(store, KEYS.shared + postId));
export const saveShared = (store: KeyStore | null, postId: string, score: number) =>
  write(store, KEYS.shared + postId, String(count(String(score))));

// window.localStorage itself can throw when site data is blocked
export function browserStore(): KeyStore | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}
