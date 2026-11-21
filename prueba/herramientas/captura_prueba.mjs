// Captura sin ventana con el Chromium de Playwright (ya descargado en ~/Library/Caches/ms-playwright).
// Necesita playwright-core instalado aparte (npm i playwright-core) y vite preview corriendo en el puerto 4173.
// Uso: node captura_prueba.mjs PREFIJO_SALIDA

import { chromium } from "playwright-core";
const out = process.argv[2];
const browser = await chromium.launch({
  executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium-1187/chrome-mac/Chromium.app/Contents/MacOS/Chromium",
  args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"],
  headless: true,
});
const page = await browser.newPage({ viewport: { width: 432, height: 768 } });
const logs = [];
page.on("console", (m) => logs.push(m.type() + ": " + m.text()));
page.on("pageerror", (e) => logs.push("ERROR: " + e.message));
await page.goto("http://localhost:4173/");
await page.waitForFunction(() => window.__ready === true, null, { timeout: 15000 });
await page.waitForTimeout(800);
await page.screenshot({ path: out + "_0.png" });
// launch and let it play a bit with random flips
await page.keyboard.down("Space"); await page.waitForTimeout(700); await page.keyboard.up("Space");
for (let i = 0; i < 6; i++) {
  await page.waitForTimeout(400);
  await page.screenshot({ path: out + `_${i + 1}.png` });
}
// put the ball straight on the rail to see it ride
await page.evaluate(() => { const t = window.__table; t.ball.setActive(false); t.onRail = true; t.ride.start(1250); });
for (let i = 0; i < 4; i++) { await page.waitForTimeout(150); await page.screenshot({ path: out + `_rail${i}.png` }); }
await page.waitForTimeout(3000);
const stats = await page.evaluate(() => window.__stats);
console.log(JSON.stringify({ stats, logs: logs.slice(0, 12) }));
await browser.close();
