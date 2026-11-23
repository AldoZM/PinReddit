// PRUEBA TECNICA: mide la pagina en el dispositivo real (celular dentro de Reddit) y manda el resultado al
// servidor de la app, que lo escribe en el log (`npx devvit logs`). Cuenta sus propios cuadros, asi sirve
// igual para el juego y para el mockup.
const page = location.pathname.split("/").pop() || "game.html";
const t0 = performance.now();
let readyMs = null;
const perSecond = [];
let worstMs = 0;
let frames = 0;
let last = t0;
let secondStart = t0;

function gpuName() {
  try {
    const gl = document.createElement("canvas").getContext("webgl2") || document.createElement("canvas").getContext("webgl");
    if (!gl) return "sin webgl";
    const info = gl.getExtension("WEBGL_debug_renderer_info");
    return info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  } catch {
    return "desconocido";
  }
}

function frame(now) {
  if (readyMs === null && window.__ready) readyMs = Math.round(now - t0);
  if (readyMs !== null) {
    worstMs = Math.max(worstMs, now - last);
    frames++;
    if (now - secondStart >= 1000) {
      perSecond.push(Math.round((frames * 1000) / (now - secondStart)));
      frames = 0;
      secondStart = now;
    }
  } else {
    secondStart = now;
  }
  last = now;
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
let vecesOculta = 0;
document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && vecesOculta++);

// los primeros 2 s despues de cargar no cuentan para el peor cuadro (compilacion de shaders)
setTimeout(() => (worstMs = 0), 2000);

function send(label) {
  const samples = perSecond.slice(2);
  const avg = samples.length ? Math.round(samples.reduce((a, b) => a + b, 0) / samples.length) : 0;
  const body = {
    label,
    page,
    readyMs,
    avgFps: avg,
    minFps: samples.length ? Math.min(...samples) : 0,
    worstFrameMs: Math.round(worstMs),
    fps: perSecond,
    screen: `${screen.width}x${screen.height}`,
    viewport: `${innerWidth}x${innerHeight}`,
    dpr: devicePixelRatio,
    gpu: gpuName(),
    // si la pestana estuvo oculta, el navegador detiene la animacion y no hay cuadros que contar
    visible: document.visibilityState,
    oculta: vecesOculta,
    ua: navigator.userAgent,
  };
  fetch("/api/telemetry", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    keepalive: true,
  }).catch(() => {});
}

// fuera de Reddit (build de itch.io) no hay servidor de la app: no se manda nada
if (import.meta.env.MODE !== "itch") {
  setTimeout(() => send("15s"), 15000);
  setTimeout(() => send("45s"), 45000);
}
