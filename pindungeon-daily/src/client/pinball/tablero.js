// Tablero ilustrado arriba del marcador, como el vidrio de arriba de una maquina de pinball: muro de
// calabozo, titulo PINDUNGEON / DAILY, dos antorchas, dos calaveras y focos alrededor que reaccionan a
// lo que pasa en la mesa. Arte provisional dibujado en codigo (pixel art, paleta Endesga 32).
//
// Mide 128 px de ancho y de 28 a 44 de alto, segun lo que sobre de pantalla (lo decide juegoGemini.js).
import { LETRA } from "./marcador.js";

const W = 128;
const C = {
  junta: "#181425",
  ladrillo: "#262b44",
  ladrilloClaro: "#3a4466",
  contorno: "#0b0a12",
  sombra: "#a22633",
  oro1: "#fee761",
  oro2: "#feae34",
  oro3: "#f77622",
  crema: "#ead4aa",
  rojo: "#e43b44",
  madera: "#733e39",
  focoApagado: "#3e2731",
  focoPrendido: "#fee761",
  blanco: "#ffffff",
  cian: "#2ce8f5",
};
const CALAVERA = [".###.", "#.#.#", "#####", ".###.", ".#.#."];
const ALTO_BLOQUE = 23; // titulo (14) + 2 + DAILY (7)

// escribe texto con la letra de 5 x 7 en un contexto 2d, un rectangulo por pixel
function letras(g, texto, x, y, k, color) {
  g.fillStyle = color;
  for (const ch of texto) {
    const glifo = LETRA[ch] ?? LETRA[" "];
    for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if (glifo[r] & (16 >> c)) g.fillRect(x + c * k, y + r * k, k, k);
    x += 6 * k;
  }
}
const anchoTexto = (texto, k) => texto.length * 6 * k - k;

// el titulo grande con contorno, sombra roja y relleno en degradado (o de un solo color para destellos)
function titulo(relleno) {
  const cv = document.createElement("canvas");
  cv.width = W;
  cv.height = 17;
  const g = cv.getContext("2d");
  const texto = "PINDUNGEON";
  const x = Math.round((W - anchoTexto(texto, 2)) / 2);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1], [0, 2], [1, 2], [-1, 2]]) letras(g, texto, x + dx, 1 + dy, 2, C.contorno);
  letras(g, texto, x, 2, 2, C.sombra);
  if (relleno) letras(g, texto, x, 1, 2, relleno);
  else {
    // degradado por franjas (cortes duros, sin mezcla): amarillo arriba, naranja abajo
    const tmp = document.createElement("canvas");
    tmp.width = W;
    tmp.height = 17;
    const t = tmp.getContext("2d");
    const franjas = t.createLinearGradient(0, 0, 0, 17);
    franjas.addColorStop(0, C.oro1);
    franjas.addColorStop(5 / 17, C.oro1);
    franjas.addColorStop(5 / 17, C.oro2);
    franjas.addColorStop(11 / 17, C.oro2);
    franjas.addColorStop(11 / 17, C.oro3);
    franjas.addColorStop(1, C.oro3);
    letras(t, texto, x, 1, 2, franjas);
    g.drawImage(tmp, 0, 0);
  }
  return cv;
}

export class Tablero {
  constructor(canvas) {
    this.canvas = canvas;
    this.g = canvas.getContext("2d");
    this.H = 0;
    this.t = 0;
    this.destello = 0; // segundos que quedan de focos en blanco (golpes chicos)
    this.efecto = null; // { tipo, t } de mediano, grande o fin
    this.calor = 0; // 0..1 combo heat for perimeter bulbs and torch flames
    this.titulos = { normal: titulo(null), blanco: titulo(C.blanco), cian: titulo(C.cian) };
  }

  // alto en px del arte; rearma el fondo fijo
  medir(H) {
    H = Math.max(28, Math.min(44, Math.round(H)));
    if (H === this.H) return;
    this.H = H;
    this.canvas.width = W;
    this.canvas.height = H;
    this.y0 = 2 + Math.floor((H - 27) / 2); // arriba del titulo
    this.yDaily = this.y0 + 16;
    this.fondo = document.createElement("canvas");
    this.fondo.width = W;
    this.fondo.height = H;
    const g = this.fondo.getContext("2d");
    // muro de ladrillos de 8 x 4 con juntas oscuras y algunos ladrillos mas claros
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const fila = Math.floor(y / 4);
        const xx = x + (fila % 2 ? 4 : 0);
        const junta = y % 4 === 3 || xx % 8 === 7;
        const cual = Math.floor(xx / 8) * 31 + fila * 17;
        g.fillStyle = junta ? C.junta : (cual * 2654435761) % 7 === 0 ? C.ladrilloClaro : C.ladrillo;
        g.fillRect(x, y, 1, 1);
      }
    }
    // DAILY en crema, con raya a los lados
    const daily = "DAILY";
    const xd = Math.round((W - anchoTexto(daily, 1)) / 2);
    letras(g, daily, xd + 1, this.yDaily + 1, 1, C.contorno);
    letras(g, daily, xd, this.yDaily, 1, C.crema);
    // calaveras en las esquinas del renglon de DAILY
    for (const cx of [5, W - 10]) {
      CALAVERA.forEach((fila, r) => {
        for (let c = 0; c < 5; c++) {
          if (fila[c] !== "#") continue;
          g.fillStyle = C.crema;
          g.fillRect(cx + c, this.yDaily + 1 + r, 1, 1);
        }
      });
    }
    // soportes de las antorchas (la flama se dibuja en cada cuadro)
    this.antorchas = [xd - 12, xd + anchoTexto(daily, 1) + 11];
    for (const x of this.antorchas) {
      g.fillStyle = C.madera;
      g.fillRect(x, this.yDaily + 4, 1, 3);
      g.fillRect(x - 1, this.yDaily + 4, 3, 1);
    }
    // focos de 2 x 2 arriba y abajo, cada 6 px; el orden da la vuelta para las persecuciones
    const arriba = [];
    for (let x = 2; x < W - 2; x += 6) arriba.push([x, 0]);
    this.focos = [...arriba, ...arriba.map(([x]) => [x, H - 2]).reverse()];
  }

  // tipo: chico | mediano | grande | fin (los mismos niveles que el marcador)
  reaccion(tipo) {
    if (tipo === "chico") {
      this.destello = 0.08;
      return;
    }
    const prioridad = { mediano: 1, grande: 2, fin: 3 };
    if (this.efecto && prioridad[tipo] < prioridad[this.efecto.tipo]) return;
    this.efecto = { tipo, t: 0 };
  }

  setCalor(heat) {
    this.calor = Math.max(0, Math.min(1, heat));
  }

  foco(i, n, gameOver) {
    const t = this.t;
    const e = this.efecto;
    if (this.destello > 0) return C.blanco;
    if (e?.tipo === "grande") return (i + Math.floor(e.t * 10)) % 2 === 0 ? C.blanco : C.focoApagado;
    if (e?.tipo === "mediano") return (i + Math.floor(e.t * 24)) % 3 === 0 ? C.focoPrendido : C.focoApagado;
    if (e?.tipo === "fin") return e.t > 1.0 && i < ((e.t - 1.0) / 0.6) * n ? C.focoPrendido : C.focoApagado;
    if (gameOver) return Math.floor(t / 0.6) % 2 ? C.focoPrendido : C.focoApagado;
    const vel = 5 + this.calor * 12;
    const paso = this.calor >= 0.5 ? 3 : 4;
    if ((i + Math.floor(t * vel)) % paso !== 0) return C.focoApagado;
    if (this.calor >= 0.99) return (i + Math.floor(t * 10)) % 2 === 0 ? C.cian : C.focoPrendido;
    return C.focoPrendido;
  }

  dibujar(dt, gameOver) {
    if (!this.H) return;
    this.t += dt;
    this.destello = Math.max(0, this.destello - dt);
    const e = this.efecto;
    if (e) {
      e.t += dt;
      if (e.t >= { mediano: 1.1, grande: 2.6, fin: 1.6 }[e.tipo]) this.efecto = null;
    }
    const g = this.g;
    g.drawImage(this.fondo, 0, 0);
    // titulo: normal; en lo grande cambia de color; en la bola perdida se apaga un momento
    let tit = this.titulos.normal;
    if (e?.tipo === "grande") tit = [this.titulos.blanco, this.titulos.cian, this.titulos.normal][Math.floor(e.t * 10) % 3];
    if (e?.tipo === "mediano" && e.t < 0.3) tit = this.titulos.blanco;
    g.globalAlpha = e?.tipo === "fin" && e.t < 1.0 ? 0.35 : gameOver ? 0.6 : 1;
    g.drawImage(tit, 0, this.y0 - 1);
    g.globalAlpha = 1;
    // flamas: tres columnas que parpadean; en lo grande o racha caliente crecen
    const extra = e?.tipo === "grande" || this.calor >= 0.5 ? 1 : 0;
    for (const x of this.antorchas) {
      for (let c = -1; c <= 1; c++) {
        const h = (c === 0 ? 3 : 2) + extra + (Math.random() < 0.5 ? 1 : 0);
        for (let r = 0; r < h; r++) {
          g.fillStyle = r === 0 ? C.oro1 : r < h - 1 ? C.oro2 : C.oro3;
          g.fillRect(x + c, this.yDaily + 3 - r, 1, 1);
        }
      }
    }
    // focos
    const n = this.focos.length;
    this.focos.forEach(([x, y], i) => {
      g.fillStyle = this.foco(i, n, gameOver);
      g.fillRect(x, y, 2, 2);
    });
  }
}
