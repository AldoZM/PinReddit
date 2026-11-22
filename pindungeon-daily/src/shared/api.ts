// Medicion de rendimiento que manda el cliente (src/client/telemetry.js) durante la prueba tecnica.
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
  oculta: number;
  ua: string;
};

export type TelemetryResponse = {
  type: 'telemetry';
  ok: boolean;
};
