// Frame around the game (expanded view): while the table loads, the chosen ball drops onto the dungeon
// wall with LOADING, and when the table is ready a diamond wipe uncovers it (same wipe as the menu).
// Inside Reddit a MENU button covers the table again and returns to the feed card.
import { exitExpandedMode, getWebViewMode } from '@devvit/web/client';
import { C, acentered, awidth, bricks, button, drawBall, drawWipe, liveBall, liveOpts, loadArcadeFont, loadBallTextures, stepLive, type BallInfo, type Button, type LiveBall } from './menu/draw';
import { dropPose } from './menu/motion';
import { WIPE_S } from './menu/nav';
import { DEFAULT_BALL, browserStore, readChosenBall } from './menu/records';
import type { BallTexture } from './menu/ballShade';
import type { MusicPlayer } from './audio/musica';
import type { Sfx } from './pinball/audio';
import { UI_GAIN, uiSound } from './menu/uiSound';

// button sounds through the game's sound player (juegoGemini.js window.__sfx)
function ui(id: string, musicOn = false): void {
  const s = uiSound(id, { musicOn });
  const sfx = Reflect.get(window, '__sfx') as Sfx | undefined;
  if (s) sfx?.play(s, 1, 0, UI_GAIN);
}

const el = document.getElementById('intro');
const ctx = el instanceof HTMLCanvasElement ? el.getContext('2d') : null;

// the intro stays at least this long so the drop reads, even when the table loads fast
const MIN_INTRO_S = 1.3;
const OPEN_S = WIPE_S * 2;

// the MENU button is painted again once the font is in
const fontReady = loadArcadeFont();
let tex: BallTexture | null = null;
let glowTex: BallTexture | null = null;
let ballInfo: BallInfo | null = null;
let ballLive: LiveBall | null = null;
const chosenId = readChosenBall(browserStore()) ?? DEFAULT_BALL;
void fetch('assets/bolas/bolas.json')
  .then((r) => r.json())
  .then((list: BallInfo[]) => {
    // a ball saved before it left the game falls back to the default, then to the first one
    const info = list.find((b) => b.id === chosenId) ?? list.find((b) => b.id === DEFAULT_BALL) ?? list[0];
    if (!info) return null;
    ballInfo = info;
    ballLive = liveBall(info);
    return loadBallTextures(info);
  })
  .then((l) => {
    if (!l) return;
    tex = l.tex;
    glowTex = l.glow;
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
  let introOver = false;
  const mask = document.createElement('canvas');

  let lastT: number | null = null;
  const frame = (ms: number) => {
    const t = ms / 1000;
    const dt = lastT === null ? 0 : Math.min(0.1, Math.max(0, t - lastT));
    lastT = t;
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
      introOver = true;
      return; // the intro is over; the canvas comes back only for the MENU wipe
    }
    // the intro scene: dungeon wall, the chosen ball dropping in and LOADING
    g.drawImage(bg, 0, 0);
    if (tex && dropStart !== null) {
      const pose = dropPose(t - dropStart, cy + r + 4);
      const by = cy + pose.y + r * (1 - pose.sy);
      if (ballLive) stepLive(ballLive, by, r, pose.impact, dt);
      const opts = ballInfo ? liveOpts(ballInfo, ballLive, glowTex, t) : { glow: glowTex };
      drawBall(g, tex, W / 2, by, r, pose.spin, pose.sx, pose.sy, opts);
    }
    const dots = '.'.repeat(1 + (Math.floor(t * 3) % 3));
    acentered(g, `LOADING${dots}`, W / 2, cy + r + 14, 1, 'arcade', C.crema);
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

  // On a computer the game only gets the keys once the player clicks it (inside Reddit it is a frame of the
  // page): until then a big notice over the table asks for that click. Phones play by touch: never shown
  const hint = document.getElementById('focus-hint');
  const desktop = matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (hint instanceof HTMLCanvasElement && desktop) {
    const hg = hint.getContext('2d');
    const LINES = ['ARROWS: FLIPPERS', 'SPACE: LAUNCH'];
    const paintHint = (blink: boolean) => {
      if (!hg) return;
      const pw = Math.max(awidth('CLICK TO PLAY', 1), ...LINES.map((l) => awidth(l, 1))) + 24;
      const ph = 66;
      if (hint.width !== pw) hint.width = pw;
      hint.height = ph;
      // pixel panel: dark outline, gold frame, night fill
      hg.fillStyle = C.contorno;
      hg.fillRect(0, 0, pw, ph);
      hg.fillStyle = C.oro3;
      hg.fillRect(2, 2, pw - 4, ph - 4);
      hg.fillStyle = C.junta;
      hg.fillRect(4, 4, pw - 8, ph - 8);
      acentered(hg, 'CLICK TO PLAY', pw / 2, 8, 1, 'titulo', blink ? C.blanco : undefined);
      LINES.forEach((l, i) => acentered(hg, l, pw / 2, 28 + i * 16, 1, 'arcade', C.crema));
      // css size: whole pixels, about half the width of the table
      const s = Math.max(2, Math.floor(Math.min(innerWidth * 0.7, innerHeight * 0.45, 420) / pw));
      hint.style.width = `${pw * s}px`;
      hint.style.height = `${ph * s}px`;
    };
    let tick = 0;
    setInterval(() => {
      const show = introOver && closingAt === null && !document.hasFocus();
      hint.style.display = show ? 'block' : 'none';
      if (show) paintHint(++tick % 4 < 2);
    }, 250);
    // a click on the notice focuses the frame like a click on the table
    hint.addEventListener('pointerdown', () => {
      window.focus();
      hint.style.display = 'none';
    });
  }

  // MENU button (only inside Reddit, where there is a feed card to go back to)
  const btn = document.getElementById('menu-button');
  if (btn instanceof HTMLCanvasElement && inReddit()) {
    const b: Button = { id: 'menu', label: 'MENU', x: 1, y: 1, w: 42, h: 19, ...{ color: C.pizarra, light: C.pizarraLuz, dark: C.pizarraOsc }, tk: 1 };
    btn.width = 44;
    btn.height = 24;
    const bg2 = btn.getContext('2d');
    const paint = (down: boolean) => {
      if (!bg2) return;
      bg2.clearRect(0, 0, btn.width, btn.height);
      button(bg2, b, false, down, 1);
    };
    paint(false);
    void fontReady.then(() => paint(false));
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
      const m = Reflect.get(window, '__music') as MusicPlayer | undefined;
      m?.pause();
      ui('exit');
      try {
        exitExpandedMode(e);
      } catch (err) {
        console.warn('could not leave expanded mode', err);
      }
    });
  }

  // BGM / MUTE button (top-right corner, synced with juegoGemini's table music player)
  const mbtn = document.getElementById('music-button');
  if (mbtn instanceof HTMLCanvasElement) {
    mbtn.width = 44;
    mbtn.height = 24;
    const mg = mbtn.getContext('2d');
    const getMusic = () => Reflect.get(window, '__music') as MusicPlayer | undefined;
    const paintMusic = (down: boolean) => {
      if (!mg) return;
      const muted = getMusic()?.isMuted() ?? false;
      const mb: Button = {
        id: 'music',
        label: muted ? 'MUTE' : 'BGM',
        x: 1,
        y: 1,
        w: 42,
        h: 19,
        ...(muted
          ? { color: C.pizarra, light: C.pizarraLuz, dark: C.pizarraOsc }
          : { color: C.verde, light: C.verdeLuz, dark: C.verdeOsc }),
        tk: 1,
      };
      mg.clearRect(0, 0, mbtn.width, mbtn.height);
      button(mg, mb, false, down, 1);
    };
    paintMusic(false);
    void fontReady.then(() => paintMusic(false));
    const bindChange = () => {
      const m = getMusic();
      if (m) {
        m.onChange(() => paintMusic(false));
        paintMusic(false);
      } else {
        setTimeout(bindChange, 100);
      }
    };
    bindChange();
    mbtn.addEventListener('pointerdown', (e) => {
      e.stopPropagation();
      paintMusic(true);
    });
    mbtn.addEventListener('pointerup', (e) => {
      e.stopPropagation();
      paintMusic(false);
    });
    mbtn.addEventListener('pointerleave', () => paintMusic(false));
    mbtn.addEventListener('click', (e) => {
      e.stopPropagation();
      getMusic()?.toggleMute();
      ui('music', !(getMusic()?.isMuted() ?? true));
      paintMusic(false);
    });
  }
}
