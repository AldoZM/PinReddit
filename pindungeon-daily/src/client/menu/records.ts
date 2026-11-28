// Player records and chosen ball, kept in the browser (localStorage) until the server keeps them.
// Every access is guarded: storage can be missing or blocked inside Reddit's web view.

export type KeyStore = { getItem(key: string): string | null; setItem(key: string, value: string): void };
export type Records = { best: number; last: number; games: number };

const KEYS = { best: 'pdd_best', last: 'pdd_last', games: 'pdd_games', ball: 'pdd_bola', shared: 'pdd_shared:' } as const;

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

export function readRecords(store: KeyStore | null): Records {
  return { best: count(read(store, KEYS.best)), last: count(read(store, KEYS.last)), games: count(read(store, KEYS.games)) };
}

export function recordGame(store: KeyStore | null, score: number): Records & { newBest: boolean } {
  const before = readRecords(store);
  const last = count(String(score));
  const newBest = last > before.best;
  const now = { best: newBest ? last : before.best, last, games: before.games + 1 };
  write(store, KEYS.best, String(now.best));
  write(store, KEYS.last, String(now.last));
  write(store, KEYS.games, String(now.games));
  return { ...now, newBest };
}

// the game (juegoGemini.js) loads the ball saved under this same key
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
