// Captura sin ventana con el Chromium de Playwright (ya descargado en ~/Library/Caches/ms-playwright).
// Necesita playwright-core instalado aparte (npm i playwright-core) y vite preview corriendo en el puerto 4173.
// Uso: node captura_mapa3d.mjs PREFIJO_SALIDA

import { chromium } from "playwright-core";
const out = process.argv[2];
const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium-1187/chrome-mac/Chromium.app/Contents/MacOS/Chromium", args: ["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"] });
const logs = [];
for (const v of ["cadet", "arriba"]) {
  const p = await b.newPage({ viewport: { width: 576, height: 1024 } });
  p.on("pageerror", e => logs.push(e.message)); p.on("console", m => { if (m.type() === "error") logs.push(m.text()); });
  await p.goto("http://localhost:4173/mapa3d.html?vista=" + v);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });
  await p.waitForTimeout(600);
  await p.screenshot({ path: `${out}_${v}.png` });
}
console.log(JSON.stringify(logs.slice(0, 5)));
await b.close();
