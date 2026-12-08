// Illustrated board above the score display, like the top glass of a pinball machine: a dungeon
// wall, the PINDUNGEON / DAILY title, two torches, two skulls and bulbs around that react to
// what happens on the table. Placeholder art drawn in code (pixel art, Endesga 32 palette).
//
// It is 128 px wide and 28 to 44 tall, depending on the screen space left (game.js decides).
import { LETTER } from "./scoreboard.js";

const W = 128;
const C = {
  seam: "#181425",
  brick: "#262b44",
  lightBrick: "#3a4466",
  outline: "#0b0a12",
  shadow: "#a22633",
  gold1: "#fee761",
  gold2: "#feae34",
  gold3: "#f77622",
  cream: "#ead4aa",
  red: "#e43b44",
  wood: "#733e39",
  spotOff: "#3e2731",
  spotOn: "#fee761",
  white: "#ffffff",
  cyan: "#2ce8f5",
};
const SKULL = [".###.", "#.#.#", "#####", ".###.", ".#.#."];
const HIGH_BLOCK = 23; // titulo (14) + 2 + DAILY (7)

// writes text with the 5 x 7 font in a 2d context, one rectangle per pixel
function letters(g, text, x, y, k, color) {
  g.fillStyle = color;
  for (const ch of text) {
    const glyph = LETTER[ch] ?? LETTER[" "];
    for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if (glyph[r] & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
    x += 6 * k;
  }
}
const textWidth = (text, k) => text.length * 6 * k - k;

// the big title with an outline, a red shadow and a gradient fill (or a single color for flashes)
function title(fill) {
  const cv = document.createElement("canvas");
  cv.width = W;
  cv.height = 17;
  const g = cv.getContext("2d");
  const text = "PINDUNGEON";
  const x = Math.round((W - textWidth(text, 2)) / 2);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1], [0, 2], [1, 2], [-1, 2]]) letters(g, text, x + dx, 1 + dy, 2, C.outline);
  letters(g, text, x, 2, 2, C.shadow);
  if (fill) letters(g, text, x, 1, 2, fill);
  else {
    // gradient by stripes (hard cuts, no blending): yellow on top, orange below
    const tmp = document.createElement("canvas");
    tmp.width = W;
    tmp.height = 17;
    const t = tmp.getContext("2d");
    const stripes = t.createLinearGradient(0, 0, 0, 17);
    stripes.addColorStop(0, C.gold1);
    stripes.addColorStop(5 / 17, C.gold1);
    stripes.addColorStop(5 / 17, C.gold2);
    stripes.addColorStop(11 / 17, C.gold2);
    stripes.addColorStop(11 / 17, C.gold3);
    stripes.addColorStop(1, C.gold3);
    letters(t, text, x, 1, 2, stripes);
    g.drawImage(tmp, 0, 0);
  }
  return cv;
}

export class Backglass {
  constructor(canvas) {
    this.canvas = canvas;
    this.g = canvas.getContext("2d");
    this.H = 0;
    this.t = 0;
    this.flash = 0; // seconds left of white bulbs (small hits)
    this.effect = null; // { tipo, t } of mediano, grande or fin
    this.warmth = 0; // 0..1 combo heat for perimeter bulbs and torch flames
    this.titles = { normal: title(null), white: title(C.white), cyan: title(C.cyan) };
  }

  // height in px of the art; rebuilds the fixed background
  measure(H) {
    H = Math.max(28, Math.min(44, Math.round(H)));
    if (H === this.H) return;
    this.H = H;
    this.canvas.width = W;
    this.canvas.height = H;
    this.y0 = 2 + Math.floor((H - 27) / 2); // above the title
    this.yDaily = this.y0 + 16;
    this.background = document.createElement("canvas");
    this.background.width = W;
    this.background.height = H;
    const g = this.background.getContext("2d");
    // wall of 8 x 4 bricks with dark joints and some lighter bricks
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const ledRow = Math.floor(y / 4);
        const xx = x + (ledRow % 2 ? 4 : 0);
        const seam = y % 4 === 3 || xx % 8 === 7;
        const which = Math.floor(xx / 8) * 31 + ledRow * 17;
        g.fillStyle = seam ? C.seam : (which * 2654435761) % 7 === 0 ? C.lightBrick : C.brick;
        g.fillRect(x, y, 1, 1);
      }
    }
    // DAILY in cream, with a line on each side
    const daily = "DAILY";
    const xd = Math.round((W - textWidth(daily, 1)) / 2);
    letters(g, daily, xd + 1, this.yDaily + 1, 1, C.outline);
    letters(g, daily, xd, this.yDaily, 1, C.cream);
    // skulls in the corners of the DAILY row
    for (const cx of [5, W - 10]) {
      SKULL.forEach((ledRow, r) => {
        for (let c = 0; c < 5; c++) {
          if (ledRow[c] !== "#") continue;
          g.fillStyle = C.cream;
          g.fillRect(cx + c, this.yDaily + 1 + r, 1, 1);
        }
      });
    }
    // torch holders (the flame is drawn every frame)
    this.torches = [xd - 12, xd + textWidth(daily, 1) + 11];
    for (const x of this.torches) {
      g.fillStyle = C.wood;
      g.fillRect(x, this.yDaily + 4, 1, 3);
      g.fillRect(x - 1, this.yDaily + 4, 3, 1);
    }
    // 2 x 2 bulbs above and below, every 6 px; the order goes around for the chases
    const up = [];
    for (let x = 2; x < W - 2; x += 6) up.push([x, 0]);
    this.spots = [...up, ...up.map(([x]) => [x, H - 2]).reverse()];
  }

  // tipo: chico | mediano | grande | fin (the same levels as the score display)
  reaction(tipo) {
    if (tipo === "small") {
      this.flash = 0.08;
      return;
    }
    const priority = { medium: 1, big: 2, fin: 3 };
    if (this.effect && priority[tipo] < priority[this.effect.tipo]) return;
    this.effect = { tipo, t: 0 };
  }

  setHeat(heat) {
    this.warmth = Math.max(0, Math.min(1, heat));
  }

  spot(i, n, gameOver) {
    const t = this.t;
    const e = this.effect;
    if (this.flash > 0) return C.white;
    if (e?.tipo === "big") return (i + Math.floor(e.t * 10)) % 2 === 0 ? C.white : C.spotOff;
    if (e?.tipo === "medium") return (i + Math.floor(e.t * 24)) % 3 === 0 ? C.spotOn : C.spotOff;
    if (e?.tipo === "fin") return e.t > 1.0 && i < ((e.t - 1.0) / 0.6) * n ? C.spotOn : C.spotOff;
    if (gameOver) return Math.floor(t / 0.6) % 2 ? C.spotOn : C.spotOff;
    const vel = 5 + this.warmth * 12;
    const step = this.warmth >= 0.5 ? 3 : 4;
    if ((i + Math.floor(t * vel)) % step !== 0) return C.spotOff;
    if (this.warmth >= 0.99) return (i + Math.floor(t * 10)) % 2 === 0 ? C.cyan : C.spotOn;
    return C.spotOn;
  }

  drawFrame(dt, gameOver) {
    if (!this.H) return;
    this.t += dt;
    this.flash = Math.max(0, this.flash - dt);
    const e = this.effect;
    if (e) {
      e.t += dt;
      if (e.t >= { medium: 1.1, big: 2.6, fin: 1.6 }[e.tipo]) this.effect = null;
    }
    const g = this.g;
    g.drawImage(this.background, 0, 0);
    // title: normal; on big ones it changes color; on a lost ball it goes dark for a moment
    let tit = this.titles.normal;
    if (e?.tipo === "big") tit = [this.titles.white, this.titles.cyan, this.titles.normal][Math.floor(e.t * 10) % 3];
    if (e?.tipo === "medium" && e.t < 0.3) tit = this.titles.white;
    g.globalAlpha = e?.tipo === "fin" && e.t < 1.0 ? 0.35 : gameOver ? 0.6 : 1;
    g.drawImage(tit, 0, this.y0 - 1);
    g.globalAlpha = 1;
    // flames: three blinking columns; they grow on big events or a hot streak
    const extra = e?.tipo === "big" || this.warmth >= 0.5 ? 1 : 0;
    for (const x of this.torches) {
      for (let c = -1; c <= 1; c++) {
        const h = (c === 0 ? 3 : 2) + extra + (Math.random() < 0.5 ? 1 : 0);
        for (let r = 0; r < h; r++) {
          g.fillStyle = r === 0 ? C.gold1 : r < h - 1 ? C.gold2 : C.gold3;
          g.fillRect(x + c, this.yDaily + 3 - r, 1, 1);
        }
      }
    }
    // focos
    const n = this.spots.length;
    this.spots.forEach(([x, y], i) => {
      g.fillStyle = this.spot(i, n, gameOver);
      g.fillRect(x, y, 2, 2);
    });
  }
}
