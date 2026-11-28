import { test } from 'node:test';
import assert from 'node:assert/strict';
import { STICKY_TEXT, ensureStickyWith, shareWith, type ShareReddit, type ShareStore } from './share.ts';

const tick = () => new Promise((r) => setTimeout(r, 1));

// in-memory Redis with the same nx/ttl semantics; every call yields so requests interleave
function memStore() {
  const m = new Map<string, string>();
  const ttls = new Map<string, number>();
  const store: ShareStore = {
    get: async (k) => (await tick(), m.get(k)),
    setNx: async (k, v, ttlS) => {
      await tick();
      if (m.has(k)) return;
      m.set(k, v);
      if (ttlS) ttls.set(k, ttlS);
    },
    set: async (k, v) => void (await tick(), m.set(k, v)),
    del: async (k) => void (await tick(), m.delete(k), ttls.delete(k)),
  };
  return { m, ttls, store };
}

function fakeReddit(opts: { pinFails?: boolean; replyFailsOn?: Set<string> } = {}) {
  let n = 0;
  const app: string[] = [];
  const removed: string[] = [];
  const replies: { parent: string; text: string }[] = [];
  const rd: ShareReddit = {
    postAsApp: async (_postId, text) => {
      await tick();
      const id = `t1_c${++n}`;
      app.push(`${id}:${text}`);
      return id;
    },
    pin: async () => {
      await tick();
      if (opts.pinFails) throw new Error('no mod rights');
    },
    remove: async (id) => void (await tick(), removed.push(id)),
    replyAsUser: async (parent, text) => {
      await tick();
      if (opts.replyFailsOn?.has(parent)) throw new Error('parent gone');
      replies.push({ parent, text });
    },
  };
  return { rd, app, removed, replies };
}

void test('two taps at once post a single comment', async () => {
  const { store } = memStore();
  const r = fakeReddit();
  const res = await Promise.all([shareWith(store, r.rd, 't3_p', 'aldo', 500), shareWith(store, r.rd, 't3_p', 'aldo', 500)]);
  assert.equal(r.replies.length, 1);
  assert.deepEqual([...res].sort(), ['already', 'ok']);
});

void test('the share lock always carries an expiry and is released after', async () => {
  const { m, ttls, store } = memStore();
  const seen: (number | undefined)[] = [];
  const spy: ShareStore = { ...store, setNx: async (k, v, t) => (k.startsWith('sharing:') && seen.push(t), store.setNx(k, v, t)) };
  await shareWith(spy, fakeReddit().rd, 't3_p', 'aldo', 500);
  assert.ok(seen.length === 1 && (seen[0] ?? 0) > 0);
  assert.equal(m.has('sharing:t3_p:aldo'), false);
  assert.equal(ttls.size, 0);
});

void test('a failed reply releases the lock so a retry works', async () => {
  const { store } = memStore();
  const bad = fakeReddit({ replyFailsOn: new Set(['t1_c1', 't1_c2']) });
  await assert.rejects(shareWith(store, bad.rd, 't3_p', 'aldo', 500));
  const good = fakeReddit();
  assert.equal(await shareWith(store, good.rd, 't3_p', 'aldo', 500), 'ok');
});

void test('a pin that fails still keeps the pinned comment id', async () => {
  const { store } = memStore();
  const r = fakeReddit({ pinFails: true });
  const a = await ensureStickyWith(store, r.rd, 't3_p');
  const b = await ensureStickyWith(store, r.rd, 't3_p');
  assert.equal(a, b);
  assert.equal(r.app.length, 1);
  assert.equal(r.app[0], `${a}:${STICKY_TEXT}`);
});

void test('two first shares at once end with one pinned comment', async () => {
  const { store } = memStore();
  const r = fakeReddit();
  const [a, b] = await Promise.all([ensureStickyWith(store, r.rd, 't3_p'), ensureStickyWith(store, r.rd, 't3_p')]);
  assert.equal(a, b);
  assert.equal(r.app.length - r.removed.length, 1);
});

void test('a removed pinned comment is made again once', async () => {
  const { m, store } = memStore();
  m.set('sticky:t3_p', 't1_gone');
  const r = fakeReddit({ replyFailsOn: new Set(['t1_gone']) });
  assert.equal(await shareWith(store, r.rd, 't3_p', 'aldo', 500), 'ok');
  assert.equal(r.replies.length, 1);
  assert.notEqual(m.get('sticky:t3_p'), 't1_gone');
});

void test('a score not better than the shared one is refused', async () => {
  const { m, store } = memStore();
  m.set('shared:t3_p:aldo', '500');
  const r = fakeReddit();
  assert.equal(await shareWith(store, r.rd, 't3_p', 'aldo', 500), 'already');
  assert.equal(r.replies.length, 0);
});
