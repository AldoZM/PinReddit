// Start menu shown in the Reddit feed (inline view). Pixel-art canvas, no three.js: the PINDUNGEON
// logo whose "O" is a random game ball that drops in and rolls, plus the BALLS and RECORD screens.
// Every screen change goes through a diamond wipe; PLAY covers the card and opens the game.
import { context, requestExpandedMode } from '@devvit/web/client';
import { withCommas } from './pinball/scoreboard.js';
import { C, aadvance, acentered, aheight, atext, awidth, bricks, button, drawBall, drawWipe, glow, glyph, inside, liveBall, liveOpts, loadArcadeFont, loadBallTextures, stepLive, torch, type BallInfo, type Button, type LiveBall } from './menu/draw';
import { dropPose, logicalSize, pickBall, wrapIndex } from './menu/motion';
import { closeAll, coverage, createNav, navigate, reveal, stepNav, type Nav, type Screen } from './menu/nav';
import { DEFAULT_BALL, browserStore, dailyKey, readChosenBall, readRecords, readShared, readTableBest, saveChosenBall, saveShared } from './menu/records';
import { savePlayChoice } from './menu/play';
import { TABLES, TABLE_NAMES, isTable, tableOfDay, type TableId } from '../shared/tables';
import { canShare, readResponse, scoreComment, shareMessage, stateFrom, type ShareState } from './menu/share';
import type { BallTexture } from './menu/ballShade';
import { createMusicPlayer } from './audio/music';
import { createSfx } from './pinball/audio';
import { UI_GAIN, isUiSound, uiSound, type UiState } from './menu/uiSound';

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
// who is playing and on which post (both missing outside Reddit or for a logged-out viewer)
const USER = context?.username ?? null;
const POST = context?.postId ?? null;
// today's daily best lives under this post (or today's UTC date outside Reddit)
const DAY_KEY = dailyKey(POST, Date.now());
// the table of this post (saved when the post was made), or the table of the day
function postTable(): TableId | null {
  try {
    const data: unknown = context?.postData;
    const t: unknown = typeof data === 'object' && data !== null ? Reflect.get(data, 'table') : null;
    return isTable(t) ? t : null;
  } catch {
    return null;
  }
}
const DAILY_TABLE: TableId = postTable() ?? tableOfDay(Date.now());

void loadArcadeFont();
const store = browserStore();
const music = createMusicPlayer('main_theme');
// button sounds: only the ui_* files of the sound pack
const sfx = createSfx(isUiSound);
function ui(id: string, state: UiState = {}): void {
  const s = uiSound(id, state);
  if (s) sfx.play(s, 1, 0, UI_GAIN);
}
let W = 400;
let H = 320;
let bg = bricks(W, H, 2);
let balls: BallInfo[] = [];
let ballsFailed = false;
let records = readRecords(store, DAY_KEY);
let shared = POST ? readShared(store, POST) : 0;
let shareState: ShareState = 'confirm';
let sharedAt: number | null = null;
let chosen = readChosenBall(store) ?? DEFAULT_BALL;
let logoBall: string | null = params.get('ball');
let dropStart: number | null = null;
let idx = 0;
let carouselStart = 0;
let tableIdx = Math.max(0, TABLES.indexOf(DAILY_TABLE)); // free-play carousel
let now = 0;
let frameDt = 0;
// each ball on screen keeps its own animation and liquid
let logoLive: LiveBall | null = null;
let carouselLive: LiveBall | null = null;
let away = false;
let awaySince = 0;
// start covered and uncover from the middle, so the card opens with the same wipe
let nav: Nav = AT !== null ? createNav(START) : reveal({ screen: START, target: null, phase: 'covered', p: 1 }, START);
let origin = { x: W / 2, y: H / 2 };
const pointer = { x: -1, y: -1, down: false, startX: 0 };

// the live state of a ball on screen, made again when the ball changes
function live(cur: LiveBall | null, id: string): LiveBall | null {
  if (cur?.id === id) return cur;
  const info = balls.find((b) => b.id === id);
  return info ? liveBall(info) : null;
}

// --- ball textures, loaded on demand ---------------------------------------------------------------
type Loaded = { tex: BallTexture; glow: BallTexture | null };
const textures = new Map<string, Loaded>();
const loading = new Set<string>();
function texture(id: string): Loaded | null {
  const t = textures.get(id);
  if (t) return t;
  const info = balls.find((b) => b.id === id);
  if (info && !loading.has(id)) {
    loading.add(id);
    loadBallTextures(info)
      .then((l) => textures.set(id, l))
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
  logoLive = null;
}

fetch('assets/balls/balls.json')
  .then((r) => r.json())
  .then((list: BallInfo[]) => {
    balls = list;
    // a ball saved before it left the game: show the default as chosen (nothing is saved until SELECT)
    if (!balls.some((b) => b.id === chosen)) chosen = balls.find((b) => b.id === DEFAULT_BALL)?.id ?? balls[0]?.id ?? chosen;
    if (!logoBall) newLogoBall();
    idx = Math.max(0, balls.findIndex((b) => b.id === chosen));
  })
  .catch(() => {
    ballsFailed = true;
  });

// table thumbnails (36 x 64, tools/thumbnails.py); a missing one draws as a dark box
const thumbs = new Map<TableId, HTMLImageElement>();
for (const t of TABLES) {
  const img = new Image();
  img.onload = () => thumbs.set(t, img);
  img.src = `assets/tables/${t}.png`;
}
function drawThumb(t: TableId, x: number, y: number, k: number): void {
  const w = 36 * k;
  const h = 64 * k;
  g.fillStyle = C.outline;
  g.fillRect(x - 2, y - 2, w + 4, h + 4);
  const img = thumbs.get(t);
  if (img) {
    g.imageSmoothingEnabled = false;
    g.drawImage(img, x, y, w, h);
  } else {
    g.fillStyle = C.seam;
    g.fillRect(x, y, w, h);
  }
}

// --- layout -----------------------------------------------------------------------------------------
const SLATE = { color: C.board, light: C.boardLight, dark: C.boardDark };
const carousel = () => {
  const r = Math.round(Math.min(44, (H - 150) * 0.32));
  return { r, cy: Math.round((H - 60) * 0.42) };
};

function buttonsFor(s: Screen): Button[] {
  if (s === 'title') {
    const by = H - 70;
    const muted = music.isMuted();
    return [
      {
        id: 'music',
        label: muted ? 'MUTE' : 'BGM',
        x: W - 62,
        y: 22,
        w: 56,
        h: 22,
        ...(muted ? SLATE : { color: C.green, light: C.greenLight, dark: C.greenDark }),
        tk: 1,
      },
      { id: 'play', label: 'PLAY', x: W / 2 - 60, y: by, w: 120, h: 44, color: C.red, light: C.redLight, dark: C.redDark, tk: 2 },
      { id: 'balls', label: 'BALLS', x: W / 2 - 178, y: by + 8, w: 98, h: 32, color: C.blue, light: C.blueLight, dark: C.blueDark, tk: 1 },
      { id: 'record', label: 'RECORD', x: W / 2 + 80, y: by + 8, w: 98, h: 32, color: C.green, light: C.greenLight, dark: C.greenDark, tk: 1 },
    ];
  }
  const by = H - 52;
  const back: Button = { id: 'back', label: 'BACK', x: W / 2 - 52, y: by, w: 104, h: 34, ...SLATE, tk: 1 };
  if (s === 'play') {
    const cy = 118 + 64; // middle of the free-play thumbnail
    return [
      { id: 'daily', label: '', x: 16, y: 22, w: W - 32, h: 76, color: C.red, light: C.redLight, dark: C.redDark, tk: 2 },
      { id: 'tprev', label: '', icon: 'left', x: W / 2 - 170, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
      { id: 'tnext', label: '', icon: 'right', x: W / 2 + 126, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
      { ...back, x: W / 2 - 130, w: 96 },
      { id: 'go', label: 'GO', x: W / 2 + 34, y: by, w: 96, h: 34, color: C.green, light: C.greenLight, dark: C.greenDark, tk: 1 },
    ];
  }
  if (s === 'record') {
    if (!canShare(records.best, shared, USER, POST)) return [back];
    const done = records.best <= shared;
    return [
      { ...back, x: W / 2 - 130, w: 96 },
      { id: 'share', label: done ? 'SHARED' : 'SHARE MY BEST', x: W / 2 - 26, y: by, w: 156, h: 34, ...(done ? SLATE : { color: C.blue, light: C.blueLight, dark: C.blueDark }), tk: 1 },
    ];
  }
  if (s === 'share') {
    if (shareState === 'confirm')
      return [
        { id: 'cancel', label: 'CANCEL', x: W / 2 - 130, y: by, w: 96, h: 34, ...SLATE, tk: 1 },
        { id: 'post', label: 'POST AS ME', x: W / 2 - 26, y: by, w: 156, h: 34, color: C.green, light: C.greenLight, dark: C.greenDark, tk: 1 },
      ];
    // while posting and right after, no buttons; on a failure only BACK
    return shareState === 'sending' || shareState === 'done' ? [] : [back];
  }
  const { r, cy } = carousel();
  const current = balls[idx]?.id;
  return [
    { id: 'prev', label: '', icon: 'left', x: W / 2 - r - 64, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
    { id: 'next', label: '', icon: 'right', x: W / 2 + r + 20, y: cy - 22, w: 44, h: 44, ...SLATE, tk: 2 },
    { ...back, x: W / 2 - 154, w: 96 },
    { id: 'random', label: 'RANDOM', x: W / 2 - 48, y: by, w: 96, h: 34, color: C.blue, light: C.blueLight, dark: C.blueDark, tk: 1 },
    { id: 'select', label: current === chosen ? 'CHOSEN' : 'SELECT', x: W / 2 + 58, y: by, w: 96, h: 34, color: C.green, light: C.greenLight, dark: C.greenDark, tk: 1 },
  ];
}

const centerOf = (b: Button) => ({ x: b.x + b.w / 2, y: b.y + b.h / 2 });

function go(to: Screen, from: Button | null): void {
  const next = navigate(nav, to);
  if (next === nav) return;
  nav = next;
  origin = from ? centerOf(from) : { x: W / 2, y: H / 2 };
}

// RANDOM: a ball other than yours drops into the carousel and becomes your ball
function randomBall(): void {
  const id = pickBall(
    balls.map((b) => b.id),
    Math.random,
    chosen
  );
  const i = balls.findIndex((b) => b.id === id);
  if (!id || i < 0) return;
  idx = i;
  carouselStart = now;
  chosen = id;
  saveChosenBall(store, id);
}

// POST AS ME: one request at a time; the button is gone while it is in flight
function postBest(): void {
  if (shareState !== 'confirm') return;
  shareState = 'sending';
  const score = records.best;
  fetch('/api/share-score', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ score }) })
    .then((r) => r.json())
    .then((x: unknown) => readResponse(x))
    .catch(() => null)
    .then((res) => {
      shareState = stateFrom(res);
      // posted now, or the server already has this score from another device: either way it is shared
      if (shareState === 'done' || shareState === 'already') {
        shared = score;
        if (POST) saveShared(store, POST, score);
      }
      if (shareState === 'done') sharedAt = now;
    })
    .catch(() => {
      shareState = 'error';
    });
}

function step(dir: number): void {
  if (!balls.length) return;
  idx = wrapIndex(idx + dir, balls.length);
  carouselStart = now;
}
function stepTable(dir: number): void {
  tableIdx = wrapIndex(tableIdx + dir, TABLES.length);
}

// --- actions ----------------------------------------------------------------------------------------
function launch(e: MouseEvent, b: Button): void {
  origin = centerOf(b);
  nav = closeAll(nav);
  music.pause();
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
  records = readRecords(store, DAY_KEY);
  chosen = readChosenBall(store) ?? chosen;
  newLogoBall();
  origin = { x: W / 2, y: H / 2 };
  nav = reveal(nav, 'title');
  music.resume();
}
const onReturn = () => {
  if (away && now - awaySince > 1) comeBack();
};
addEventListener('focus', onReturn);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) onReturn();
});

function act(b: Button, e: MouseEvent): void {
  if (b.id !== 'music') ui(b.id, { canShare: records.best > shared });
  switch (b.id) {
    case 'music':
      music.toggleMute();
      ui('music', { musicOn: !music.isMuted() });
      break;
    case 'play':
      records = readRecords(store, DAY_KEY);
      tableIdx = Math.max(0, TABLES.indexOf(DAILY_TABLE));
      go('play', b);
      break;
    case 'daily':
      savePlayChoice(store, { mode: 'daily' });
      launch(e, b);
      break;
    case 'go': {
      const t = TABLES[tableIdx];
      if (t) {
        savePlayChoice(store, { mode: 'free', table: t });
        launch(e, b);
      }
      break;
    }
    case 'tprev':
      stepTable(-1);
      break;
    case 'tnext':
      stepTable(1);
      break;
    case 'balls':
      idx = Math.max(0, balls.findIndex((x) => x.id === chosen));
      carouselStart = now;
      go('balls', b);
      break;
    case 'record':
      records = readRecords(store, DAY_KEY);
      shared = POST ? readShared(store, POST) : 0;
      go('record', b);
      break;
    case 'back':
      go(nav.screen === 'share' ? 'record' : 'title', b);
      break;
    case 'share':
      if (records.best > shared) {
        shareState = 'confirm';
        go('share', b);
      }
      break;
    case 'cancel':
      go('record', b);
      break;
    case 'post':
      postBest();
      break;
    case 'prev':
      step(-1);
      break;
    case 'next':
      step(1);
      break;
    case 'random':
      randomBall();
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
  if (nav.phase === 'idle' && nav.screen === 'balls' && Math.abs(dx) > 40) {
    step(dx < 0 ? 1 : -1);
    ui('next');
  } else if (nav.phase === 'idle' && nav.screen === 'play' && pointer.y > 100 && Math.abs(dx) > 40) {
    stepTable(dx < 0 ? 1 : -1);
    ui('tnext');
  }
});
cv.addEventListener('click', (e) => {
  if (nav.phase !== 'idle') return;
  const p = toLogical(e);
  const b = buttonsFor(nav.screen).find((x) => inside(p, x));
  if (b) act(b, e);
});
addEventListener('keydown', (e) => {
  if (e.code === 'KeyN' && !e.repeat) {
    music.toggleMute();
    ui('music', { musicOn: !music.isMuted() });
    return;
  }
  if (nav.phase !== 'idle' || nav.screen === 'title') return;
  if (e.key === 'Escape' || e.key === 'Backspace') {
    if (nav.screen !== 'share') {
      go('title', null);
      ui('back');
    } else if (shareState !== 'sending' && shareState !== 'done') {
      go('record', null);
      ui('back');
    }
  }
  const arrow = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
  if (nav.screen === 'play') {
    if (arrow) {
      stepTable(arrow);
      ui('tnext');
    }
    return;
  }
  if (nav.screen !== 'balls') return;
  if (arrow) {
    step(arrow);
    ui('next');
  }
  if (e.key === 'r' || e.key === 'R') {
    randomBall();
    ui('random');
  }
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
  const k = 3;
  const word = 'PINDUNGEON';
  const yLogo = Math.round(H * 0.2);
  glow(g, W / 2 + Math.sin(t * 0.7) * 70, yLogo + 24 + Math.cos(t * 0.5) * 20, 200, 0.12 + 0.03 * Math.sin(t * 5));
  for (const tx of [W / 2 - 160, W / 2 + 160]) {
    glow(g, tx, yLogo + 14, 56, 0.3 + 0.06 * Math.sin(t * 13 + tx));
    torch(g, tx, yLogo + 22, t, 4);
  }
  const r = Math.round(4.5 * k);
  const rest = yLogo + Math.round(aheight(k) / 2);
  const tex = logoBall ? texture(logoBall) : null;
  if (tex && dropStart === null) dropStart = t; // the drop starts once its texture is ready
  const tau = AT !== null ? Number(AT) : dropStart === null ? 0 : t - dropStart;
  const pose = dropPose(tau, rest + r + 4);
  const wave = Math.min(1, Math.max(0, (tau - 1.15) / 0.5)); // the ball joins the letter wave after settling
  const dip = pose.impact ? Math.round(k * 0.6) : 0; // letters flinch on the first impact
  let x = Math.round(W / 2 - awidth(word, k) / 2);
  [...word].forEach((ch, i) => {
    const dy = Math.round(Math.sin(t * 2.2 + i * 0.55) * k * 0.8);
    if (i === 8 && !ballsFailed) {
      if (tex) {
        // center of the O box (the advance leaves out the 2 px of outline and shadow)
        const cx = x + Math.round(aadvance(ch, k) / 2 + k);
        const by = rest + pose.y + r * (1 - pose.sy) + dy * wave;
        const info = balls.find((b) => b.id === logoBall);
        if (logoBall) logoLive = live(logoLive, logoBall);
        if (logoLive) stepLive(logoLive, by, r, pose.impact, frameDt);
        const opts = info ? liveOpts(info, logoLive, tex.glow, t) : { glow: tex.glow };
        drawBall(g, tex.tex, cx, by, r, pose.spin, pose.sx, pose.sy, opts);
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
    x += aadvance(ch, k);
  });
  acentered(g, 'DAILY', W / 2, yLogo + aheight(k) + 4, 2, 'arcade', C.cream);
  const ball = balls.find((b) => b.id === chosen);
  if (ball) acentered(g, `YOUR BALL: ${ball.nombre.toUpperCase()}`, W / 2, yLogo + aheight(k) + 40, 1, 'arcade', C.gray);
  // "press start" blink above the buttons, like an arcade attract screen
  if (Math.floor(t * 1.6) % 2) acentered(g, 'TAP PLAY', W / 2, H - 92, 1, 'arcade', C.gold1);
  const who = (context?.username ?? '').toUpperCase().slice(0, 20);
  if (who) atext(g, `HEY ${who}`, 6, 4, 1, 'arcade', C.cream);
  if (records.best > 0) {
    const best = `TODAY'S BEST ${withCommas(records.best)}`;
    atext(g, best, W - 6 - awidth(best, 1), 4, 1, 'arcade', C.cream);
  }
}

function drawBalls(t: number): void {
  acentered(g, 'CHOOSE YOUR BALL', W / 2, 8, 2, 'title');
  const cur = balls[idx];
  if (!cur) {
    acentered(g, ballsFailed ? 'BALLS UNAVAILABLE' : 'LOADING...', W / 2, H / 2 - 8, 1, 'arcade', C.gray);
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
    const by = cy + pose.y + r * (1 - pose.sy);
    carouselLive = live(carouselLive, cur.id);
    if (carouselLive) stepLive(carouselLive, by, r, pose.impact, frameDt);
    drawBall(g, tex.tex, W / 2, by, r, pose.spin, pose.sx, pose.sy, liveOpts(cur, carouselLive, tex.glow, t));
  }
  acentered(g, cur.nombre.toUpperCase(), W / 2, cy + r + 10, 1, 'arcade', cur.id === chosen ? C.gold1 : C.cream);
  acentered(g, `${idx + 1}/${balls.length}`, W / 2, cy + r + 28, 1, 'arcade', C.gray);
}

function drawRecord(): void {
  acentered(g, 'YOUR RECORD', W / 2, 8, 2, 'title');
  if (records.games === 0) {
    acentered(g, 'NO GAMES YET', W / 2, Math.round(H * 0.36), 1, 'arcade', C.cream);
    acentered(g, 'PLAY ONE TO SET YOUR BEST', W / 2, Math.round(H * 0.36) + 22, 1, 'arcade', C.gray);
    return;
  }
  const top = Math.round(H * 0.2);
  acentered(g, `TODAY'S BEST · ${TABLE_NAMES[DAILY_TABLE]}`, W / 2, top, 1, 'arcade', C.gray);
  const best = withCommas(records.best);
  const k = Math.max(1, Math.min(4, Math.floor((W - 40) / Math.max(1, awidth(best, 1)))));
  acentered(g, best, W / 2, top + 20, k, 'title');
  acentered(g, `LAST GAME ${withCommas(records.last)}`, W / 2, H - 118, 1, 'arcade', C.cream);
  acentered(g, `GAMES PLAYED ${records.games}`, W / 2, H - 96, 1, 'arcade', C.cream);
}

// PLAY: the daily table (drawn over its button, see drawPlayOver) and the free-play carousel
function drawPlay(): void {
  if (USER) atext(g, `u/${USER}`, 6, 4, 1, 'arcade', C.gray);
  atext(g, 'FREE PLAY', 18, 102, 1, 'arcade', C.gold1);
  const t = TABLES[tableIdx] ?? DAILY_TABLE;
  drawThumb(t, W / 2 - 110, 118, 2);
  atext(g, TABLE_NAMES[t], W / 2 - 24, 150, 1, 'arcade', C.white);
  const best = readTableBest(store, t);
  atext(g, best > 0 ? `BEST ${withCommas(best)}` : 'NO SCORE YET', W / 2 - 24, 176, 1, 'arcade', C.cream);
}

// on top of the red DAILY button, after the buttons are drawn
function drawPlayOver(): void {
  drawThumb(DAILY_TABLE, 28, 28, 1);
  atext(g, `TODAY: ${TABLE_NAMES[DAILY_TABLE]}`, 76, 38, 1, 'arcade', C.white);
  const today = records.best > 0 ? `TODAY'S BEST ${withCommas(records.best)}` : "PLAY TO SET TODAY'S BEST";
  atext(g, today, 76, 64, 1, 'arcade', C.cream);
}

function drawShare(): void {
  acentered(g, 'SHARE YOUR BEST', W / 2, 8, 2, 'title');
  acentered(g, `u/${USER ?? ''} WILL REPLY:`, W / 2, 54, 1, 'arcade', C.gray);
  // the exact comment, in a box like a Reddit reply
  const line = scoreComment(records.best);
  const bw = Math.min(W - 24, awidth(line, 1) + 24);
  const bx = Math.round(W / 2 - bw / 2);
  g.fillStyle = C.outline;
  g.fillRect(bx - 2, 74, bw + 4, 38);
  g.fillStyle = C.seam;
  g.fillRect(bx, 76, bw, 34);
  acentered(g, line, W / 2, 85, 1, 'arcade', C.white);
  acentered(g, 'UNDER THE PINNED COMMENT OF THIS POST.', W / 2, 126, 1, 'arcade', C.cream);
  acentered(g, 'EVERYONE WILL SEE YOUR USERNAME.', W / 2, 146, 1, 'arcade', C.cream);
  const msg = shareMessage(shareState);
  if (msg) acentered(g, msg, W / 2, Math.min(H - 84, 186), 1, 'arcade', shareState === 'done' || shareState === 'sending' ? C.gold1 : C.redLight);
}

// --- loop -------------------------------------------------------------------------------------------
let last = performance.now() / 1000;
function frame(ms: number): void {
  now = AT !== null ? Number(AT) : ms / 1000;
  const dt = Math.min(0.1, Math.max(0, now - last));
  last = now;
  frameDt = dt;
  const before = nav.screen;
  nav = stepNav(nav, dt);
  if (nav.screen !== before && nav.screen === 'title') newLogoBall();
  // after POSTED! the share screen goes back to RECORD on its own
  if (sharedAt !== null && now - sharedAt > 1.2 && nav.phase === 'idle' && nav.screen === 'share') {
    sharedAt = null;
    go('record', null);
  }
  g.drawImage(bg, 0, 0);
  if (nav.screen === 'title') drawTitle(now);
  else if (nav.screen === 'balls') drawBalls(now);
  else if (nav.screen === 'share') drawShare();
  else if (nav.screen === 'play') drawPlay();
  else drawRecord();
  const idle = nav.phase === 'idle';
  for (const b of buttonsFor(nav.screen)) {
    const over = idle && inside(pointer, b);
    button(g, b, over, over && pointer.down);
  }
  if (nav.screen === 'play') drawPlayOver();
  drawWipe(g, W, H, coverage(nav), origin.x, origin.y, nav.phase === 'opening');
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
