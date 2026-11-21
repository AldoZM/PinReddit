// PRUEBA TECNICA (se tira): acomodo generico de una mesa chica para medir three.js + planck.js en Reddit.
// No es la mesa del juego: la mesa real se disena despues, propia (no copia de otra maquina).
// Coordenadas en px de la mesa, como PinDungeon: x a la derecha, y hacia el jugador (abajo), z hacia arriba.
// 512 x 896, muros de 32 px.

export const TABLE_W = 512;
export const TABLE_H = 896;
export const WALL = 32;
export const LANE_X = 448; // divisor del carril de lanzamiento

function arc(cx, cy, r, a0, a1, n) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const a = a0 + (a1 - a0) * (i / n);
    pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
  }
  return pts;
}

// Muros como polilineas [[x, y], ...]; cada una se vuelve una cadena de fisica y un muro 3D.
export const WALLS = [
  // contorno: izquierda, arco de arriba a la izquierda, techo, arco de arriba a la derecha, derecha
  [
    [32, 700],
    [32, 120],
    ...arc(120, 120, 88, Math.PI, Math.PI * 1.5, 8).slice(1),
    [392, 32],
    ...arc(392, 120, 88, -Math.PI / 2, 0, 8).slice(1),
    [480, 880],
  ],
  // divisor del carril de lanzamiento
  [
    [LANE_X, 860],
    [LANE_X, 210],
  ],
  // piso del carril de lanzamiento
  [
    [LANE_X, 870],
    [480, 870],
  ],
  // embudos de las paletas (inlanes): terminan sobre la linea de la cara de la paleta en reposo, tangente a
  // su base, para que la bola pase del embudo a la paleta sin escalon (antes se quedaba en un valle)
  [
    [32, 700],
    [145.3, 772.9],
  ],
  [
    [LANE_X, 700],
    [334.7, 772.9],
  ],
];

// Altura de cada muro en px (los del contorno son altos; el divisor y los embudos, bajos)
export const WALL_HEIGHTS = [44, 28, 16, 20, 20];

export const BUMPERS = [
  { x: 170, y: 300 },
  { x: 310, y: 300 },
  { x: 240, y: 410 },
];

export const FLIPPERS = [
  { x: 152, y: 790, right: false },
  { x: 328, y: 790, right: true },
];

export const BALL_START = { x: 464, y: 850 };

// Riel de alambre: una rampa que sale de donde llegan los tiros de la paleta derecha, sube, cruza por encima
// del bumper izquierdo y baja por el lado izquierdo hasta la inlane izquierda (regresa la bola a la paleta
// izquierda). Puntos de control (x, y, z) en px; la bola va por la linea central.
export const RAIL = {
  mouth: { x: 180, y: 520, r: 18 },
  points: [
    [180, 530, 0],
    [176, 470, 10],
    [166, 400, 28],
    [150, 330, 44],
    [120, 282, 52],
    [84, 300, 50],
    [64, 380, 40],
    [56, 480, 26],
    [56, 580, 12],
    [60, 650, 2],
    [66, 690, 0],
  ],
  gauge: 9, // mitad de la distancia entre los dos alambres
};
