// Marcador de matriz de puntos, como el display de una maquina de pinball: 128 x 32 puntos ambar sobre
// negro, con letra de 5 x 7. Arriba: la bola y los mensajes; abajo: la puntuacion en grande. Cuando la
// bola le pega a algo, sale una animacion segun lo importante que sea (ver PRIORIDAD).
const COLS = 128;
const ROWS = 32;
const PASO = 4; // px del canvas por punto (el punto mide 3 y deja 1 de separacion)

// letra de 5 x 7: cada renglon es un numero de 5 bits (el bit 4 es la columna de la izquierda)
export const LETRA = {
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

export const conComas = (n) => Math.floor(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");

// Animaciones por nivel, como en las maquinas reales:
//   chico    (bumper, blanco): "+100" que sube en la esquina; no interrumpe nada
//   mediano  (entrar a rampa, riel, kickout): 1 s con nombre y puntos
//   grande   (lock de la cripta, balcon): 2.6 s de pantalla completa
//   fin      (bola perdida) y gameover
// Una animacion nueva solo reemplaza a la que corre si tiene la misma prioridad o mas.
const PRIORIDAD = { mediano: 1, grande: 2, fin: 3, gameover: 3 };
const DURACION = { mediano: 1.1, grande: 2.6, fin: 1.7, gameover: 1.4 };

// dibujos de 9 x 9 para las animaciones grandes
const DIBUJOS = {
  calavera: ["..#####..", ".#######.", "#########", "##..#..##", "##..#..##", "#########", ".###.###.", "..#####..", "..#.#.#.."],
  estrella: ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", "..##.##..", ".##...##.", "##.....##"],
};

const salida = (t) => 1 - (1 - t) ** 3; // arranca rapido y frena
function rebote(t) {
  // cae y rebota dos veces (curva clasica de "bounce")
  if (t < 1 / 2.75) return 7.5625 * t * t;
  if (t < 2 / 2.75) return 7.5625 * (t -= 1.5 / 2.75) * t + 0.75;
  if (t < 2.5 / 2.75) return 7.5625 * (t -= 2.25 / 2.75) * t + 0.9375;
  return 7.5625 * (t -= 2.625 / 2.75) * t + 0.984375;
}

export class Marcador {
  constructor(canvas) {
    this.canvas = canvas;
    canvas.width = COLS * PASO;
    canvas.height = ROWS * PASO;
    this.g = canvas.getContext("2d");
    this.puntos = new Uint8Array(COLS * ROWS);
    this.anterior = null;
    this.mensaje = "";
    this.mensajeHasta = 0;
    this.mostrado = 0; // la puntuacion sube contando, como en las maquinas
    this.anim = null; // la animacion que ocupa la pantalla
    this.chico = null; // el "+100" de la esquina
    this.best = 0; // personal best for the bottom progress bar
  }

  setBest(n) {
    this.best = Math.max(0, Math.floor(n || 0));
  }

  avisar(texto, segundos = 1.6) {
    this.mensaje = texto;
    this.mensajeHasta = performance.now() + segundos * 1000;
  }

  // tipo: chico | mediano | grande | fin | gameover. datos: { texto, titulo, sub, puntos, dibujo }
  animar(tipo, datos = {}) {
    if (tipo === "chico") {
      if (!this.anim || this.anim.tipo === "mediano") this.chico = { texto: datos.texto, t: 0 };
      return;
    }
    if (this.anim && PRIORIDAD[tipo] < PRIORIDAD[this.anim.tipo]) return;
    this.anim = { tipo, t: 0, ...datos };
    this.chico = null;
  }

  // --- puntos ---------------------------------------------------------------------------------------------
  punto(x, y, v = 1) {
    x = Math.round(x);
    y = Math.round(y);
    if (x >= 0 && x < COLS && y >= 0 && y < ROWS) this.puntos[y * COLS + x] = v;
  }

  borrar(x, y, w, h) {
    for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) this.punto(i, j, 0);
  }

  // escribe texto con la letra de 5 x 7 a escala k (1 o 2) desde (x, y) en puntos; v = 0 apaga
  escribir(texto, x, y, k = 1, v = 1) {
    for (const ch of texto.toUpperCase()) {
      const glifo = LETRA[ch] ?? LETRA[" "];
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 5; c++) {
          if (!(glifo[r] & (16 >> c))) continue;
          for (let dy = 0; dy < k; dy++) for (let dx = 0; dx < k; dx++) this.punto(x + c * k + dx, y + r * k + dy, v);
        }
      }
      x += 6 * k;
    }
  }

  ancho(texto, k = 1) {
    return texto.length * 6 * k - k;
  }

  // la escala mas grande que cabe (2 o 1)
  escala(texto) {
    return this.ancho(texto, 2) <= COLS - 4 ? 2 : 1;
  }

  centrar(texto, y, k = 1, v = 1) {
    this.escribir(texto, Math.round((COLS - this.ancho(texto, k)) / 2), y, k, v);
  }

  dibujo(nombre, cx, cy, k = 1) {
    const filas = DIBUJOS[nombre];
    const x0 = Math.round(cx - (filas[0].length * k) / 2);
    const y0 = Math.round(cy - (filas.length * k) / 2);
    filas.forEach((fila, r) => {
      for (let c = 0; c < fila.length; c++) {
        if (fila[c] !== "#") continue;
        for (let dy = 0; dy < k; dy++) for (let dx = 0; dx < k; dx++) this.punto(x0 + c * k + dx, y0 + r * k + dy);
      }
    });
  }

  aro(cx, cy, radio) {
    const n = Math.max(16, Math.floor(radio * 7));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      this.punto(cx + Math.cos(a) * radio, cy + Math.sin(a) * radio);
    }
  }

  // --- pantallas ------------------------------------------------------------------------------------------
  normal(estado, ahora) {
    // ball waiting in the lane: every 2.5 s the top line tells a new player how to launch
    const pista = estado.enCarril && Math.floor(ahora / 2500) % 2 === 1 ? (estado.tactil ? "HOLD RIGHT" : "HOLD TO LAUNCH") : `BALL ${estado.bola}`;
    const arriba = ahora < this.mensajeHasta ? this.mensaje : pista;
    this.centrar(arriba, 1);
    const texto = conComas(this.mostrado);
    this.centrar(texto, 11, this.ancho(texto, 2) <= COLS ? 2 : 1);
    const c = this.chico;
    if (c) {
      // sube de la fila 8 a la 1 y parpadea antes de irse
      const y = 8 - 7 * salida(Math.min(1, c.t / 0.25));
      if (c.t < 0.4 || Math.floor(c.t * 20) % 2 === 0) this.escribir(c.texto, COLS - this.ancho(c.texto) - 1, y);
    }
    if (this.best > 0) {
      const X0 = 4;
      const ANCHO = 120;
      const superado = estado.score > this.best;
      const llenos = Math.round(Math.min(1, estado.score / this.best) * ANCHO);
      this.punto(X0, 30);
      this.punto(X0 + ANCHO - 1, 30);
      if (!superado || Math.floor(ahora / 140) % 2 === 0) {
        for (let i = 0; i < llenos; i++) {
          this.punto(X0 + i, 30);
          this.punto(X0 + i, 31);
        }
      }
    }
  }

  // power screen while charging: title, 100 columns (1 per percent), band marks and 0 / 50 / 100
  potencia(c, ahora) {
    let titulo = `POWER ${String(c.pct).padStart(3, " ")}%`;
    if (c.pct >= 100) titulo = Math.floor(ahora / 90) % 2 === 0 ? "MAX POWER!" : "";
    else if (c.enFranja) titulo = "SKILL SHOT!";
    if (titulo) this.centrar(titulo, 1);
    const X0 = 14; // first of the 100 columns (14..113)
    const Y0 = 13; // bar rows 13..20
    const ALTO = 8;
    for (let x = X0 - 2; x <= X0 + 101; x++) {
      this.punto(x, Y0 - 2);
      this.punto(x, Y0 + ALTO + 1);
    }
    for (let y = Y0 - 2; y <= Y0 + ALTO + 1; y++) {
      this.punto(X0 - 2, y);
      this.punto(X0 + 101, y);
    }
    // inside the band the filled part blinks fast (the display has one color)
    const llenas = c.enFranja && Math.floor(ahora / 60) % 2 === 1 ? 0 : c.pct;
    for (let i = 0; i < llenas; i++) for (let y = Y0; y < Y0 + ALTO; y++) this.punto(X0 + i, y);
    if (c.franja) {
      for (const p of [c.franja.min, c.franja.max]) {
        const x = X0 + Math.round(p * 100) - 1;
        this.punto(x - 1, Y0 - 4);
        this.punto(x, Y0 - 4);
        this.punto(x + 1, Y0 - 4);
        this.punto(x, Y0 - 3);
      }
    }
    this.escribir("0", X0 - 2, 24);
    this.centrar("50", 24);
    this.escribir("100", X0 + 102 - this.ancho("100"), 24);
  }

  pantallaGameOver(estado, ahora) {
    // arriba GAME OVER (parpadea), en medio la puntuacion final y abajo como empezar otra partida
    if (Math.floor(ahora / 600) % 2 === 0) this.centrar("GAME OVER", 0);
    const texto = conComas(estado.score);
    this.centrar(texto, 8, this.ancho(texto, 2) <= COLS ? 2 : 1);
    this.centrar(estado.ayuda, 24);
  }

  // rayas que se abren desde el centro, el nombre entra de la derecha y abajo los puntos
  mediano(a) {
    const t = a.t;
    if (t > DURACION.mediano - 0.15 && Math.floor(t * 30) % 2) return; // parpadea al salir
    const medio = Math.min(COLS / 2, (t / 0.15) * (COLS / 2));
    for (let x = COLS / 2 - medio; x < COLS / 2 + medio; x++) {
      this.punto(x, 0);
      this.punto(x, ROWS - 1);
    }
    const k = this.escala(a.titulo);
    const x0 = Math.round((COLS - this.ancho(a.titulo, k)) / 2);
    const x = x0 + (COLS - x0) * (1 - salida(Math.min(1, t / 0.2)));
    const y = a.sub ? (k === 2 ? 4 : 8) : k === 2 ? 9 : 12;
    this.escribir(a.titulo, x, y, k);
    if (a.sub && t > 0.25) this.centrar(a.sub, 22);
  }

  // destellos, aros con el dibujo, el titulo letra por letra y los puntos contando
  grande(a) {
    const t = a.t;
    if (t < 0.3) {
      if (Math.floor(t / 0.05) % 2 === 0) this.puntos.fill(1);
      return;
    }
    if (t < 1.6) {
      const r = (t - 0.3) * 90;
      for (const radio of [r, r - 22, r - 44]) if (radio > 2) this.aro(COLS / 2, ROWS / 2, radio);
      if (t < 0.8) {
        this.borrar(COLS / 2 - 11, ROWS / 2 - 11, 22, 22);
        this.dibujo(a.dibujo, COLS / 2, ROWS / 2, 2);
      } else {
        const n = Math.min(a.titulo.length, Math.floor((t - 0.8) / 0.06) + 1);
        const k = this.escala(a.titulo);
        const x0 = Math.round((COLS - this.ancho(a.titulo, k)) / 2);
        const y0 = k === 2 ? 9 : 12;
        this.borrar(x0 - 2, y0 - 2, this.ancho(a.titulo, k) + 4, 7 * k + 4);
        this.escribir(a.titulo.slice(0, n), x0, y0, k);
      }
      return;
    }
    // ultima parte: titulo chico arriba, puntos grandes contando y chispas
    this.centrar(a.titulo, 1);
    const p = Math.round(a.puntos * Math.min(1, (t - 1.6) / 0.6));
    const texto = `+${conComas(p)}`;
    this.centrar(texto, 11, this.ancho(texto, 2) <= COLS ? 2 : 1);
    for (let i = 0; i < 14; i++) this.punto(Math.random() * COLS, Math.random() * ROWS);
  }

  // BALL LOST cae, rebota y luego se va por abajo
  fin(a) {
    const t = a.t;
    const k = 2;
    let y;
    if (t < 0.6) y = -14 + 23 * rebote(t / 0.6);
    else if (t < 1.2) y = 9;
    else y = 9 + 40 * ((t - 1.2) / 0.5) ** 2;
    this.centrar(a.titulo, y, k);
  }

  // cortina de izquierda a derecha y GAME OVER en negativo
  gameover(a) {
    const t = a.t;
    const hasta = Math.min(COLS, (t / 0.5) * COLS);
    for (let x = 0; x < hasta; x++) for (let y = 0; y < ROWS; y++) this.punto(x, y);
    if (t > 0.5) this.centrar("GAME OVER", 9, 2, 0);
  }

  // estado: { score, bola, gameOver, ayuda, enCarril, tactil, carga }
  dibujar(estado, dt) {
    this.mostrado = estado.score < this.mostrado ? estado.score : Math.min(estado.score, this.mostrado + Math.max(40, (estado.score - this.mostrado) * 8 * dt));
    this.puntos.fill(0);
    const ahora = performance.now();
    if (this.anim) {
      this.anim.t += dt;
      if (this.anim.t >= DURACION[this.anim.tipo]) this.anim = null;
    }
    if (this.chico) {
      this.chico.t += dt;
      if (this.chico.t > 0.6) this.chico = null;
    }
    if (this.anim) this[this.anim.tipo](this.anim);
    else if (estado.gameOver) this.pantallaGameOver(estado, ahora);
    else if (estado.carga?.cargando) this.potencia(estado.carga, ahora);
    else this.normal(estado, ahora);
    this.pintar();
  }

  // solo se pintan los puntos que cambiaron (pintar los 4096 en cada cuadro costaba fps)
  pintar() {
    const g = this.g;
    if (!this.anterior) {
      g.fillStyle = "#0b0a12";
      g.fillRect(0, 0, this.canvas.width, this.canvas.height);
      this.anterior = new Uint8Array(COLS * ROWS).fill(2);
    }
    for (const v of [1, 0]) {
      g.fillStyle = v ? "#feae34" : "#24180f";
      for (let i = 0; i < COLS * ROWS; i++) {
        if (this.puntos[i] !== v || this.anterior[i] === v) continue;
        g.fillRect((i % COLS) * PASO, Math.floor(i / COLS) * PASO, PASO - 1, PASO - 1);
      }
    }
    this.anterior.set(this.puntos);
  }
}
