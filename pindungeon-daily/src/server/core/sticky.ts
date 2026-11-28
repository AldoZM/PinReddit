import { reddit, redis } from '@devvit/web/server';
import { ensureStickyWith, type ShareReddit, type ShareStore } from './share';

const isPost = (id: string): id is `t3_${string}` => id.startsWith('t3_');
const isComment = (id: string): id is `t1_${string}` => id.startsWith('t1_');
const asComment = (id: string): `t1_${string}` => {
  if (!isComment(id)) throw new Error(`not a comment id: ${id}`);
  return id;
};

// Devvit's Redis and Reddit behind the small interfaces the share flow is tested with
export const shareStore: ShareStore = {
  get: (k) => redis.get(k),
  setNx: async (k, v, ttlS) => {
    await redis.set(k, v, { nx: true, ...(ttlS ? { expiration: new Date(Date.now() + ttlS * 1000) } : {}) });
  },
  set: async (k, v) => {
    await redis.set(k, v);
  },
  del: (k) => redis.del(k),
};

export const shareReddit: ShareReddit = {
  postAsApp: async (postId, text) => {
    if (!isPost(postId)) throw new Error(`not a post id: ${postId}`);
    return (await reddit.submitComment({ id: postId, text, runAs: 'APP' })).id;
  },
  pin: async (id) => (await reddit.getCommentById(asComment(id))).distinguish(true),
  remove: (id) => reddit.remove(asComment(id), false),
  replyAsUser: async (id, text) => {
    await reddit.submitComment({ id: asComment(id), text, runAs: 'USER' });
  },
};

export const ensureSticky = (postId: string): Promise<string> => ensureStickyWith(shareStore, shareReddit, postId);
