// Start menu shown in the Reddit feed (inline view). Pixel-art canvas, no three.js: the PINDUNGEON
// logo whose "O" is a random game ball that drops in and rolls, plus the BALLS and RECORD screens.
// Every screen change goes through a diamond wipe; PLAY covers the card and opens the game.
import { context, requestExpandedMode } from '@devvit/web/client';
import { conComas } from './pinball/marcador.js';
import { C, bricks, button, centered, drawBall, drawWipe, fontSafe, glow, glyph, inside, loadBallTexture, text, torch, tw, type Button } from './menu/draw';
import { dropPose, logicalSize, pickBall, wrapIndex } from './menu/motion';
import { closeAll, coverage, createNav, navigate, reveal, stepNav, type Nav, type Screen } from './menu/nav';
import { browserStore, readChosenBall, readRecords, saveChosenBall } from './menu/records';
import type { BallTexture } from './menu/ballShade';

type BallInfo = { id: string; nombre: string };

const el = document.getElementById('menu');
if (!(el instanceof HTMLCanvasElement)) throw new Error('menu canvas missing');
const cv = el;
const ctx = cv.getContext('2d');
if (!ctx) throw new Error('no 2d context');
const g = ctx;

// test hooks: ?ball=<id> fixes the logo ball, ?screen=balls|record opens a screen, ?at=<s> freezes time
// at that many seconds with no wipe (for screenshots)
const params = new URLSearchParams(location.search);
const AT = params.get('at');
const START: Screen = params.get('screen') === 'balls' ? 'balls' : params.get('screen') === 'record' ? 'record' : 'title';

const store = browserStore();
let W = 400;
let H = 320;
let bg = bricks(W, H, 2);
let balls: BallInfo[] = [];
let ballsFailed = false;
let records = readRecords(store);
let chosen = readChosenBall(store) ?? 'acero';
let logoBall: string | null = params.get('ball');
let dropStart: number | null = null;
let idx = 0;
let carouselStart = 0;
let now = 0;
let away = false;
let awaySince = 0;
// start covered and uncover from the middle, so the card opens with the same wipe
let nav: Nav = AT !== null ? createNav(START) : reveal({ screen: START, target: null, phase: 'covered', p: 1 }, START);
let origin = { x: W / 2, y: H / 2 };
const pointer = { x: -1, y: -1, down: false, startX: 0 };

// --- ball textures, loaded on demand ---------------------------------------------------------------
const textures = new Map<string, BallTexture>();
const loading = new Set<string>();
function texture(id: string): BallTexture | null {
  const t = textures.get(id);
  if (t) return t;
  if (!loading.has(id)) {
    loading.add(id);
    loadBallTexture(id)
      .then((tex) => textures.set(id, tex))
      .catch(() => loading.delete(id));
  }
  return null;
}

function newLogoBall(): void {
  logoBall = pickBall(
    balls.map((b) => b.id),
    Math.random,
    logoBall
  );
  dropStart = null;
}

fetch('assets/bolas/bolas.json')
  .then((r) => r.json())
  .then((list: BallInfo[]) => {
    balls = list;
    if (!logoBall) newLogoBall();
    idx = Math.max(0, balls.findIndex((b) => b.id === chosen));
  })
  .catch(() => {
    ballsFailed = true;
  });

// --- layout -----------------------------------------------------------------------------------------
const SLATE = { color: C.pizarra, light: C.pizarraLuz, dark: C.pizarraOsc };
const carousel = () => {
  const r = Math.round(Math.min(44, (H - 150) * 0.32));
  return { r, cy: Math.round((H - 60) * 0.42) };
};

function buttonsFor(s: Screen): Button[] {
  if (s === 'title') {
    const by = H - 70;
    return [
      { id: 'play', label: 'PLAY', x: W / 2 - 60, y: by, w: 120, h: 44, color: C.rojo, light: C.rojoLuz, dark: C.rojoOsc, tk: 4 },
      { id: 'balls', label: 'BALLS', x: W / 2 - 178, y: by + 8, w: 98, h: 32, color: C.azul, light: C.azulLuz, dark: C.azulOsc, tk: 2 },
      { id: 'record', label: 'RECORD', x: W / 2 + 80, y: by + 8, w: 98, h: 32, color: C.verde, light: C.verdeLuz, dark: C.verdeOsc, tk: 2 },
    ];
  }
  const by = H - 52;
  const back: Button = { id: 'back', label: 'BACK', x: W / 2 - 52, y: by, w: 104, h: 34, ...SLATE, tk: 2 };
  if (s === 'record') return [back];
  const { r, cy } = carousel();
  const current = balls[idx]?.id;
  return [
    { id: 'prev', label: '', icon: 'left', x: W / 2 - r - 64, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
    { id: 'next', label: '', icon: 'right', x: W / 2 + r + 20, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
    { ...back, x: W / 2 - 114 },
    { id: 'select', label: current === chosen ? 'CHOSEN' : 'SELECT', x: W / 2 + 10, y: by, w: 104, h: 34, color: C.verde, light: C.verdeLuz, dark: C.verdeOsc, tk: 2 },
  ];
}

const centerOf = (b: Button) => ({ x: b.x + b.w / 2, y: b.y + b.h / 2 });

function go(to: Screen, from: Button | null): void {
  const next = navigate(nav, to);
  if (next === nav) return;
  nav = next;
  origin = from ? centerOf(from) : { x: W / 2, y: H / 2 };
}

function step(dir: number): void {
  if (!balls.length) return;
  idx = wrapIndex(idx + dir, balls.length);
  carouselStart = now;
}

// --- actions ----------------------------------------------------------------------------------------
function launch(e: MouseEvent, b: Button): void {
  origin = centerOf(b);
  nav = closeAll(nav);
  try {
    // must run inside the click handler: Devvit only accepts a trusted click
    requestExpandedMode(e, 'game');
    away = true;
    awaySince = now;
  } catch (err) {
    // outside Reddit there is no expanded view: just come back
    console.warn('expanded mode unavailable', err);
    setTimeout(comeBack, 900);
  }
}

// back from the game (or a failed launch): fresh records, a new logo ball and the wipe opens again
function comeBack(): void {
  away = false;
  records = readRecords(store);
  chosen = readChosenBall(store) ?? chosen;
  newLogoBall();
  origin = { x: W / 2, y: H / 2 };
  nav = reveal(nav, 'title');
}
const onReturn = () => {
  if (away && now - awaySince > 1) comeBack();
};
addEventListener('focus', onReturn);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) onReturn();
});

function act(b: Button, e: MouseEvent): void {
  switch (b.id) {
    case 'play':
      launch(e, b);
      break;
    case 'balls':
      idx = Math.max(0, balls.findIndex((x) => x.id === chosen));
      carouselStart = now;
      go('balls', b);
      break;
    case 'record':
      records = readRecords(store);
      go('record', b);
      break;
    case 'back':
      go('title', b);
      break;
    case 'prev':
      step(-1);
      break;
    case 'next':
      step(1);
      break;
    case 'select': {
      const id = balls[idx]?.id;
      if (id) {
        chosen = id;
        saveChosenBall(store, id);
      }
      break;
    }
  }
}

// --- input ------------------------------------------------------------------------------------------
function toLogical(e: { clientX: number; clientY: number }) {
  const r = cv.getBoundingClientRect();
  return { x: ((e.clientX - r.left) * W) / Math.max(1, r.width), y: ((e.clientY - r.top) * H) / Math.max(1, r.height) };
}
cv.addEventListener('pointermove', (e) => Object.assign(pointer, toLogical(e)));
cv.addEventListener('pointerleave', () => Object.assign(pointer, { x: -1, y: -1, down: false }));
cv.addEventListener('pointerdown', (e) => {
  Object.assign(pointer, toLogical(e), { down: true });
  pointer.startX = pointer.x;
});
cv.addEventListener('pointerup', (e) => {
  Object.assign(pointer, toLogical(e), { down: false });
  // swipe on the ball screen
  const dx = pointer.x - pointer.startX;
  if (nav.phase === 'idle' && nav.screen === 'balls' && Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
});
cv.addEventListener('click', (e) => {
  if (nav.phase !== 'idle') return;
  const p = toLogical(e);
  const b = buttonsFor(nav.screen).find((x) => inside(p, x));
  if (b) act(b, e);
});
addEventListener('keydown', (e) => {
  if (nav.phase !== 'idle' || nav.screen === 'title') return;
  if (e.key === 'Escape' || e.key === 'Backspace') go('title', null);
  if (nav.screen !== 'balls') return;
  if (e.key === 'ArrowLeft') step(-1);
  if (e.key === 'ArrowRight') step(1);
  if (e.key === 'Enter') {
    const b = buttonsFor('balls').find((x) => x.id === 'select');
    if (b) act(b, new MouseEvent('click'));
  }
});

function resize(): void {
  ({ w: W, h: H } = logicalSize(innerWidth, innerHeight));
  cv.width = W;
  cv.height = H;
  bg = bricks(W, H, 2);
}
addEventListener('resize', resize);
resize();

// --- screens ----------------------------------------------------------------------------------------
function drawTitle(t: number): void {
  const k = 5;
  const word = 'PINDUNGEON';
  const yLogo = Math.round(H * 0.31);
  glow(g, W / 2 + Math.sin(t * 0.7) * 70, yLogo + 20 + Math.cos(t * 0.5) * 20, 200, 0.12 + 0.03 * Math.sin(t * 5));
  for (const tx of [W / 2 - 160, W / 2 + 160]) {
    glow(g, tx, yLogo + 10, 56, 0.3 + 0.06 * Math.sin(t * 13 + tx));
    torch(g, tx, yLogo + 18, t, 4);
  }
  const r = 3.5 * k;
  const rest = yLogo + 3.5 * k + 1;
  const tex = logoBall ? texture(logoBall) : null;
  if (tex && dropStart === null) dropStart = t; // the drop starts once its texture is ready
  const tau = AT !== null ? Number(AT) : dropStart === null ? 0 : t - dropStart;
  const pose = dropPose(tau, rest + r + 4);
  const wave = Math.min(1, Math.max(0, (tau - 1.15) / 0.5)); // the ball joins the letter wave after settling
  const dip = pose.impact ? Math.round(k * 0.6) : 0; // letters flinch on the first impact
  let x = Math.round(W / 2 - tw(word, k) / 2);
  [...word].forEach((ch, i) => {
    const dy = Math.round(Math.sin(t * 2.2 + i * 0.55) * k * 0.8);
    if (i === 8 && !ballsFailed) {
      if (tex) {
        const cx = x + 2.5 * k;
        drawBall(g, tex, cx, rest + pose.y + r * (1 - pose.sy) + dy * wave, r, pose.spin, pose.sx, pose.sy);
        if (tau > 0.45 && tau < 0.8) {
          // dust puff on the first impact
          const p = (tau - 0.45) / 0.35;
          g.fillStyle = `rgba(234,212,170,${1 - p})`;
          for (const sgn of [-1, 1])
            for (const [vx, vy] of [[1, 0.2], [0.7, 0.6]] as const)
              g.fillRect(Math.round(cx + sgn * (r + p * 14 * vx)), Math.round(rest + r - 4 - p * 10 * vy), 3, 3);
        }
      }
    } else glyph(g, ch, x, yLogo + dy + dip, k);
    x += 6 * k;
  });
  centered(g, 'DAILY', W / 2, yLogo + 50, 3, C.crema);
  const ball = balls.find((b) => b.id === chosen);
  if (ball) centered(g, `YOUR BALL: ${fontSafe(ball.nombre)}`, W / 2, yLogo + 80, 1, C.gris);
  // "press start" blink above the buttons, like an arcade attract screen
  if (Math.floor(t * 1.6) % 2) centered(g, 'TAP PLAY', W / 2, H - 88, 1, C.oro1);
  const who = fontSafe(context?.username ?? '').slice(0, 20);
  if (who) text(g, `HEY ${who}`, 6, 6, 1, C.crema);
  if (records.best > 0) {
    const best = `BEST ${conComas(records.best)}`;
    text(g, best, W - 6 - tw(best, 1), 6, 1, C.crema);
  }
}

function drawBalls(t: number): void {
  centered(g, 'CHOOSE YOUR BALL', W / 2, 16, 2, C.crema);
  const cur = balls[idx];
  if (!cur) {
    centered(g, ballsFailed ? 'BALLS UNAVAILABLE' : 'LOADING...', W / 2, H / 2 - 7, 2, C.gris);
    return;
  }
  const { r, cy } = carousel();
  // neighbors load ahead so arrows feel instant
  for (const d of [-1, 1]) {
    const n = balls[wrapIndex(idx + d, balls.length)];
    if (n) texture(n.id);
  }
  glow(g, W / 2, cy, r * 2.2, 0.18);
  const tex = texture(cur.id);
  if (tex) {
    const pose = dropPose(t - carouselStart, 34);
    drawBall(g, tex, W / 2, cy + pose.y + r * (1 - pose.sy), r, pose.spin, pose.sx, pose.sy);
  }
  const name = fontSafe(cur.nombre);
  const k = tw(name, 2) <= W - 24 ? 2 : 1;
  centered(g, name, W / 2, cy + r + 14, k, cur.id === chosen ? C.oro1 : C.crema);
  centered(g, `${idx + 1}/${balls.length}`, W / 2, cy + r + 36, 1, C.gris);
}

function drawRecord(): void {
  centered(g, 'YOUR RECORD', W / 2, 16, 2, C.crema);
  if (records.games === 0) {
    centered(g, 'NO GAMES YET', W / 2, Math.round(H * 0.36), 2, C.crema);
    centered(g, 'PLAY ONE TO SET YOUR BEST', W / 2, Math.round(H * 0.36) + 24, 1, C.gris);
    return;
  }
  const top = Math.round(H * 0.2);
  centered(g, 'BEST', W / 2, top, 2, C.gris);
  const best = conComas(records.best);
  const k = Math.max(2, Math.min(5, Math.floor((W - 40) / (6 * best.length))));
  let x = Math.round(W / 2 - tw(best, k) / 2);
  for (const ch of best) {
    glyph(g, ch, x, top + 24, k);
    x += 6 * k;
  }
  centered(g, `LAST GAME ${conComas(records.last)}`, W / 2, H - 122, 2, C.crema);
  centered(g, `GAMES PLAYED ${records.games}`, W / 2, H - 98, 2, C.crema);
}

// --- loop -------------------------------------------------------------------------------------------
let last = performance.now() / 1000;
function frame(ms: number): void {
  now = AT !== null ? Number(AT) : ms / 1000;
  const dt = Math.min(0.1, Math.max(0, now - last));
  last = now;
  const before = nav.screen;
  nav = stepNav(nav, dt);
  if (nav.screen !== before && nav.screen === 'title') newLogoBall();
  g.drawImage(bg, 0, 0);
  if (nav.screen === 'title') drawTitle(now);
  else if (nav.screen === 'balls') drawBalls(now);
  else drawRecord();
  const idle = nav.phase === 'idle';
  for (const b of buttonsFor(nav.screen)) {
    const over = idle && inside(pointer, b);
    button(g, b, over, over && pointer.down);
  }
  drawWipe(g, W, H, coverage(nav), origin.x, origin.y, nav.phase === 'opening');
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
