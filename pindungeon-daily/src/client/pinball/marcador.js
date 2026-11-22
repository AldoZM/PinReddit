// Marcador de matriz de puntos, como el display de una maquina de pinball: 128 x 32 puntos ambar sobre
// negro, con letra de 5 x 7. Arriba: la bola y los mensajes; abajo: la puntuacion en grande.
const COLS = 128;
const ROWS = 32;
const PASO = 4; // px del canvas por punto (el punto mide 3 y deja 1 de separacion)

// letra de 5 x 7: cada renglon es un numero de 5 bits (el bit 4 es la columna de la izquierda)
const LETRA = {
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
};

const conComas = (n) => Math.floor(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");

export class Marcador {
  constructor(canvas) {
    this.canvas = canvas;
    canvas.width = COLS * PASO;
    canvas.height = ROWS * PASO;
    this.g = canvas.getContext("2d");
    this.puntos = new Uint8Array(COLS * ROWS);
    this.mensaje = "";
    this.mensajeHasta = 0;
    this.mostrado = 0; // la puntuacion sube contando, como en las maquinas
  }

  avisar(texto, segundos = 1.6) {
    this.mensaje = texto;
    this.mensajeHasta = performance.now() + segundos * 1000;
  }

  // escribe texto con la letra de 5 x 7 a escala k (1 o 2) desde (x, y) en puntos
  escribir(texto, x, y, k = 1) {
    for (const ch of texto.toUpperCase()) {
      const glifo = LETRA[ch] ?? LETRA[" "];
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 5; c++) {
          if (!(glifo[r] & (16 >> c))) continue;
          for (let dy = 0; dy < k; dy++) {
            for (let dx = 0; dx < k; dx++) {
              const px = x + c * k + dx;
              const py = y + r * k + dy;
              if (px >= 0 && px < COLS && py >= 0 && py < ROWS) this.puntos[py * COLS + px] = 1;
            }
          }
        }
      }
      x += 6 * k;
    }
  }

  ancho(texto, k = 1) {
    return texto.length * 6 * k - k;
  }

  centrar(texto, y, k = 1) {
    this.escribir(texto, Math.round((COLS - this.ancho(texto, k)) / 2), y, k);
  }

  // estado: { score, bola, bolas, gameOver, ayuda }
  dibujar(estado, dt) {
    this.mostrado = estado.score < this.mostrado ? estado.score : Math.min(estado.score, this.mostrado + Math.max(40, (estado.score - this.mostrado) * 8 * dt));
    this.puntos.fill(0);
    const ahora = performance.now();
    if (estado.gameOver) {
      // arriba GAME OVER (parpadea), en medio la puntuacion final y abajo como empezar otra partida
      if (Math.floor(ahora / 600) % 2 === 0) this.centrar("GAME OVER", 0);
      const texto = conComas(estado.score);
      this.centrar(texto, 8, this.ancho(texto, 2) <= COLS ? 2 : 1);
      this.centrar(estado.ayuda, 24);
    } else {
      const arriba = ahora < this.mensajeHasta ? this.mensaje : `BALL ${estado.bola}`;
      this.centrar(arriba, 1);
      const texto = conComas(this.mostrado);
      this.centrar(texto, 11, this.ancho(texto, 2) <= COLS ? 2 : 1);
    }
    // solo se redibuja si cambio algun punto (dibujar los 4096 puntos en cada cuadro costaba fps)
    if (this.anterior && this.anterior.every((v, i) => v === this.puntos[i])) return;
    this.anterior = this.puntos.slice();
    const g = this.g;
    g.fillStyle = "#0b0a12";
    g.fillRect(0, 0, this.canvas.width, this.canvas.height);
    for (let i = 0; i < COLS * ROWS; i++) {
      const x = (i % COLS) * PASO;
      const y = Math.floor(i / COLS) * PASO;
      g.fillStyle = this.puntos[i] ? "#feae34" : "#24180f";
      g.fillRect(x, y, PASO - 1, PASO - 1);
    }
  }
}
