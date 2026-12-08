// Crisp 288x512 pixel-art 2D overlay aligned over the playfield (#fx):
// 1) Ball speed / rail / combo-heat trail (fixed 8-sample ring buffer)
// 2) Brief flipper hit smear arc
// 3) Four-tier floating score pop-ups (+10, +100, +250, +2,500, SAVED!)
// 4) Live comic combo bubble whose outline drains as the timer, then a pop and the streak summary
import { LETTER, withCommas } from "./scoreboard.js";
import { LW, LH } from "./render.js";
import {
  BALLOON_CENTER,
  BALLOON_RADII,
  BALLOON_PHASES,
  ensureRange,
  frenzyColor,
  colorsInUse,
  buildNext,
  createBalloonShapes,
  litOnes,
  balloonStyle,
  frenzy,
  rangeIndex,
  redBlink,
  zoomNumber,
} from "./comboBalloon.ts";
import { aadvance, atext, awidth } from "../menu/draw.ts";

const OUTLINE = "#0b0a12";
const RED_SHADOW = "#a22633";
const INK = "#262b44";
const OFF = "#3a4466";
const CREAM = "#ead4aa";
const GOLD = "#fee761";
const AMBER = "#feae34";
const ORANGE = "#f77622";
const MAGENTA = "#ff0044";
const CYAN = "#2ce8f5";
const WHITE = "#ffffff";

const easeOutCubic = (u) => 1 - (1 - u) ** 3;
const txtWidth = (txt, k) => txt.length * 6 * k - k;
const DUR_POP = 0.25; // shards + growing round bubble at the start of the summary
const N_SHARDS = 12;

// body of one bubble shape: 2 px drop shadow, 1 px dark edge and white fill (outline ring drawn per frame)
function balloonBody(shape) {
  const { w, h, fill } = shape;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const c = cv.getContext("2d");
  if (!c) return cv;
  const img = c.createImageData(w, h);
  const full = (x, y) => x >= 0 && y >= 0 && x < w && y < h && fill[y * w + x] === 1;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let color = null;
      if (full(x, y)) color = [255, 255, 255];
      else {
        let edge = full(x - 2, y - 2); // shadow
        for (let dy = -1; dy <= 1 && !edge; dy++) for (let dx = -1; dx <= 1; dx++) if (full(x + dx, y + dy)) edge = true;
        if (edge) color = [24, 20, 37];
      }
      if (!color) continue;
      const i = (y * w + x) * 4;
      img.data[i] = color[0];
      img.data[i + 1] = color[1];
      img.data[i + 2] = color[2];
      img.data[i + 3] = 255;
    }
  }
  c.putImageData(img, 0, 0);
  return cv;
}

// shadow-only pixels of a body (not covered by the dark edge) as [x, y, length] row runs, to recolor them
function balloonShadow(shape) {
  const { w, h, fill } = shape;
  const full = (x, y) => x >= 0 && y >= 0 && x < w && y < h && fill[y * w + x] === 1;
  const shadowOnly = (x, y) => {
    if (!full(x - 2, y - 2)) return false;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (full(x + dx, y + dy)) return false;
    return true;
  };
  const sections = [];
  for (let y = 0; y < h; y++) {
    let x0 = -1;
    for (let x = 0; x <= w; x++) {
      const s = x < w && shadowOnly(x, y);
      if (s && x0 < 0) x0 = x;
      if (!s && x0 >= 0) {
        sections.push(x0, y, x - x0);
        x0 = -1;
      }
    }
  }
  return Int16Array.from(sections);
}

function glyphs(g, text, x0, y0, k, color, yMin = 0, yMax = 7) {
  g.fillStyle = color;
  let x = Math.round(x0);
  const y = Math.round(y0);
  for (const ch of text.toUpperCase()) {
    const gl = LETTER[ch] ?? LETTER[" "];
    for (let r = yMin; r < yMax; r++) {
      const ledRow = gl[r];
      for (let c = 0; c < 5; c++) {
        if (ledRow & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
      }
    }
    x += 6 * k;
  }
}

function textOutline(g, text, cx, y, k, color, shadow = null, colorBelow = null) {
  const w = txtWidth(text, k);
  const x = Math.max(2, Math.min(LW - w - 2, Math.round(cx - w / 2)));
  const yr = Math.round(y);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, 1], [1, 1]]) {
    glyphs(g, text, x + dx, yr + dy, k, OUTLINE);
  }
  if (shadow) glyphs(g, text, x, yr + 1, k, shadow);
  if (colorBelow) {
    glyphs(g, text, x, yr, k, color, 0, 4);
    glyphs(g, text, x, yr, k, colorBelow, 4, 7);
  } else {
    glyphs(g, text, x, yr, k, color);
  }
}

function flashCross(g, x, y, color) {
  const rx = Math.round(x);
  const ry = Math.round(y);
  g.fillStyle = color;
  g.fillRect(rx - 2, ry, 5, 1);
  g.fillRect(rx, ry - 2, 1, 5);
}

export function createOverlay2d(canvas) {
  canvas.width = LW;
  canvas.height = LH;
  const g = canvas.getContext("2d");

  // fixed 8-sample ring buffer for the pixel ball trail (zero per-frame allocations)
  const MAX_TRAIL = 8;
  const trail = Array.from({ length: MAX_TRAIL }, () => ({ x: 0, y: 0, color: null, life: 0 }));
  let trailIdx = 0;
  let trailAcc = 0;

  // fixed 2-slot flipper smear pool
  const arcs = [
    { x: 0, y: 0, rightSide: false, t: 1 },
    { x: 0, y: 0, rightSide: false, t: 1 },
  ];
  let arcIdx = 0;

  // comic bubble shapes ([rank][phase] at normal, inflated and deflated size) and their bodies:
  // ranks below frenzy now, the rest one size per frame early in the game (or right away when needed)
  const shapes = createBalloonShapes();
  const bodies = new Map();
  const shadows = new Map();
  const prepareBody = (f) => {
    if (bodies.has(f)) return;
    bodies.set(f, balloonBody(f));
    shadows.set(f, balloonShadow(f));
  };
  const prepareRange = (i) => {
    for (const version of [shapes.normal, shapes.inflated, shapes.deflated]) for (const f of version[i]) prepareBody(f);
  };
  shapes.normal.forEach((_, i) => prepareRange(i));
  let toBuild = true;
  const cornerCos = new Float32Array(N_SHARDS);
  const cornerSin = new Float32Array(N_SHARDS);
  for (let i = 0; i < N_SHARDS; i++) {
    cornerCos[i] = Math.cos((i * Math.PI) / 6);
    cornerSin[i] = Math.sin((i * Math.PI) / 6);
  }

  return {
    registerBall(sx, sy, modo, speed, level, dt) {
      for (const p of trail) p.life = Math.max(0, p.life - dt);
      trailAcc += dt;
      if (trailAcc < 0.016) return;
      trailAcc = 0;

      const onWire = modo === "wire" || modo === "portal";
      let color = null;
      if (onWire) color = CYAN;
      else if (level === "fever") color = trailIdx % 2 === 0 ? CYAN : MAGENTA;
      else if (level === "hot") color = trailIdx % 2 === 0 ? ORANGE : GOLD;
      else if (speed > 1000) color = GOLD;

      if (!color) return;
      const slot = trail[trailIdx];
      trailIdx = (trailIdx + 1) % MAX_TRAIL;
      slot.x = sx;
      slot.y = sy;
      slot.color = color;
      slot.life = onWire ? 0.18 : 0.14;
    },

    flipperFlash(sx, sy, rightSide) {
      const a = arcs[arcIdx];
      arcIdx = (arcIdx + 1) % arcs.length;
      a.x = sx;
      a.y = sy;
      a.rightSide = rightSide;
      a.t = 0;
    },

    drawFrame(state, nowValue, dt) {
      g.clearRect(0, 0, LW, LH);
      if (toBuild) {
        const doneOnes = buildNext(shapes);
        if (!doneOnes) toBuild = false;
        else for (const f of doneOnes) prepareBody(f);
      }

      // 1) pixel ball trail
      for (let i = 0; i < MAX_TRAIL; i++) {
        const p = trail[i];
        if (p.life <= 0 || !p.color) continue;
        const u = p.life / 0.18;
        const tam = u > 0.7 ? 4 : u > 0.45 ? 3 : u > 0.2 ? 2 : 1;
        const x = Math.round(p.x - tam / 2);
        const y = Math.round(p.y - tam / 2);
        if (tam >= 3) {
          g.fillStyle = OUTLINE;
          g.fillRect(x - 1, y - 1, tam + 2, tam + 2);
        }
        g.fillStyle = p.color;
        g.fillRect(x, y, tam, tam);
      }

      // 2) brief flipper impact smear
      for (const a of arcs) {
        if (a.t >= 0.09) continue;
        a.t += dt;
        const dir = a.rightSide ? -1 : 1;
        const x = Math.round(a.x);
        const y = Math.round(a.y);
        g.fillStyle = a.t < 0.04 ? WHITE : CREAM;
        g.fillRect(x - 2, y - 3, 4, 2);
        g.fillRect(x + dir * 3, y - 6, 3, 2);
        g.fillRect(x - dir * 4, y - 1, 2, 2);
      }

      // 3) floating score pop-ups (4 tiers)
      for (const p of state.popups) {
        const u = Math.min(1, p.t / p.dur);
        const rises = p.tier === 0 ? 10 : p.tier === 1 ? 18 : p.tier === 2 ? 22 : 28;
        const y = p.sy - rises * easeOutCubic(u);

        // blink out on last 0.15 s for tiers 1..3
        if (p.tier >= 1 && p.dur - p.t < 0.15 && Math.floor(p.t * 28) % 2 === 1) continue;

        if (p.tier === 0) {
          textOutline(g, p.text, p.sx, y, 1, CREAM);
        } else if (p.tier === 1) {
          textOutline(g, p.text, p.sx, y, 1, GOLD, RED_SHADOW);
        } else if (p.tier === 2) {
          const k = p.t < 0.11 ? 2 : 1;
          textOutline(g, p.text, p.sx, y - (k === 2 ? 3 : 0), k, AMBER, null, ORANGE);
        } else {
          const cycle = [CYAN, GOLD, WHITE][Math.floor(nowValue / 70) % 3];
          textOutline(g, p.text, p.sx, y - 4, 2, cycle, RED_SHADOW);
          if (p.sub) textOutline(g, p.sub, p.sx, y + 12, 1, WHITE);
          const half = txtWidth(p.text, 2) / 2 + 5;
          if (Math.floor(nowValue / 80) % 2 === 0) {
            flashCross(g, p.sx - half, y, WHITE);
            flashCross(g, p.sx + half, y + 8, CYAN);
          }
        }
      }

      // 4) live comic combo bubble (top-left of playfield) or the pop + streak summary
      if (state.combo >= 2) {
        // frenzy (0..1 from 13 hits): faster spin, breathing, running stripes, sparks, jittery word
        const f = frenzy(state.combo);
        const phase = Math.floor((nowValue * (1 + 4 * f)) / 120) % BALLOON_PHASES;
        // breathing: radii +-5 % around the normal size, deeper with frenzy
        const breath = Math.sin(nowValue * 0.038) * f;
        const size = breath > 0.25 ? shapes.inflated : breath < -0.25 ? shapes.deflated : shapes.normal;
        const range = rangeIndex(state.combo);
        if (ensureRange(shapes, range)) prepareRange(range); // fallback: not built yet
        const shape = size[range][phase];
        const style = balloonStyle(state.combo, state.comboTimer, nowValue);
        // many colors from 23 hits: palette colors in use (0 below)
        const nc = colorsInUse(state.combo);
        const blink = redBlink(state.comboTimer, nowValue);
        const pulse = state.comboPulse > 0;
        // per-hit 1 px tug alternates on a 33 ms clock, not per frame
        const tug = pulse ? (Math.floor(nowValue / 33) % 2 ? 1 : -1) : 0;
        const sx = Math.round(Math.sin(nowValue * 0.053) * style.shake) + tug;
        const sy = Math.round(Math.cos(nowValue * 0.041) * style.shake);
        const bx = shape.ox + sx;
        const by = shape.oy + sy;
        g.drawImage(bodies.get(shape), bx, by);
        if (nc >= 6) {
          // the 2 px drop shadow cycles through the palette
          const sections = shadows.get(shape);
          g.fillStyle = frenzyColor(state.combo, Math.floor(nowValue * 0.012));
          for (let i = 0; i < sections.length; i += 3) g.fillRect(bx + sections[i], by + sections[i + 1], sections[i + 2], 1);
        }

        // outline meter: lit pixels clockwise from 12 o'clock, the spent rest dark;
        // with frenzy 1 of 3 bands (60 per turn, as in the mockup) runs white, or yellow on white
        const lit = litOnes(shape.n, state.comboTimer);
        const ring = shape.ring;
        const stripes = f > 0 && !blink;
        const runs = nowValue * 0.006 * (1 + 3 * f);
        const stripe = 60 / shape.n; // ring index -> band (the ring is sorted by angle)
        if (nc > 0 && !blink) {
          // running palette bands with a white flash every 7th of 60 bands; fillStyle once per same-color run
          const stripeList = (8 + 2 * nc) / shape.n;
          const chaseColor = nowValue * 0.004 * (1 + 3 * f);
          const chaseFlash = nowValue * 0.009 * (1 + 3 * f);
          let current = -1;
          for (let i = 0; i < lit; i++) {
            const d = Math.floor(i * stripe - chaseFlash) % 7;
            const key = d === 0 ? nc : (((Math.floor(i * stripeList - chaseColor) % nc) + nc) % nc);
            if (key !== current) {
              g.fillStyle = key === nc ? WHITE : frenzyColor(state.combo, key);
              current = key;
            }
            g.fillRect(bx + ring[i * 2], by + ring[i * 2 + 1], 1, 1);
          }
        } else {
          g.fillStyle = style.outline;
          for (let i = 0; i < lit; i++) {
            if (stripes && Math.floor(i * stripe - runs) % 3 === 0) continue;
            g.fillRect(bx + ring[i * 2], by + ring[i * 2 + 1], 1, 1);
          }
        }
        if (stripes && nc === 0) {
          g.fillStyle = style.outline === WHITE ? GOLD : WHITE;
          for (let i = 0; i < lit; i++) {
            if (Math.floor(i * stripe - runs) % 3 === 0) g.fillRect(bx + ring[i * 2], by + ring[i * 2 + 1], 1, 1);
          }
        }
        g.fillStyle = OFF;
        for (let i = lit; i < shape.n; i++) g.fillRect(bx + ring[i * 2], by + ring[i * 2 + 1], 1, 1);

        // sparks thrown from the draining point, deterministic from the clock
        if (f > 0 && lit > 0) {
          const hx = bx + ring[(lit - 1) * 2];
          const hy = by + ring[(lit - 1) * 2 + 1];
          let rnd = Math.imul(Math.floor(nowValue), 2654435761) >>> 0;
          // from 23 hits: one more spark per palette color, each of a palette color
          const sparks = nc > 0 ? 2 + Math.floor(6 * f) + nc : 2 + Math.round(6 * f);
          for (let s = 0; s < sparks; s++) {
            rnd = (Math.imul(rnd, 1103515245) + 12345) & 0x7fffffff;
            g.fillStyle = nc > 0 ? frenzyColor(state.combo, rnd >> 3) : s % 2 ? GOLD : WHITE;
            g.fillRect(hx + (rnd % 9) - 4, hy + ((rnd >> 8) % 9) - 6, 1, 1);
          }
        }

        // number bounces to zoom 4 on the beat, HIT beside it, rank word below
        // (atext draws strip row 0 at y, the mockup row 1, hence the -k)
        const cx = BALLOON_CENTER.x + sx;
        const cy = BALLOON_CENTER.y + sy;
        const num = String(state.combo);
        const wHit = awidth("HIT", 1);
        const k = zoomNumber(awidth(num, 1), wHit, state.comboPulse > 0.1);
        const wNum = awidth(num, k);
        const nx = Math.round(cx - (wNum + 3 + wHit) / 2);
        const ny = cy - 7 * k + (k === 4 ? -2 : 2) - (pulse ? 2 : 0) - k;
        if (nc > 0) {
          // each digit in its own palette color, stepping every 100 ms
          let dx = nx;
          let i = Math.floor(nowValue / 100);
          for (const ch of num) {
            atext(g, ch, dx, ny, k, "arcade", frenzyColor(state.combo, i++));
            dx += aadvance(ch, k);
          }
        } else {
          atext(g, num, nx, ny, k, "arcade", style.numeral);
        }
        atext(g, "HIT", nx + wNum + 3, cy - 4, 1, "arcade", INK);
        const word = style.label;
        if (word) {
          let lx = Math.round(cx - awidth(word, 1) / 2);
          if (f > 0) {
            // each letter shakes on its own, up to 2 px
            // from 23 hits each letter also takes its own palette color, stepping every 62.5 ms
            const step = Math.floor(nowValue * 0.016);
            let i = 0;
            for (const ch of word) {
              const jy = Math.round(Math.sin(nowValue * 0.047 + i * 1.7) * 2 * f);
              atext(g, ch, lx, cy + 8 + jy, 1, "arcade", nc > 0 ? frenzyColor(state.combo, i + step) : style.numeral);
              lx += aadvance(ch, 1);
              i++;
            }
          } else {
            atext(g, word, lx, cy + 8, 1, "arcade", style.numeral);
          }
        }
      } else if (state.summary) {
        const r = state.summary;
        const rounded = shapes.normal[0][0];
        const body = bodies.get(rounded);
        const { x: cx, y: cy } = BALLOON_CENTER;
        g.imageSmoothingEnabled = false;
        if (r.t < DUR_POP) {
          // pop: the round bubble grows from zoom 0.5 to 1 while 12 white shards fly out
          const u = r.t / DUR_POP;
          const z = 0.5 + 0.5 * u;
          const w = Math.round(rounded.w * z);
          const h = Math.round(rounded.h * z);
          const dx = Math.round(cx - (cx - rounded.ox) * z);
          const dy = Math.round(cy - (cy - rounded.oy) * z);
          g.drawImage(body, dx, dy, w, h);
          g.fillStyle = WHITE;
          for (let i = 0; i < N_SHARDS; i++) {
            const x = cx + cornerCos[i] * BALLOON_RADII.x * (0.6 + u);
            const y = cy + cornerSin[i] * BALLOON_RADII.y * (0.6 + u);
            g.fillRect(Math.round(x - 1), Math.round(y - 1), 3, 3);
          }
        } else if (r.dur - r.t > 0.25 || Math.floor(r.t * 20) % 2 === 0) {
          // calm round bubble with the streak total; blinks out on the last 0.25 s
          g.drawImage(body, rounded.ox, rounded.oy);
          const hits = `${r.hits} HIT`;
          const pts = `+${withCommas(r.puntos)}`;
          atext(g, hits, Math.round(cx - awidth(hits, 2) / 2), cy - 20, 2, "arcade", AMBER);
          atext(g, pts, Math.round(cx - awidth(pts, 1) / 2), cy + 5, 1, "arcade", INK);
        }
      }
    },
  };
}
