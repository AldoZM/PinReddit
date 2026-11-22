import { Hono } from 'hono';
import { context, reddit } from '@devvit/web/server';
import type { TelemetryReport, TelemetryResponse } from '../../shared/api';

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
