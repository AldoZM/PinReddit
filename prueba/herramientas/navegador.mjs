// Options to open Playwright's Chromium without a window, on the Mac or on Windows.
// Uses the Chromium already downloaded (downloads nothing). On the Mac it draws with Metal; on Windows with D3D11.
import { existsSync } from "fs";
import { join } from "path";

const MAC = join(process.env.HOME || "", "Library/Caches/ms-playwright/chromium-1187/chrome-mac/Chromium.app/Contents/MacOS/Chromium");
const WIN_DIR = join(process.env.LOCALAPPDATA || "", "ms-playwright");
const WIN = [join(WIN_DIR, "chromium-1223/chrome-win64/chrome.exe"), join(WIN_DIR, "chromium-1187/chrome-win/chrome.exe")];

export function opcionesNavegador() {
  const mac = process.platform === "darwin";
  const executablePath = mac ? MAC : WIN.find((p) => existsSync(p));
  if (!executablePath || !existsSync(executablePath)) throw new Error("Playwright's Chromium was not found");
  return {
    executablePath,
    args: [mac ? "--use-angle=metal" : "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"],
    headless: true,
  };
}
