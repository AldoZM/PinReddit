// Frame around the game (expanded view): while the table loads, the chosen ball drops onto the dungeon
// wall with LOADING, and when the table is ready a diamond wipe uncovers it (same wipe as the menu).
// Inside Reddit a MENU button covers the table again and returns to the feed card.
import { exitExpandedMode, getWebViewMode } from '@devvit/web/client';
import { C, bricks, button, centered, drawBall, drawWipe, loadBallTexture, type Button } from './menu/draw';
import { dropPose } from './menu/motion';
import { WIPE_S } from './menu/nav';
import { browserStore, readChosenBall } from './menu/records';
import type { BallTexture } from './menu/ballShade';

const el = document.getElementById('intro');
const ctx = el instanceof HTMLCanvasElement ? el.getContext('2d') : null;

// the intro stays at least this long so the drop reads, even when the table loads fast
const MIN_INTRO_S = 1.3;
const OPEN_S = WIPE_S * 2;

let tex: BallTexture | null = null;
void loadBallTexture(readChosenBall(browserStore()) ?? 'acero')
  .then((t) => {
    tex = t;
  })
  .catch(() => {});

const ready = () => Reflect.get(window, '__ready') === true;

function inReddit(): boolean {
  try {
    return getWebViewMode() === 'expanded';
  } catch {
    return false; // itch.io build or local file: no Devvit host
  }
}

if (el instanceof HTMLCanvasElement && ctx) {
  const cv = el;
  const g = ctx;
  let W = 0;
  let H = 0;
  let bg = bricks(1, 1, 2);
  const resize = () => {
    const s = Math.max(1, Math.round(Math.min(innerWidth, innerHeight) / 220));
    W = Math.ceil(innerWidth / s);
    H = Math.ceil(innerHeight / s);
    cv.width = W;
    cv.height = H;
    bg = bricks(W, H, 2);
  };
  addEventListener('resize', resize);
  resize();

  let start: number | null = null;
  let dropStart: number | null = null;
  let openAt: number | null = null;
  // closing: set when MENU is pressed, the wipe covers the table again
  let closingAt: number | null = null;
  let origin = { x: 0, y: 0 };
  let running = true;
  const mask = document.createElement('canvas');

  const frame = (ms: number) => {
    const t = ms / 1000;
    start ??= t;
    if (tex && dropStart === null) dropStart = t;
    const r = Math.round(Math.min(W, H) * 0.12);
    const cy = Math.round(H * 0.45);
    if (openAt === null && closingAt === null && ready() && t - start > MIN_INTRO_S) {
      openAt = t;
      origin = { x: W / 2, y: cy };
    }
    if (closingAt !== null) {
      // covering the table on the way back to the menu
      g.clearRect(0, 0, W, H);
      drawWipe(g, W, H, Math.min(1, (t - closingAt) / WIPE_S), origin.x, origin.y);
      requestAnimationFrame(frame);
      return;
    }
    g.clearRect(0, 0, W, H);
    const open = openAt === null ? 0 : (t - openAt) / OPEN_S;
    if (open >= 1) {
      cv.style.display = 'none';
      running = false;
      return; // the intro is over; the canvas comes back only for the MENU wipe
    }
    // the intro scene: dungeon wall, the chosen ball dropping in and LOADING
    g.drawImage(bg, 0, 0);
    if (tex && dropStart !== null) {
      const pose = dropPose(t - dropStart, cy + r + 4);
      drawBall(g, tex, W / 2, cy + pose.y + r * (1 - pose.sy), r, pose.spin, pose.sx, pose.sy);
    }
    const dots = '.'.repeat(1 + (Math.floor(t * 3) % 3));
    centered(g, `LOADING${dots}`, W / 2, cy + r + 18, 2, C.crema);
    if (open > 0) {
      // the wipe uncovers the table from the ball outward: keep the scene only where it still covers
      // (the diamonds go to a mask first: destination-in per diamond would erase the others)
      mask.width = W;
      mask.height = H;
      const m = mask.getContext('2d');
      if (m) drawWipe(m, W, H, 1 - open, origin.x, origin.y, true);
      g.save();
      g.globalCompositeOperation = 'destination-in';
      g.drawImage(mask, 0, 0);
      g.restore();
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);

  // MENU button (only inside Reddit, where there is a feed card to go back to)
  const btn = document.getElementById('menu-button');
  if (btn instanceof HTMLCanvasElement && inReddit()) {
    const b: Button = { id: 'menu', label: 'MENU', x: 2, y: 2, w: 34, h: 15, ...{ color: C.pizarra, light: C.pizarraLuz, dark: C.pizarraOsc }, tk: 1 };
    btn.width = 38;
    btn.height = 22;
    const bg2 = btn.getContext('2d');
    const paint = (down: boolean) => {
      if (!bg2) return;
      bg2.clearRect(0, 0, btn.width, btn.height);
      button(bg2, b, false, down, 1);
    };
    paint(false);
    // shown only while the ball waits in the launcher or the game is over, so it never gets in the way
    // of the flippers (on phones it sits over the corner of the title board)
    const between = () => {
      const table: unknown = Reflect.get(window, '__table');
      if (typeof table !== 'object' || table === null) return true;
      return Reflect.get(table, 'inLane') === true || Reflect.get(table, 'gameOver') === true;
    };
    setInterval(() => {
      btn.style.display = closingAt === null && between() ? 'block' : 'none';
    }, 200);
    btn.style.display = 'block';
    btn.addEventListener('pointerdown', (e) => {
      e.stopPropagation();
      paint(true);
    });
    btn.addEventListener('pointerup', () => paint(false));
    btn.addEventListener('pointerleave', () => paint(false));
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      // the wipe covers the table from the button while Reddit closes the expanded view
      const r = btn.getBoundingClientRect();
      origin = { x: ((r.left + r.width / 2) * W) / innerWidth, y: ((r.top + r.height / 2) * H) / innerHeight };
      closingAt = performance.now() / 1000;
      cv.style.display = 'block';
      if (!running) {
        running = true;
        requestAnimationFrame(frame);
      }
      try {
        exitExpandedMode(e);
      } catch (err) {
        console.warn('could not leave expanded mode', err);
      }
    });
  }
}
