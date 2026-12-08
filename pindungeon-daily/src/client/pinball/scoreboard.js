// Dot-matrix score display, like the display of a pinball machine: 128 x 32 amber dots on
// black, with a 5 x 7 font. On top: the ball and the messages; below: the big score. When the
// ball hits something, an animation plays based on how important it is (see PRIORIDAD).
const COLS = 128;
const ROWS = 32;
const STEP = 4; // canvas px per dot (the dot is 3 wide with 1 of spacing)

// 5 x 7 font: each row is a 5-bit number (bit 4 is the left column)
export const LETTER = {
  " ": [0, 0, 0, 0, 0, 0, 0],
  "0": [14, 17, 19, 21, 25, 17, 14],
  "1": [4, 12, 4, 4, 4, 4, 14],
  "2": [14, 17, 1, 2, 4, 8, 31],
  "3": [31, 2, 4, 2, 1, 17, 14],
  "4": [2, 6, 10, 18, 31, 2, 2],
  "5": [31, 16, 30, 1, 1, 17, 14],
  "6": [6, 8, 16, 30, 17, 17, 14],
  "7": [31, 1, 2, 4, 8, 8, 8],
  "8": [14, 17, 17, 14, 17, 17, 14],
  "9": [14, 17, 17, 15, 1, 2, 12],
  A: [14, 17, 17, 31, 17, 17, 17],
  B: [30, 17, 17, 30, 17, 17, 30],
  C: [14, 17, 16, 16, 16, 17, 14],
  D: [28, 18, 17, 17, 17, 18, 28],
  E: [31, 16, 16, 30, 16, 16, 31],
  F: [31, 16, 16, 30, 16, 16, 16],
  G: [14, 17, 16, 23, 17, 17, 15],
  H: [17, 17, 17, 31, 17, 17, 17],
  I: [14, 4, 4, 4, 4, 4, 14],
  J: [7, 2, 2, 2, 2, 18, 12],
  K: [17, 18, 20, 24, 20, 18, 17],
  L: [16, 16, 16, 16, 16, 16, 31],
  M: [17, 27, 21, 21, 17, 17, 17],
  N: [17, 17, 25, 21, 19, 17, 17],
  O: [14, 17, 17, 17, 17, 17, 14],
  P: [30, 17, 17, 30, 16, 16, 16],
  Q: [14, 17, 17, 17, 21, 18, 13],
  R: [30, 17, 17, 30, 20, 18, 17],
  S: [15, 16, 16, 14, 1, 1, 30],
  T: [31, 4, 4, 4, 4, 4, 4],
  U: [17, 17, 17, 17, 17, 17, 14],
  V: [17, 17, 17, 17, 17, 10, 4],
  W: [17, 17, 17, 21, 21, 21, 10],
  X: [17, 17, 10, 4, 10, 17, 17],
  Y: [17, 17, 17, 10, 4, 4, 4],
  Z: [31, 1, 2, 4, 8, 16, 31],
  ",": [0, 0, 0, 0, 12, 4, 8],
  ".": [0, 0, 0, 0, 0, 12, 12],
  "!": [4, 4, 4, 4, 4, 0, 4],
  "/": [1, 1, 2, 4, 8, 16, 16],
  ":": [0, 12, 12, 0, 12, 12, 0],
  "-": [0, 0, 0, 31, 0, 0, 0],
  "+": [0, 4, 4, 31, 4, 4, 0],
  "%": [25, 25, 2, 4, 8, 19, 19],
};

export const withCommas = (n) => Math.floor(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");

// Animations by level, as on real machines:
//   chico    (bumper, target): a "+100" rising in the corner; interrupts nothing
//   mediano  (entering a ramp, rail, kickout): 1 s with name and points
//   grande   (crypt lock, balcony): 2.6 s full screen
//   fin      (ball lost) and gameover
// A new animation only replaces the running one if it has the same priority or higher.
const PRIORITY = { medium: 1, big: 2, fin: 3, gameover: 3 };
const DURATION = { medium: 1.1, big: 2.6, fin: 1.7, gameover: 1.4 };

// 9 x 9 drawings for the big animations
const DRAWINGS = {
  skull: ["..#####..", ".#######.", "#########", "##..#..##", "##..#..##", "#########", ".###.###.", "..#####..", "..#.#.#.."],
  star: ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", "..##.##..", ".##...##.", "##.....##"],
};

const salida = (t) => 1 - (1 - t) ** 3; // arranca rapido y frena
function bounce(t) {
  // falls and bounces twice (classic "bounce" curve)
  if (t < 1 / 2.75) return 7.5625 * t * t;
  if (t < 2 / 2.75) return 7.5625 * (t -= 1.5 / 2.75) * t + 0.75;
  if (t < 2.5 / 2.75) return 7.5625 * (t -= 2.25 / 2.75) * t + 0.9375;
  return 7.5625 * (t -= 2.625 / 2.75) * t + 0.984375;
}

export class Scoreboard {
  constructor(canvas) {
    this.canvas = canvas;
    canvas.width = COLS * STEP;
    canvas.height = ROWS * STEP;
    this.g = canvas.getContext("2d");
    this.puntos = new Uint8Array(COLS * ROWS);
    this.previous = null;
    this.message = "";
    this.messageUntil = 0;
    this.shown = 0; // the score counts up, as on the machines
    this.anim = null; // the animation that fills the screen
    this.small = null; // the "+100" in the corner
    this.best = 0; // personal best for the bottom progress bar
  }

  setBest(n) {
    this.best = Math.max(0, Math.floor(n || 0));
  }

  notify(text, seconds = 1.6) {
    this.message = text;
    this.messageUntil = performance.now() + seconds * 1000;
  }

  // tipo: chico | mediano | grande | fin | gameover. datos: { texto, titulo, sub, puntos, dibujo }
  animate(tipo, payload = {}) {
    if (tipo === "small") {
      if (!this.anim || this.anim.tipo === "medium") this.small = { text: payload.text, t: 0 };
      return;
    }
    if (this.anim && PRIORITY[tipo] < PRIORITY[this.anim.tipo]) return;
    this.anim = { tipo, t: 0, ...payload };
    this.small = null;
  }

  // --- dots ---------------------------------------------------------------------------------------------
  point(x, y, v = 1) {
    x = Math.round(x);
    y = Math.round(y);
    if (x >= 0 && x < COLS && y >= 0 && y < ROWS) this.puntos[y * COLS + x] = v;
  }

  erase(x, y, w, h) {
    for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) this.point(i, j, 0);
  }

  // writes text with the 5 x 7 font at scale k (1 or 2) from (x, y) in dots; v = 0 turns off
  write(text, x, y, k = 1, v = 1) {
    for (const ch of text.toUpperCase()) {
      const glyph = LETTER[ch] ?? LETTER[" "];
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 5; c++) {
          if (!(glyph[r] & (16 >> c))) continue;
          for (let dy = 0; dy < k; dy++) for (let dx = 0; dx < k; dx++) this.point(x + c * k + dx, y + r * k + dy, v);
        }
      }
      x += 6 * k;
    }
  }

  ancho(text, k = 1) {
    return text.length * 6 * k - k;
  }

  // the biggest scale that fits (2 or 1)
  scale(text) {
    return this.ancho(text, 2) <= COLS - 4 ? 2 : 1;
  }

  center(text, y, k = 1, v = 1) {
    this.write(text, Math.round((COLS - this.ancho(text, k)) / 2), y, k, v);
  }

  drawing(nombre, cx, cy, k = 1) {
    const rows = DRAWINGS[nombre];
    const x0 = Math.round(cx - (rows[0].length * k) / 2);
    const y0 = Math.round(cy - (rows.length * k) / 2);
    rows.forEach((ledRow, r) => {
      for (let c = 0; c < ledRow.length; c++) {
        if (ledRow[c] !== "#") continue;
        for (let dy = 0; dy < k; dy++) for (let dx = 0; dx < k; dx++) this.point(x0 + c * k + dx, y0 + r * k + dy);
      }
    });
  }

  ring(cx, cy, radio) {
    const n = Math.max(16, Math.floor(radio * 7));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      this.point(cx + Math.cos(a) * radio, cy + Math.sin(a) * radio);
    }
  }

  // --- pantallas ------------------------------------------------------------------------------------------
  normal(state, nowValue) {
    // ball waiting in the lane: every 2.5 s the top line tells a new player how to launch
    const track = state.ballInLane && Math.floor(nowValue / 2500) % 2 === 1 ? (state.touch ? "HOLD RIGHT" : "HOLD TO LAUNCH") : `BALL ${state.curBall}`;
    const up = nowValue < this.messageUntil ? this.message : track;
    this.center(up, 1);
    const text = withCommas(this.shown);
    this.center(text, 11, this.ancho(text, 2) <= COLS ? 2 : 1);
    const c = this.small;
    if (c) {
      // rises from row 8 to row 1 and blinks before leaving
      const y = 8 - 7 * salida(Math.min(1, c.t / 0.25));
      if (c.t < 0.4 || Math.floor(c.t * 20) % 2 === 0) this.write(c.text, COLS - this.ancho(c.text) - 1, y);
    }
    if (this.best > 0) {
      const X0 = 4;
      const WIDTH = 120;
      const beaten = state.score > this.best;
      const fullCount = Math.round(Math.min(1, state.score / this.best) * WIDTH);
      this.point(X0, 30);
      this.point(X0 + WIDTH - 1, 30);
      if (!beaten || Math.floor(nowValue / 140) % 2 === 0) {
        for (let i = 0; i < fullCount; i++) {
          this.point(X0 + i, 30);
          this.point(X0 + i, 31);
        }
      }
    }
  }

  // power screen while charging: title, 100 columns (1 per percent), band marks and 0 / 50 / 100
  power(c, nowValue) {
    let title = `POWER ${String(c.pct).padStart(3, " ")}%`;
    if (c.pct >= 100) title = Math.floor(nowValue / 90) % 2 === 0 ? "MAX POWER!" : "";
    else if (c.inBand) title = "SKILL SHOT!";
    if (title) this.center(title, 1);
    const X0 = 14; // first of the 100 columns (14..113)
    const Y0 = 13; // bar rows 13..20
    const HIGH = 8;
    for (let x = X0 - 2; x <= X0 + 101; x++) {
      this.point(x, Y0 - 2);
      this.point(x, Y0 + HIGH + 1);
    }
    for (let y = Y0 - 2; y <= Y0 + HIGH + 1; y++) {
      this.point(X0 - 2, y);
      this.point(X0 + 101, y);
    }
    // inside the band the filled part blinks fast (the display has one color)
    const fullOnes = c.inBand && Math.floor(nowValue / 60) % 2 === 1 ? 0 : c.pct;
    for (let i = 0; i < fullOnes; i++) for (let y = Y0; y < Y0 + HIGH; y++) this.point(X0 + i, y);
    if (c.band) {
      for (const p of [c.band.min, c.band.max]) {
        const x = X0 + Math.round(p * 100) - 1;
        this.point(x - 1, Y0 - 4);
        this.point(x, Y0 - 4);
        this.point(x + 1, Y0 - 4);
        this.point(x, Y0 - 3);
      }
    }
    this.write("0", X0 - 2, 24);
    this.center("50", 24);
    this.write("100", X0 + 102 - this.ancho("100"), 24);
  }

  screenGameOver(state, nowValue) {
    // GAME OVER on top (blinking), the final score in the middle and how to start another game below
    if (Math.floor(nowValue / 600) % 2 === 0) this.center("GAME OVER", 0);
    const text = withCommas(state.score);
    this.center(text, 8, this.ancho(text, 2) <= COLS ? 2 : 1);
    this.center(state.helpPanel, 24);
  }

  // stripes that open from the center, the name comes in from the right and the points below
  medium(a) {
    const t = a.t;
    if (t > DURATION.medium - 0.15 && Math.floor(t * 30) % 2) return; // blinks on the way out
    const middle = Math.min(COLS / 2, (t / 0.15) * (COLS / 2));
    for (let x = COLS / 2 - middle; x < COLS / 2 + middle; x++) {
      this.point(x, 0);
      this.point(x, ROWS - 1);
    }
    const k = this.scale(a.title);
    const x0 = Math.round((COLS - this.ancho(a.title, k)) / 2);
    const x = x0 + (COLS - x0) * (1 - salida(Math.min(1, t / 0.2)));
    const y = a.sub ? (k === 2 ? 4 : 8) : k === 2 ? 9 : 12;
    this.write(a.title, x, y, k);
    if (a.sub && t > 0.25) this.center(a.sub, 22);
  }

  // flashes, hoops with the drawing, the title letter by letter and the points counting
  big(a) {
    const t = a.t;
    if (t < 0.3) {
      if (Math.floor(t / 0.05) % 2 === 0) this.puntos.fill(1);
      return;
    }
    if (t < 1.6) {
      const r = (t - 0.3) * 90;
      for (const radio of [r, r - 22, r - 44]) if (radio > 2) this.ring(COLS / 2, ROWS / 2, radio);
      if (t < 0.8) {
        this.erase(COLS / 2 - 11, ROWS / 2 - 11, 22, 22);
        this.drawing(a.drawing, COLS / 2, ROWS / 2, 2);
      } else {
        const n = Math.min(a.title.length, Math.floor((t - 0.8) / 0.06) + 1);
        const k = this.scale(a.title);
        const x0 = Math.round((COLS - this.ancho(a.title, k)) / 2);
        const y0 = k === 2 ? 9 : 12;
        this.erase(x0 - 2, y0 - 2, this.ancho(a.title, k) + 4, 7 * k + 4);
        this.write(a.title.slice(0, n), x0, y0, k);
      }
      return;
    }
    // last part: small title on top, big points counting and sparks
    this.center(a.title, 1);
    const p = Math.round(a.puntos * Math.min(1, (t - 1.6) / 0.6));
    const text = `+${withCommas(p)}`;
    this.center(text, 11, this.ancho(text, 2) <= COLS ? 2 : 1);
    for (let i = 0; i < 14; i++) this.point(Math.random() * COLS, Math.random() * ROWS);
  }

  // BALL LOST falls, bounces and then leaves through the bottom
  fin(a) {
    const t = a.t;
    const k = 2;
    let y;
    if (t < 0.6) y = -14 + 23 * bounce(t / 0.6);
    else if (t < 1.2) y = 9;
    else y = 9 + 40 * ((t - 1.2) / 0.5) ** 2;
    this.center(a.title, y, k);
  }

  // curtain from left to right and GAME OVER in negative
  gameover(a) {
    const t = a.t;
    const until = Math.min(COLS, (t / 0.5) * COLS);
    for (let x = 0; x < until; x++) for (let y = 0; y < ROWS; y++) this.point(x, y);
    if (t > 0.5) this.center("GAME OVER", 9, 2, 0);
  }

  // estado: { score, bola, gameOver, ayuda, enCarril, tactil, carga }
  drawFrame(state, dt) {
    this.shown = state.score < this.shown ? state.score : Math.min(state.score, this.shown + Math.max(40, (state.score - this.shown) * 8 * dt));
    this.puntos.fill(0);
    const nowValue = performance.now();
    if (this.anim) {
      this.anim.t += dt;
      if (this.anim.t >= DURATION[this.anim.tipo]) this.anim = null;
    }
    if (this.small) {
      this.small.t += dt;
      if (this.small.t > 0.6) this.small = null;
    }
    if (this.anim) this[this.anim.tipo](this.anim);
    else if (state.gameOver) this.screenGameOver(state, nowValue);
    else if (state.charge?.loading) this.power(state.charge, nowValue);
    else this.normal(state, nowValue);
    this.paint();
  }

  // only the dots that changed are painted (painting all 4096 every frame cost fps)
  paint() {
    const g = this.g;
    if (!this.previous) {
      g.fillStyle = "#0b0a12";
      g.fillRect(0, 0, this.canvas.width, this.canvas.height);
      this.previous = new Uint8Array(COLS * ROWS).fill(2);
    }
    for (const v of [1, 0]) {
      g.fillStyle = v ? "#feae34" : "#24180f";
      for (let i = 0; i < COLS * ROWS; i++) {
        if (this.puntos[i] !== v || this.previous[i] === v) continue;
        g.fillRect((i % COLS) * STEP, Math.floor(i / COLS) * STEP, STEP - 1, STEP - 1);
      }
    }
    this.previous.set(this.puntos);
  }
}
