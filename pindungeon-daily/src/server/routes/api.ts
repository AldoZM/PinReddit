import { Hono } from 'hono';
import { context, reddit } from '@devvit/web/server';
import type { ShareScoreResponse, TelemetryReport, TelemetryResponse } from '../../shared/api';
import { shareWith, validScore } from '../core/share';
import { shareReddit, shareStore } from '../core/sticky';

export const api = new Hono();

// Prueba tecnica: el cliente manda fps, tiempo de carga y datos del dispositivo; se escriben en el log
// para leerlos con `npx devvit logs <subreddit>`.
api.post('/telemetry', async (c) => {
  const report = await c.req.json<TelemetryReport>();
  const username = (await reddit.getCurrentUsername()) ?? 'anonymous';
  console.log(
    `[telemetry] ${JSON.stringify({ user: username, postId: context.postId ?? null, ...report })}`
  );
  return c.json<TelemetryResponse>({ type: 'telemetry', ok: true });
});

// The player's best score as their own reply to the pinned comment. The client asks first and shows
// the exact text; here the score is checked and only a better one than last time is posted.
api.post('/share-score', async (c) => {
  const fail = (reason: 'invalid' | 'already' | 'anonymous' | 'error', status: 400 | 401 | 409 | 500) =>
    c.json<ShareScoreResponse>({ type: 'share', ok: false, reason }, status);
  try {
    const body: unknown = await c.req.json().catch(() => null);
    const score = validScore(typeof body === 'object' && body !== null ? Reflect.get(body, 'score') : undefined);
    const postId = context.postId;
    if (score === null || !postId) return fail('invalid', 400);
    const username = await reddit.getCurrentUsername();
    if (!username) return fail('anonymous', 401);
    const res = await shareWith(shareStore, shareReddit, postId, username, score);
    return res === 'ok' ? c.json<ShareScoreResponse>({ type: 'share', ok: true }) : fail('already', 409);
  } catch (err) {
    console.error('[share-score]', err);
    return fail('error', 500);
  }
});
