// Reads the Gemini table (table_gemini.json, exported from Mapa3D/generar_mapa_pinball.py by
// Mapa3D/exportar_fisica.py) and turns it into physics pieces. It uses nothing from the browser (runs in Node).
//
// Scale: the Gemini table is 400 x 760 px with a ball of radius 10 and flippers of 60. It is scaled x1.28 so
// the ball (12.8) and the flippers (76.8) end up PinDungeon's size (12 and 76): that way the physics
// numbers already measured work as they are. Everything that comes out of here is in physics px (x1.28).

import { RailPath } from "./rail.js";

export const K = 1.28;

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// a piece "collides" if it rests on the table and is taller than half the ball
const onTable = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Corner_Spandrel_|Cabinet_|MissionBank_|Lockdown|Apron_Wing_.*_Trim)/;

// rectangle of a wall (segment with thickness) as 4 points
export function segmentBox(a, b, grosor) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const len = Math.hypot(dx, dy) || 1;
  const nx = (-dy / len) * (grosor / 2);
  const ny = (dx / len) * (grosor / 2);
  return [
    [a[0] + nx, a[1] + ny],
    [b[0] + nx, b[1] + ny],
    [b[0] - nx, b[1] - ny],
    [a[0] - nx, a[1] - ny],
  ];
}

// spinners of the JSON (all tables): position, width and angle in game px; the engine gives them a sensor
export function spinnersDe(payload) {
  return payload.piezas
    .filter((p) => p.tipo === "spinner")
    .map((p) => ({ nombre: p.nombre, x: s(p.x), y: s(p.y), z: s(p.z ?? 20), ancho: s(p.ancho ?? 22), angulo: p.angulo ?? 0 }));
}

export function center(pts) {
  const n = pts.length;
  return [pts.reduce((t, p) => t + p[0], 0) / n, pts.reduce((t, p) => t + p[1], 0) / n];
}

// flipper: Gemini's outline is half a turn around the axle and half around the tip
export function flipperDef(rubber, rightSide) {
  const pts = rubber.puntos;
  const m = pts.length / 2;
  const axis = [(pts[0][0] + pts[m - 1][0]) / 2, (pts[0][1] + pts[m - 1][1]) / 2];
  const tip = [(pts[m][0] + pts[pts.length - 1][0]) / 2, (pts[m][1] + pts[pts.length - 1][1]) / 2];
  const rAxis = Math.hypot(pts[0][0] - pts[m - 1][0], pts[0][1] - pts[m - 1][1]) / 2;
  const rTip = Math.hypot(pts[m][0] - pts[pts.length - 1][0], pts[m][1] - pts[pts.length - 1][1]) / 2;
  const span = Math.hypot(tip[0] - axis[0], tip[1] - axis[1]);
  // rest angle of the flipper: down and toward the center (Gemini puts it at 30 degrees)
  const atRest = Math.atan2(tip[1] - axis[1], Math.abs(tip[0] - axis[0]));
  return { x: s(axis[0]), y: s(axis[1]), span: s(span), rAxis: s(rAxis), rTip: s(rTip), atRest, right: rightSide };
}

// Physics fixes to the Gemini table, each with its reason (measured with tools/sim_table.mjs).
// Things that do not show in the 3D model but get the ball stuck in play: they should go to Gemini so
// it fixes them in the generator, and then be removed from here.
export const SETTINGS = {
  // posts that do not collide (they are still drawn)
  noCollision: {
    // support of the left ramp: leaves 19.5 px to the left wall and the ball is 20; the ball fell into
    // the gap and did not come out (93 stuck in 100 launches at (34, 208))
    R1_Pillar_4: "19.5 px gap to the left wall: gets the ball stuck",
    // slingshot corner posts: with the inlane divider post they left 18.5 px and the ball
    // did not get into the inlane (stuck at (74, 605) and (326, 605)). The slingshot rubber still collides
    Slingshot_Left_Post_1: "leaves 18.5 px to the inlane divider",
    Slingshot_Left_Post_2: "inner corner of the rubber",
    Slingshot_Left_Post_3: "bottom corner of the rubber",
    Slingshot_Right_Post_1: "leaves 18.5 px to the inlane divider",
    Slingshot_Right_Post_2: "inner corner of the rubber",
    Slingshot_Right_Post_3: "bottom corner of the rubber",
  },
  // walls with another shape in the physics
  shape: {
    // funnels: Gemini ends them at the center of the flipper axle, and the axle (r 8.5) sticks out 5 px over the
    // funnel face; the ball stayed on that step (stuck at (121, 667) and (279, 667)). In the physics
    // the funnel ends tangent to the top face of the resting flipper, as in the tech test
    Funnel_Left: { a: [62, 655], b: [131.0, 680.3], grosor: 6 },
    Funnel_Right: { a: [338, 655], b: [269.0, 680.3], grosor: 6 },
    // slingshots: their bottom corner was 20 px from the funnel (the size of the ball) and the ball got cradled
    // coming down from the inlane (stuck at (100, 655)). In the physics that corner goes up 6 px
    Slingshot_Left_Rubber: [
      [88, 608],
      [122, 608],
      [105, 640],
    ],
    Slingshot_Right_Rubber: [
      [278, 608],
      [312, 608],
      [295, 640],
    ],
    // flat roof of the right chute: the ball fell on top and stayed still at (352, 287). In the physics the
    // top goes down 8 px to the left so the ball slides off
    RightChute_RoofWall: [
      [327, 297],
      [368, 289],
      [368, 303],
      [327, 303],
    ],
  },
};

// Pieces of the model taken out of the game (physics and drawing). The generator still makes them.
// Medal_1..3: the three gold medals above the left flipper got in the way (Aldo, 2026-11-28)
// CenterPost_*: the rubber post between the flippers left 12 px on each side of a 20 px ball, so the ball
// never drained through the middle (Aldo, 2026-12-06). Same post in maps 02, 03, 04 and 06
export const CENTER_PEG = /^CenterPost_/;
export const REMOVED = /^(Medal_\d_|CenterPost_)/;

// Fills that exist only in the physics: dead-end pockets where the ball fell and never came out.
export const FILLS = [
  // between the column of right hazards (x 339), the lane divider (x 362) and the chute roof (y 300)
  // there was a 23 px channel open only upward: the ball coming down against the divider fell to the bottom and
  // did not come out (1585 nudges at (350, 280)). It is filled with a ramp that sends it above the hazards
  { nombre: "Relleno_BolsaHazardsDerechos", puntos: [[339, 241], [362, 190], [362, 300], [339, 300]] },
];

export function readTable(payload) {
  const pz = payload.piezas;
  const byName = (n) => pz.find((p) => p.nombre === n);
  const mesa = {
    ancho: s(payload.mesa.ancho),
    alto: s(payload.mesa.alto),
    solids: [], // poligonos convexos [[x, y], ...]
    pegs: [], // { x, y, r }
    bumpers: [],
    bounces: [], // rubber polygons (strong bounce)
    slings: [], // { puntos, borde: [a, b], normal: [nx, ny] }
    targets: [], // { nombre, puntos }
    flipperDefs: [],
    rails: {},
  };

  for (const p of pz) {
    if (NO_SOLIDS.test(p.nombre) || SETTINGS.noCollision[p.nombre] || REMOVED.test(p.nombre)) continue;
    const f = SETTINGS.shape[p.nombre];
    if (f) {
      const puntos = Array.isArray(f) ? f.map(p2) : segmentBox(p2(f.a), p2(f.b), s(f.grosor));
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else mesa.solids.push({ nombre: p.nombre, puntos });
    } else if (p.tipo === "muro" && onTable(p) && !/Rail$/.test(p.nombre)) {
      mesa.solids.push({ nombre: p.nombre, puntos: segmentBox(p2(p.a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && onTable(p)) {
      // each stretch is a box and each joint a post of the same thickness, with no gaps between stretches
      for (let i = 0; i < p.puntos.length - 1; i++) {
        mesa.solids.push({ nombre: p.nombre, puntos: segmentBox(p2(p.puntos[i]), p2(p.puntos[i + 1]), s(p.grosor)) });
        if (i > 0) mesa.pegs.push({ x: s(p.puntos[i][0]), y: s(p.puntos[i][1]), r: s(p.grosor / 2) });
      }
    } else if (p.tipo === "caja" && onTable(p)) {
      const puntos = [
        [s(p.x0), s(p.y0)],
        [s(p.x1), s(p.y0)],
        [s(p.x1), s(p.y1)],
        [s(p.x0), s(p.y1)],
      ];
      if (/^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base)$/.test(p.nombre)) {
        const [cx, cy] = center(puntos);
        mesa.targets.push({ nombre: p.nombre.replace(/_(Body|Base)$/, ""), puntos, cx, cy });
      }
      else mesa.solids.push({ nombre: p.nombre, puntos });
    } else if (p.tipo === "cilindro" && onTable(p) && p.r >= 2.5) {
      mesa.pegs.push({ nombre: p.nombre, x: s(p.x), y: s(p.y), r: s(p.r) });
    } else if (p.tipo === "cono" && /^Bumper_.*_Skirt$/.test(p.nombre)) {
      mesa.bumpers.push({ nombre: p.nombre.replace(/_Skirt$/, ""), x: s(p.x), y: s(p.y), r: s(p.r1 + 1) });
    } else if (p.tipo === "poligono" && onTable(p)) {
      const puntos = p.puntos.map(p2);
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else if (/^Rebound_.*_Rubber$/.test(p.nombre)) mesa.bounces.push(puntos);
      else mesa.solids.push({ nombre: p.nombre, puntos });
    }
  }

  for (const r of FILLS) mesa.solids.push({ nombre: r.nombre, puntos: r.puntos.map(p2) });
  // sides of the low part of both ramps (13.5 px from the center, where the entrance posts are)
  const r1 = rampWalls("R1_LeftRamp", payload.curvas.ramp1_ctrl, 13.5);
  const rc = rampWalls("CryptRamp", payload.curvas.crypt_ramp_ctrl, 13.5);
  mesa.solids.push(...r1.solids, ...rc.solids, lidInV("CryptRamp", rc));
  // The low part of the left ramp sits above the left aisle: between the table wall (x 23.5)
  // and the side of the ramp there are 13.5 px for a ball of 20, a dead end (25 nudges at
  // (30, 470)). It is filled with a slope that sends the ball to the right, under the high part of
  // the ramp, toward the table. For Gemini: separate the ramp's entrance from the left aisle.
  const rightEnd = r1.rightSide[r1.rightSide.length - 1];
  const der540 = r1.rightSide.reduce((m, q) => (Math.abs(q[1] - 540) < Math.abs(m[1] - 540) ? q : m));
  mesa.solids.push({
    nombre: "Relleno_PasilloBajoRampaIzquierda",
    puntos: [[23.5, rightEnd[1] - 40], [rightEnd[0] + 2, rightEnd[1]], der540, [23.5, 566]].map(p2),
  });

  mesa.flipperDefs = [flipperDef(byName("Flipper_Left_Rubber"), false), flipperDef(byName("Flipper_Right_Rubber"), true)];

  const curBall = byName("Pinball_LaunchLane");
  mesa.rBall = s(curBall.r);
  mesa.inicio = { x: s(curBall.x), y: s(curBall.y) };

  const div = byName("LaunchLane_Divider");
  mesa.laneX = s(div.a[0]); // to the right of this is the launcher lane
  mesa.upperLane = s(Math.min(div.a[1], div.b[1]));
  // one-way gate above the lane: the ball goes up, does not come back
  const axis = byName("Launch_OneWay_Axle");
  // in the physics it starts 3 px inside the lane: against the divider post it cradled the ball coming down
  // outside the lane (stuck at (356, 99))
  mesa.door = { a: [s(axis.puntos[0][0] + 3), s(axis.puntos[0][1])], b: [s(axis.puntos[1][0]), s(axis.puntos[1][1])] };

  const k = byName("Kickout_OuterRing");
  mesa.kickout = { x: s(k.x), y: s(k.y), r: s(k.r0) };

  // rails with height: the ball leaves the flat physics at the mouth and gets it back at the end
  const c = payload.curvas;
  const zb = payload.niveles.balcon;
  const zc = payload.niveles.cripta;
  // left ramp -> crosses the balcony (over the north bridge of the hole) -> rail 2 -> right kickout
  const balcon = [
    [104, 150, zb],
    [124, 122, zb],
    [160, 115, zb],
    [240, 115, zb],
    [310, 115, zb],
  ];
  mesa.rails.balcon = { puntos: [...c.ramp1_ctrl, ...balcon, ...c.R2_BalconyToKickout].map(p3), fin: "kickout" };
  // crypt ramp -> the lock of the raised chamber (waits) -> rail 3 or rail 4 to the inlanes
  // the lock sits 3 px above the deck: Gemini's rails 3 and 4 start 2 px higher than the deck,
  // and a ball leaving the lock slowly did not climb that step
  const lock = [278, 384, zc + 3];
  mesa.rails.cripta = { puntos: [...c.crypt_ramp_ctrl, [278, 402, zc + 2], lock].map(p3), fin: "lock" };
  mesa.rails.r3 = { puntos: [lock, [262, 386, zc + 1], ...c.R3_CrossTable_ToLeftInlane].map(p3), fin: "mesa", comeback: "lock" };
  mesa.rails.r4 = { puntos: [lock, [296, 392, zc + 1], ...c.R4_CryptToRightInlane].map(p3), fin: "mesa", comeback: "lock" };
  // mouths: a little before the entrance posts, so the ball gets in without hitting them
  const mouth = (curva) => {
    const [a, b] = [curva[0], curva[1]];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) };
  };
  mesa.rails.balcon.mouth = mouth(c.ramp1_ctrl);
  // the balcony mouth sits low by the left inlane and the ramp climbs the whole side: a good shot (min, px/s
  // along the ramp) rides a lift at a fixed speed up to the balcony level, then rolls on by itself
  mesa.rails.balcon.elevator = { min: s(90), v: s(600), untilZ: s(zb) - 1 };
  mesa.spinners = spinnersDe(payload);
  mesa.rails.cripta.mouth = mouth(c.crypt_ramp_ctrl);

  return mesa;
}

// Side walls of the low part of a ramp: from the mouth to where the deck is above the
// ball (below that height the ball on the floor cannot pass under the ramp). So a ball going along
// the floor hits the side of the ramp instead of crossing it; the ramp is only entered through the mouth.
// In Gemini px: the ball is 20 tall and the deck is 4 thick.
const FREE_HEIGHT = 26;
export function rampWalls(nombre, ctrl, halfWidth) {
  const path = new RailPath(ctrl);
  const sides = [[], []];
  let fin = null;
  for (let d = 0; d <= path.length; d += 5) {
    const { p, t } = path.at(d);
    const n = Math.hypot(t[0], t[1]) || 1;
    const nx = -t[1] / n;
    const ny = t[0] / n;
    sides[0].push([p[0] + nx * halfWidth, p[1] + ny * halfWidth]);
    sides[1].push([p[0] - nx * halfWidth, p[1] - ny * halfWidth]);
    fin = { p, t: [t[0] / n, t[1] / n] };
    if (p[2] > FREE_HEIGHT) break;
  }
  const solids = [];
  for (const whichSide of sides) {
    for (let i = 0; i < whichSide.length - 1; i++) solids.push({ nombre: `${nombre}_ParedFisica`, puntos: segmentBox(p2(whichSide[i]), p2(whichSide[i + 1]), s(3)) });
  }
  // ladoIzq/ladoDer: the sides sorted by x; fin: the center and the direction where the ramp is already high
  const [leftSide, rightSide] = sides[0][sides[0].length - 1][0] < sides[1][sides[1].length - 1][0] ? sides : [sides[1], sides[0]];
  return { solids, leftSide, rightSide, fin };
}

// "V" cap at the high end of the walls: the ball coming from above (passing under the ramp)
// slides to one side instead of getting onto the floor of the low part of the ramp
export function lidInV(nombre, r) {
  const a = r.leftSide[r.leftSide.length - 1];
  const b = r.rightSide[r.rightSide.length - 1];
  const tip = [(a[0] + b[0]) / 2 + r.fin.t[0] * 12, (a[1] + b[1]) / 2 + r.fin.t[1] * 12];
  return { nombre: `${nombre}_TapaFisica`, puntos: [a, tip, b].map(p2) };
}

// slingshot: the rubber side is the one facing the center of the table; only that side kicks
export function sling(puntos) {
  const c = center(puntos);
  let best = null;
  for (let i = 0; i < puntos.length; i++) {
    const a = puntos[i];
    const b = puntos[(i + 1) % puntos.length];
    let nx = b[1] - a[1];
    let ny = -(b[0] - a[0]);
    const n = Math.hypot(nx, ny);
    nx /= n;
    ny /= n;
    const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if ((m[0] - c[0]) * nx + (m[1] - c[1]) * ny < 0) {
      nx = -nx;
      ny = -ny;
    }
    const towardCenter = nx * Math.sign(200 * K - c[0]);
    if (!best || towardCenter > best.towardCenter) best = { edge: [a, b], normal: [nx, ny], towardCenter };
  }
  return { puntos, edge: best.edge, normal: best.normal };
}
