// Opciones para abrir el Chromium de Playwright sin ventana, en la Mac o en Windows.
// Usa el Chromium que ya esta descargado (no descarga nada). En la Mac dibuja con Metal; en Windows con D3D11.
import { existsSync } from "fs";
import { join } from "path";

const MAC = join(process.env.HOME || "", "Library/Caches/ms-playwright/chromium-1187/chrome-mac/Chromium.app/Contents/MacOS/Chromium");
const WIN_DIR = join(process.env.LOCALAPPDATA || "", "ms-playwright");
const WIN = [join(WIN_DIR, "chromium-1223/chrome-win64/chrome.exe"), join(WIN_DIR, "chromium-1187/chrome-win/chrome.exe")];

export function opcionesNavegador() {
  const mac = process.platform === "darwin";
  const executablePath = mac ? MAC : WIN.find((p) => existsSync(p));
  if (!executablePath || !existsSync(executablePath)) throw new Error("No se encontro el Chromium de Playwright");
  return {
    executablePath,
    args: [mac ? "--use-angle=metal" : "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"],
    headless: true,
  };
}
