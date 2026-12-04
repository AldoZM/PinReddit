// Crisp 288x512 pixel-art 2D overlay aligned over the playfield (#fx):
// 1) Ball speed / rail / combo-heat trail (fixed 8-sample ring buffer)
// 2) Brief flipper hit smear arc
// 3) Four-tier floating score pop-ups (+10, +100, +250, +2,500, SAVED!)
// 4) Live combo badge with draining timer bar and end-of-streak summary
import { LETRA, conComas } from "./marcador.js";
import { LW, LH } from "./render.js";
import { COMBO_VENTANA, nivelCombo } from "./efectos.ts";

const CONTORNO = "#0b0a12";
const SOMBRA_ROJA = "#a22633";
const FONDO_BARRA = "#181425";
const CREMA = "#ead4aa";
const ORO = "#fee761";
const AMBAR = "#feae34";
const NARANJA = "#f77622";
const ROJO = "#e43b44";
const MAGENTA = "#ff0044";
const CIAN = "#2ce8f5";
const BLANCO = "#ffffff";

const easeOutCubic = (u) => 1 - (1 - u) ** 3;
const anchoTxt = (txt, k) => txt.length * 6 * k - k;

function glifos(g, texto, x0, y0, k, color, yMin = 0, yMax = 7) {
  g.fillStyle = color;
  let x = Math.round(x0);
  const y = Math.round(y0);
  for (const ch of texto.toUpperCase()) {
    const gl = LETRA[ch] ?? LETRA[" "];
    for (let r = yMin; r < yMax; r++) {
      const fila = gl[r];
      for (let c = 0; c < 5; c++) {
        if (fila & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
      }
    }
    x += 6 * k;
  }
}

function textoContorno(g, texto, cx, y, k, color, sombra = null, colorAbajo = null) {
  const w = anchoTxt(texto, k);
  const x = Math.max(2, Math.min(LW - w - 2, Math.round(cx - w / 2)));
  const yr = Math.round(y);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, 1], [1, 1]]) {
    glifos(g, texto, x + dx, yr + dy, k, CONTORNO);
  }
  if (sombra) glifos(g, texto, x, yr + 1, k, sombra);
  if (colorAbajo) {
    glifos(g, texto, x, yr, k, color, 0, 4);
    glifos(g, texto, x, yr, k, colorAbajo, 4, 7);
  } else {
    glifos(g, texto, x, yr, k, color);
  }
}

function cruzDestello(g, x, y, color) {
  const rx = Math.round(x);
  const ry = Math.round(y);
  g.fillStyle = color;
  g.fillRect(rx - 2, ry, 5, 1);
  g.fillRect(rx, ry - 2, 1, 5);
}

export function crearOverlay2d(canvas) {
  canvas.width = LW;
  canvas.height = LH;
  const g = canvas.getContext("2d");

  // fixed 8-sample ring buffer for the pixel ball trail (zero per-frame allocations)
  const MAX_ESTELA = 8;
  const estela = Array.from({ length: MAX_ESTELA }, () => ({ x: 0, y: 0, color: null, vida: 0 }));
  let estelaIdx = 0;
  let estelaAcc = 0;

  // fixed 2-slot flipper smear pool
  const arcos = [
    { x: 0, y: 0, der: false, t: 1 },
    { x: 0, y: 0, der: false, t: 1 },
  ];
  let arcoIdx = 0;

  return {
    registrarBola(sx, sy, modo, rapidez, nivel, dt) {
      for (const p of estela) p.vida = Math.max(0, p.vida - dt);
      estelaAcc += dt;
      if (estelaAcc < 0.016) return;
      estelaAcc = 0;

      const enRiel = modo === "riel" || modo === "portal";
      let color = null;
      if (enRiel) color = CIAN;
      else if (nivel === "fever") color = estelaIdx % 2 === 0 ? CIAN : MAGENTA;
      else if (nivel === "hot") color = estelaIdx % 2 === 0 ? NARANJA : ORO;
      else if (rapidez > 1000) color = ORO;

      if (!color) return;
      const slot = estela[estelaIdx];
      estelaIdx = (estelaIdx + 1) % MAX_ESTELA;
      slot.x = sx;
      slot.y = sy;
      slot.color = color;
      slot.vida = enRiel ? 0.18 : 0.14;
    },

    destelloPaleta(sx, sy, derecha) {
      const a = arcos[arcoIdx];
      arcoIdx = (arcoIdx + 1) % arcos.length;
      a.x = sx;
      a.y = sy;
      a.der = derecha;
      a.t = 0;
    },

    dibujar(estado, ahora, dt) {
      g.clearRect(0, 0, LW, LH);

      // 1) pixel ball trail
      for (let i = 0; i < MAX_ESTELA; i++) {
        const p = estela[i];
        if (p.vida <= 0 || !p.color) continue;
        const u = p.vida / 0.18;
        const tam = u > 0.7 ? 4 : u > 0.45 ? 3 : u > 0.2 ? 2 : 1;
        const x = Math.round(p.x - tam / 2);
        const y = Math.round(p.y - tam / 2);
        if (tam >= 3) {
          g.fillStyle = CONTORNO;
          g.fillRect(x - 1, y - 1, tam + 2, tam + 2);
        }
        g.fillStyle = p.color;
        g.fillRect(x, y, tam, tam);
      }

      // 2) brief flipper impact smear
      for (const a of arcos) {
        if (a.t >= 0.09) continue;
        a.t += dt;
        const dir = a.der ? -1 : 1;
        const x = Math.round(a.x);
        const y = Math.round(a.y);
        g.fillStyle = a.t < 0.04 ? BLANCO : CREMA;
        g.fillRect(x - 2, y - 3, 4, 2);
        g.fillRect(x + dir * 3, y - 6, 3, 2);
        g.fillRect(x - dir * 4, y - 1, 2, 2);
      }

      // 3) floating score pop-ups (4 tiers)
      for (const p of estado.popups) {
        const u = Math.min(1, p.t / p.dur);
        const sube = p.tier === 0 ? 10 : p.tier === 1 ? 18 : p.tier === 2 ? 22 : 28;
        const y = p.sy - sube * easeOutCubic(u);

        // blink out on last 0.15 s for tiers 1..3
        if (p.tier >= 1 && p.dur - p.t < 0.15 && Math.floor(p.t * 28) % 2 === 1) continue;

        if (p.tier === 0) {
          textoContorno(g, p.texto, p.sx, y, 1, CREMA);
        } else if (p.tier === 1) {
          textoContorno(g, p.texto, p.sx, y, 1, ORO, SOMBRA_ROJA);
        } else if (p.tier === 2) {
          const k = p.t < 0.11 ? 2 : 1;
          textoContorno(g, p.texto, p.sx, y - (k === 2 ? 3 : 0), k, AMBAR, null, NARANJA);
        } else {
          const ciclo = [CIAN, ORO, BLANCO][Math.floor(ahora / 70) % 3];
          textoContorno(g, p.texto, p.sx, y - 4, 2, ciclo, SOMBRA_ROJA);
          if (p.sub) textoContorno(g, p.sub, p.sx, y + 12, 1, BLANCO);
          const half = anchoTxt(p.texto, 2) / 2 + 5;
          if (Math.floor(ahora / 80) % 2 === 0) {
            cruzDestello(g, p.sx - half, y, BLANCO);
            cruzDestello(g, p.sx + half, y + 8, CIAN);
          }
        }
      }

      // 4) live combo badge (top-left of playfield) or end-of-streak summary
      if (estado.combo >= 2) {
        const nivel = nivelCombo(estado.combo);
        const pulso = estado.comboPulso > 0;
        const x0 = 10;
        const y0 = pulso ? 8 : 10;
        const etiqueta = nivel === "fever" ? `${estado.combo} HIT!` : `${estado.combo} HIT`;
        let color = CREMA;
        if (pulso) color = BLANCO;
        else if (nivel === "warm") color = ORO;
        else if (nivel === "hot") color = NARANJA;
        else if (nivel === "fever") color = Math.floor(ahora / 90) % 2 === 0 ? CIAN : MAGENTA;

        const wTxt = anchoTxt(etiqueta, 1);
        const wBox = Math.max(46, wTxt + 8);
        // crisp retro frame once combo reaches 3+
        if (estado.combo >= 3) {
          g.fillStyle = CONTORNO;
          g.fillRect(x0 - 3, y0 - 3, wBox + 4, 20);
          g.fillStyle = FONDO_BARRA;
          g.fillRect(x0 - 2, y0 - 2, wBox + 2, 18);
        }
        textoContorno(g, etiqueta, x0 + (wBox - 2) / 2, y0, 1, color);

        // draining combo timer bar
        const bx = x0;
        const by = y0 + 10;
        const bw = wBox - 4;
        const ratio = Math.max(0, Math.min(1, estado.comboTimer / COMBO_VENTANA));
        g.fillStyle = CONTORNO;
        g.fillRect(bx - 1, by - 1, bw + 2, 5);
        g.fillStyle = FONDO_BARRA;
        g.fillRect(bx, by, bw, 3);
        g.fillStyle = nivel === "fever" ? CIAN : nivel === "hot" ? ROJO : ORO;
        g.fillRect(bx, by, Math.ceil(bw * ratio), 3);

        if (nivel === "fever") {
          const fc = Math.floor(ahora / 100) % 2 === 0 ? ORO : BLANCO;
          textoContorno(g, "FEVER!", x0 + (wBox - 2) / 2, y0 + 18, 1, fc);
        }
      } else if (estado.resumen) {
        const r = estado.resumen;
        if (r.dur - r.t > 0.25 || Math.floor(r.t * 20) % 2 === 0) {
          const sube = 8 * easeOutCubic(Math.min(1, r.t / r.dur));
          const msg = `${r.hits} HIT +${conComas(r.puntos)}`;
          textoContorno(g, msg, 10 + anchoTxt(msg, 1) / 2, 12 - sube, 1, ORO, SOMBRA_ROJA);
        }
      }
    },
  };
}
