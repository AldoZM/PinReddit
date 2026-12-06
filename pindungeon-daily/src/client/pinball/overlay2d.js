// Crisp 288x512 pixel-art 2D overlay aligned over the playfield (#fx):
// 1) Ball speed / rail / combo-heat trail (fixed 8-sample ring buffer)
// 2) Brief flipper hit smear arc
// 3) Four-tier floating score pop-ups (+10, +100, +250, +2,500, SAVED!)
// 4) Live comic combo bubble whose outline drains as the timer, then a pop and the streak summary
import { LETRA, conComas } from "./marcador.js";
import { LW, LH } from "./render.js";
import {
  CENTRO_GLOBO,
  RADIOS_GLOBO,
  FASES_GLOBO,
  crearFormasGlobo,
  encendidos,
  estiloGlobo,
  frenesi,
  indiceRango,
  parpadeoRojo,
  zoomNumero,
} from "./globoCombo.ts";
import { aadvance, atext, awidth } from "../menu/draw.ts";

const CONTORNO = "#0b0a12";
const SOMBRA_ROJA = "#a22633";
const TINTA = "#262b44";
const APAGADO = "#3a4466";
const CREMA = "#ead4aa";
const ORO = "#fee761";
const AMBAR = "#feae34";
const NARANJA = "#f77622";
const MAGENTA = "#ff0044";
const CIAN = "#2ce8f5";
const BLANCO = "#ffffff";

const easeOutCubic = (u) => 1 - (1 - u) ** 3;
const anchoTxt = (txt, k) => txt.length * 6 * k - k;
const DUR_POP = 0.25; // shards + growing round bubble at the start of the summary
const N_ESQUIRLAS = 12;

// body of one bubble shape: 2 px drop shadow, 1 px dark edge and white fill (outline ring drawn per frame)
function cuerpoGlobo(forma) {
  const { w, h, relleno } = forma;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const c = cv.getContext("2d");
  if (!c) return cv;
  const img = c.createImageData(w, h);
  const lleno = (x, y) => x >= 0 && y >= 0 && x < w && y < h && relleno[y * w + x] === 1;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let color = null;
      if (lleno(x, y)) color = [255, 255, 255];
      else {
        let borde = lleno(x - 2, y - 2); // shadow
        for (let dy = -1; dy <= 1 && !borde; dy++) for (let dx = -1; dx <= 1; dx++) if (lleno(x + dx, y + dy)) borde = true;
        if (borde) color = [24, 20, 37];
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

  // comic bubble shapes ([rank][phase] at normal, inflated and deflated size) and their bodies, built once
  const formas = crearFormasGlobo();
  const cuerpos = new Map();
  for (const version of [formas.normal, formas.inflada, formas.desinflada]) {
    for (const fases of version) for (const f of fases) if (!cuerpos.has(f)) cuerpos.set(f, cuerpoGlobo(f));
  }
  const esqCos = new Float32Array(N_ESQUIRLAS);
  const esqSin = new Float32Array(N_ESQUIRLAS);
  for (let i = 0; i < N_ESQUIRLAS; i++) {
    esqCos[i] = Math.cos((i * Math.PI) / 6);
    esqSin[i] = Math.sin((i * Math.PI) / 6);
  }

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

      // 4) live comic combo bubble (top-left of playfield) or the pop + streak summary
      if (estado.combo >= 2) {
        // frenzy (0..1 from 13 hits): faster spin, breathing, running stripes, sparks, jittery word
        const f = frenesi(estado.combo);
        const fase = Math.floor((ahora * (1 + 4 * f)) / 120) % FASES_GLOBO;
        // breathing: radii +-5 % around the normal size, deeper with frenzy
        const respiro = Math.sin(ahora * 0.038) * f;
        const tamano = respiro > 0.25 ? formas.inflada : respiro < -0.25 ? formas.desinflada : formas.normal;
        const forma = tamano[indiceRango(estado.combo)][fase];
        const estilo = estiloGlobo(estado.combo, estado.comboTimer, ahora);
        const pulso = estado.comboPulso > 0;
        // per-hit 1 px tug alternates on a 33 ms clock, not per frame
        const tiron = pulso ? (Math.floor(ahora / 33) % 2 ? 1 : -1) : 0;
        const sx = Math.round(Math.sin(ahora * 0.053) * estilo.temblor) + tiron;
        const sy = Math.round(Math.cos(ahora * 0.041) * estilo.temblor);
        const bx = forma.ox + sx;
        const by = forma.oy + sy;
        g.drawImage(cuerpos.get(forma), bx, by);

        // outline meter: lit pixels clockwise from 12 o'clock, the spent rest dark;
        // with frenzy 1 of 3 bands (60 per turn, as in the mockup) runs white, or yellow on white
        const lit = encendidos(forma.n, estado.comboTimer);
        const anillo = forma.anillo;
        const franjas = f > 0 && !parpadeoRojo(estado.comboTimer, ahora);
        const corre = ahora * 0.006 * (1 + 3 * f);
        const banda = 60 / forma.n; // ring index -> band (the ring is sorted by angle)
        g.fillStyle = estilo.contorno;
        for (let i = 0; i < lit; i++) {
          if (franjas && Math.floor(i * banda - corre) % 3 === 0) continue;
          g.fillRect(bx + anillo[i * 2], by + anillo[i * 2 + 1], 1, 1);
        }
        if (franjas) {
          g.fillStyle = estilo.contorno === BLANCO ? ORO : BLANCO;
          for (let i = 0; i < lit; i++) {
            if (Math.floor(i * banda - corre) % 3 === 0) g.fillRect(bx + anillo[i * 2], by + anillo[i * 2 + 1], 1, 1);
          }
        }
        g.fillStyle = APAGADO;
        for (let i = lit; i < forma.n; i++) g.fillRect(bx + anillo[i * 2], by + anillo[i * 2 + 1], 1, 1);

        // sparks thrown from the draining point, deterministic from the clock
        if (f > 0 && lit > 0) {
          const hx = bx + anillo[(lit - 1) * 2];
          const hy = by + anillo[(lit - 1) * 2 + 1];
          let rnd = Math.imul(Math.floor(ahora), 2654435761) >>> 0;
          const chispas = 2 + Math.round(6 * f);
          for (let s = 0; s < chispas; s++) {
            rnd = (Math.imul(rnd, 1103515245) + 12345) & 0x7fffffff;
            g.fillStyle = s % 2 ? ORO : BLANCO;
            g.fillRect(hx + (rnd % 9) - 4, hy + ((rnd >> 8) % 9) - 6, 1, 1);
          }
        }

        // number bounces to zoom 4 on the beat, HIT beside it, rank word below
        // (atext draws strip row 0 at y, the mockup row 1, hence the -k)
        const cx = CENTRO_GLOBO.x + sx;
        const cy = CENTRO_GLOBO.y + sy;
        const num = String(estado.combo);
        const wHit = awidth("HIT", 1);
        const k = zoomNumero(awidth(num, 1), wHit, estado.comboPulso > 0.1);
        const wNum = awidth(num, k);
        const nx = Math.round(cx - (wNum + 3 + wHit) / 2);
        const ny = cy - 7 * k + (k === 4 ? -2 : 2) - (pulso ? 2 : 0) - k;
        atext(g, num, nx, ny, k, "arcade", estilo.numero);
        atext(g, "HIT", nx + wNum + 3, cy - 4, 1, "arcade", TINTA);
        const palabra = estilo.etiqueta;
        if (palabra) {
          let lx = Math.round(cx - awidth(palabra, 1) / 2);
          if (f > 0) {
            // each letter shakes on its own, up to 2 px
            let i = 0;
            for (const ch of palabra) {
              const jy = Math.round(Math.sin(ahora * 0.047 + i * 1.7) * 2 * f);
              atext(g, ch, lx, cy + 8 + jy, 1, "arcade", estilo.numero);
              lx += aadvance(ch, 1);
              i++;
            }
          } else {
            atext(g, palabra, lx, cy + 8, 1, "arcade", estilo.numero);
          }
        }
      } else if (estado.resumen) {
        const r = estado.resumen;
        const redondo = formas.normal[0][0];
        const cuerpo = cuerpos.get(redondo);
        const { x: cx, y: cy } = CENTRO_GLOBO;
        g.imageSmoothingEnabled = false;
        if (r.t < DUR_POP) {
          // pop: the round bubble grows from zoom 0.5 to 1 while 12 white shards fly out
          const u = r.t / DUR_POP;
          const z = 0.5 + 0.5 * u;
          const w = Math.round(redondo.w * z);
          const h = Math.round(redondo.h * z);
          const dx = Math.round(cx - (cx - redondo.ox) * z);
          const dy = Math.round(cy - (cy - redondo.oy) * z);
          g.drawImage(cuerpo, dx, dy, w, h);
          g.fillStyle = BLANCO;
          for (let i = 0; i < N_ESQUIRLAS; i++) {
            const x = cx + esqCos[i] * RADIOS_GLOBO.x * (0.6 + u);
            const y = cy + esqSin[i] * RADIOS_GLOBO.y * (0.6 + u);
            g.fillRect(Math.round(x - 1), Math.round(y - 1), 3, 3);
          }
        } else if (r.dur - r.t > 0.25 || Math.floor(r.t * 20) % 2 === 0) {
          // calm round bubble with the streak total; blinks out on the last 0.25 s
          g.drawImage(cuerpo, redondo.ox, redondo.oy);
          const hits = `${r.hits} HIT`;
          const pts = `+${conComas(r.puntos)}`;
          atext(g, hits, Math.round(cx - awidth(hits, 2) / 2), cy - 20, 2, "arcade", AMBAR);
          atext(g, pts, Math.round(cx - awidth(pts, 1) / 2), cy + 5, 1, "arcade", TINTA);
        }
      }
    },
  };
}
