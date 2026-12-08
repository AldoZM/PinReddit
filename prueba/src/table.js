// TECH TEST (to be thrown away): generic layout of a small table to measure three.js + planck.js on Reddit.
// It is not the game's table: the real table is designed later, our own (not a copy of another machine).
// Coordinates in table px, like PinDungeon: x to the right, y toward the player (down), z up.
// 512 x 896, 32 px walls.

export const TABLE_W = 512;
export const TABLE_H = 896;
export const WALL = 32;
export const LANE_X = 448; // launch lane divider

function arc(cx, cy, r, a0, a1, n) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const a = a0 + (a1 - a0) * (i / n);
    pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
  }
  return pts;
}

// Walls as polylines [[x, y], ...]; each one becomes a physics chain and a 3D wall.
export const WALLS = [
  // outline: left, top-left arch, roof, top-right arch, right
  [
    [32, 700],
    [32, 120],
    ...arc(120, 120, 88, Math.PI, Math.PI * 1.5, 8).slice(1),
    [392, 32],
    ...arc(392, 120, 88, -Math.PI / 2, 0, 8).slice(1),
    [480, 880],
  ],
  // launch lane divider
  [
    [LANE_X, 860],
    [LANE_X, 210],
  ],
  // launch lane floor
  [
    [LANE_X, 870],
    [480, 870],
  ],
  // flipper funnels (inlanes): they end on the line of the face of the resting flipper, tangent to
  // its base, so the ball passes from the funnel to the flipper without a step (before it stayed in a valley)
  [
    [32, 700],
    [145.3, 772.9],
  ],
  [
    [LANE_X, 700],
    [334.7, 772.9],
  ],
];

// Height of each wall in px (the outline ones are tall; the divider and the funnels, low)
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

// Wire rail: a ramp that starts where the right flipper's shots arrive, goes up, crosses over
// the left bumper and comes down the left side to the left inlane (it sends the ball back to the left
// flipper). Control points (x, y, z) in px; the ball goes along the center line.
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
  gauge: 9, // half the distance between the two wires
};
