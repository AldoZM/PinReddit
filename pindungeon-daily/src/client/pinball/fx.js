// Canvas over the table, in the table's own 288 x 512 pixels: the launcher box next to the ball.
// Redraws only when something it shows changes.
import { LETRA } from "./marcador.js";
import { COLOR_ZONA } from "./lanzador.ts";

export const CAJA = { x: 240, y: 150, w: 24, h: 124 }; // left of the launch lane, middle of the table
const BARRA = { x: CAJA.x + 4, y: CAJA.y + 14, w: CAJA.w - 8, h: CAJA.h - 18 };
const DESTELLO = 0.35; // s of cyan / white after a skill shot

function texto(g, s, x, y, color) {
  g.fillStyle = color;
  for (const ch of s) {
    const glifo = LETRA[ch] ?? LETRA[" "];
    for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if (glifo[r] & (16 >> c)) g.fillRect(x + c, y + r, 1, 1);
    x += 6;
  }
}

export class Cajita {
  constructor(canvas) {
    canvas.width = 288;
    canvas.height = 512;
    this.g = canvas.getContext("2d");
    this.destello = 0;
    this.clave = "";
  }

  acertar() {
    this.destello = DESTELLO;
  }

  // c: { visible, pct, zona, franja } from estadoCarga() in juegoGemini.js
  dibujar(c, dt, ahora) {
    this.destello = Math.max(0, this.destello - dt);
    const ve = c.visible || this.destello > 0;
    const parpadeo = Math.floor(ahora / 42) % 2; // 12 Hz
    const animada = c.pct >= 100 || this.destello > 0;
    const clave = ve ? `${c.pct}|${c.zona}|${c.franja ? 1 : 0}|${this.destello > 0 ? 1 : 0}|${animada ? parpadeo : 0}` : "";
    if (clave === this.clave) return;
    this.clave = clave;
    const g = this.g;
    const { x, y, w, h } = CAJA;
    g.clearRect(x - 2, y - 2, w + 4, h + 4);
    if (!ve) return;
    g.fillStyle = "#0b0a12";
    g.fillRect(x, y, w, h);
    g.fillStyle = "#5a6988";
    g.fillRect(x + 1, y + 1, w - 2, h - 2);
    g.fillStyle = "#181425";
    g.fillRect(x + 2, y + 2, w - 4, h - 4);
    const etiqueta = c.pct >= 100 ? "MAX" : String(c.pct);
    const tx = x + Math.round((w - (etiqueta.length * 6 - 1)) / 2);
    texto(g, etiqueta, tx + 1, y + 5, "#0b0a12");
    texto(g, etiqueta, tx, y + 4, c.pct >= 100 && parpadeo ? "#ffffff" : "#ead4aa");
    const b = BARRA;
    g.fillStyle = "#262b44";
    g.fillRect(b.x, b.y, b.w, b.h);
    const lleno = Math.round((c.pct / 100) * b.h);
    if (this.destello > 0) g.fillStyle = parpadeo ? "#ffffff" : COLOR_ZONA.skill;
    else g.fillStyle = COLOR_ZONA[c.zona];
    g.fillRect(b.x, b.y + b.h - lleno, b.w, lleno);
    if (c.franja) {
      const y1 = b.y + b.h - Math.round(c.franja.max * b.h);
      const y2 = b.y + b.h - Math.round(c.franja.min * b.h);
      g.fillStyle = COLOR_ZONA.skill;
      g.fillRect(b.x - 2, y1, 1, y2 - y1);
      g.fillRect(b.x + b.w + 1, y1, 1, y2 - y1);
    }
  }
}
