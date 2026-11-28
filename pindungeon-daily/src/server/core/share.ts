// Rules for sharing a best score as a reply to the post's pinned comment (pure, tested with node --test).

export const MAX_SCORE = 999_999_999;

export const STICKY_TEXT = 'Share your best PinDungeon Daily score here: open RECORD in the game and tap SHARE MY BEST.';

// a whole score from 1 to MAX_SCORE, or null
export const validScore = (n: unknown): number | null =>
  typeof n === 'number' && Number.isInteger(n) && n >= 1 && n <= MAX_SCORE ? n : null;

// only a score better than the one already shared on this post
export const shouldShare = (prev: number, score: number): boolean => score > prev;

export const scoreComment = (score: number): string => `I scored ${score.toLocaleString('en-US')} points in PinDungeon Daily!`;

// --- the share flow, with Redis and Reddit passed in so it can be tested -----------------------------

// the Redis calls the flow needs; setNx sets only when the key is missing (ttlS: expiry in seconds)
export type ShareStore = {
  get(key: string): Promise<string | undefined>;
  setNx(key: string, value: string, ttlS?: number): Promise<void>;
  set(key: string, value: string): Promise<void>;
  del(key: string): Promise<void>;
};
export type ShareReddit = {
  postAsApp(postId: string, text: string): Promise<string>;
  pin(commentId: string): Promise<void>;
  remove(commentId: string): Promise<void>;
  replyAsUser(commentId: string, text: string): Promise<void>;
};

// a request that dies while posting frees the player after this long
export const LOCK_S = 30;

const token = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2)}`;

// The pinned comment players reply to, made once per post by the app. Its id is saved before pinning
// (a failed pin does not make a new comment every time), and if two requests make one at once, the
// one saved first stays and the other is removed.
export async function ensureStickyWith(store: ShareStore, rd: ShareReddit, postId: string): Promise<string> {
  const key = `sticky:${postId}`;
  const known = await store.get(key);
  if (known) return known;
  const id = await rd.postAsApp(postId, STICKY_TEXT);
  await store.setNx(key, id);
  const kept = await store.get(key);
  if (kept && kept !== id) {
    await rd.remove(id).catch((err: unknown) => console.error('[sticky] remove extra', err));
    return kept;
  }
  await rd.pin(id).catch((err: unknown) => console.error('[sticky] pin', err));
  return id;
}

// Posts the score as the player's reply. 'already' when it is not better than the shared one or another
// request of the same player is posting right now; throws when Reddit fails.
export async function shareWith(
  store: ShareStore,
  rd: ShareReddit,
  postId: string,
  username: string,
  score: number
): Promise<'ok' | 'already'> {
  const lock = `sharing:${postId}:${username}`;
  const mine = token();
  // set with its expiry in one call: the lock can never outlive LOCK_S
  await store.setNx(lock, mine, LOCK_S);
  if ((await store.get(lock)) !== mine) return 'already';
  try {
    const key = `shared:${postId}:${username}`;
    if (!shouldShare(Number(await store.get(key)) || 0, score)) return 'already';
    const text = scoreComment(score);
    const sticky = await ensureStickyWith(store, rd, postId);
    try {
      await rd.replyAsUser(sticky, text);
    } catch (err) {
      // the pinned comment may be gone (removed by a moderator): make it again, once
      console.error('[share] reply failed, making the pinned comment again', err);
      if ((await store.get(`sticky:${postId}`)) === sticky) await store.del(`sticky:${postId}`);
      await rd.replyAsUser(await ensureStickyWith(store, rd, postId), text);
    }
    await store.set(key, String(score));
    return 'ok';
  } finally {
    if ((await store.get(lock)) === mine) await store.del(lock);
  }
}
