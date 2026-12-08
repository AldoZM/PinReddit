// Performance measurement the client sends (src/client/telemetry.js) during the tech test.
export type TelemetryReport = {
  label: string;
  page: string;
  readyMs: number | null;
  avgFps: number;
  minFps: number;
  worstFrameMs: number;
  fps: number[];
  screen: string;
  viewport: string;
  dpr: number;
  gpu: string;
  visible: string;
  hidden: number;
  ua: string;
};

// Sharing the best score as a comment from the player's account (POST /api/share-score)
export type ShareScoreRequest = { score: number };
export type ShareScoreResponse =
  | { type: 'share'; ok: true }
  | { type: 'share'; ok: false; reason: 'invalid' | 'already' | 'anonymous' | 'error' };

export type TelemetryResponse = {
  type: 'telemetry';
  ok: boolean;
};
