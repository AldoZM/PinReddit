// Reads the map pack tables from AGY (Mapa3D/mapas/mapa_02/03/04_*_fisica.json, built with pinball_base.py)
// into the same physics pieces as leerMesa(), for the same engine (tablePhysics.js). These maps share the
// base of map 05 (same piece names) and have plain ramps: each ramp climbs from the table (z < 5) and a
// wireform starts where it ends and drops the ball to an inlane.
import { K, segmentBox, center, flipperDef, rampWalls, spinnersDe, lidInV, sling, CENTER_PEG } from "./geminiTable.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// a piece blocks the ball if it stands on the table and is taller than half the ball
const onTable = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const WHITE = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;
// The outlane drains under the funnel, past the bottom of the inlane divider, but the generator leaves less
// than the ball (20 px) there: 19.4 px between the outlane guide and the divider post, and 20 px between the
// guide and the start of the funnel. A ball in the outlane sat there forever (2300 nudges at (50, 660) in each
// map). In the physics the post does not block (it is still drawn) and the funnel starts 6 px later
const NO_COLLISION = /^Divider_Inlane_(Left|Right)_PostB$/;
const FUNNEL_CLIP = 6;
const clip = (a, b, d) => {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return [a[0] + ((b[0] - a[0]) / l) * d, a[1] + ((b[1] - a[1]) / l) * d];
};
// half width of the ramps in the generators (12.5 to 13.5)
const HALF_WIDTH = 13;

// ramps (start on the table) and the wireform that starts where each one ends, in px of the table
export function mapRamps(curvas) {
  const list = Object.entries(curvas);
  const out = [];
  for (const [nombre, pts] of list) {
    const a = pts[0];
    if (a[2] >= 5) continue;
    const fin = pts[pts.length - 1];
    // the nearest wireform start, up to 40 px away (on map 03 the helix starts 35 px from its ramp)
    const far = ([, q]) => Math.hypot(q[0][0] - fin[0], q[0][1] - fin[1]);
    const descents = list.filter(([n, q]) => n !== nombre && q[0][2] >= 5 && far([n, q]) < 40);
    const descent = descents.sort((x, y) => far(x) - far(y))[0];
    if (descent) out.push({ nombre, climb: pts, descent: descent[1] });
  }
  return out;
}

export function readAgyTable(payload) {
  const pz = payload.piezas;
  const byName = (n) => pz.find((p) => p.nombre === n);
  const mesa = {
    ancho: s(payload.mesa.ancho),
    alto: s(payload.mesa.alto),
    solids: [],
    pegs: [],
    bumpers: [],
    bounces: [],
    slings: [],
    targets: [],
    flipperDefs: [],
    rails: {},
    portals: [],
    kickout: null,
  };

  for (const p of pz) {
    if (NO_SOLIDS.test(p.nombre) || NO_COLLISION.test(p.nombre) || CENTER_PEG.test(p.nombre)) continue;
    if (p.tipo === "muro" && onTable(p)) {
      const a = /^Funnel_(Left|Right)$/.test(p.nombre) ? clip(p.a, p.b, FUNNEL_CLIP) : p.a;
      mesa.solids.push({ nombre: p.nombre, puntos: segmentBox(p2(a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && onTable(p)) {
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
      if (WHITE.test(p.nombre)) {
        const [cx, cy] = center(puntos);
        mesa.targets.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
      }
      else mesa.solids.push({ nombre: p.nombre, puntos });
    } else if (p.tipo === "cilindro" && onTable(p) && p.r >= 2.5) {
      mesa.pegs.push({ nombre: p.nombre, x: s(p.x), y: s(p.y), r: s(p.r) });
    } else if (p.tipo === "cono" && /^Bumper_.*_Skirt$/.test(p.nombre)) {
      mesa.bumpers.push({ nombre: p.nombre.replace(/_Skirt$/, ""), x: s(p.x), y: s(p.y), r: s(p.r1 + 1) });
    } else if (p.tipo === "poligono" && onTable(p)) {
      const puntos = p.puntos.map(p2);
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else if (WHITE.test(p.nombre)) {
        const [cx, cy] = center(puntos);
        mesa.targets.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
      }
      else mesa.solids.push({ nombre: p.nombre, puntos });
    }
  }

  mesa.flipperDefs = [flipperDef(byName("Flipper_Left_Rubber"), false), flipperDef(byName("Flipper_Right_Rubber"), true)];

  const curBall = byName("Pinball_LaunchLane");
  mesa.rBall = s(curBall.r);
  mesa.inicio = { x: s(curBall.x), y: s(curBall.y) };
  const div = byName("LaunchLane_Divider");
  mesa.laneX = s(div.a[0]);
  mesa.upperLane = s(Math.min(div.a[1], div.b[1]));
  const axis = byName("Launch_OneWay_Axle");
  mesa.door = { a: [s(axis.puntos[0][0] + 3), s(axis.puntos[0][1])], b: [s(axis.puntos[1][0]), s(axis.puntos[1][1])] };

  // each ramp: walls where it is low, a V cover where it already passes over the ball, and a rail that climbs
  // it and comes down its wireform to the inlane. Rails are named r1, r2... in the order of the JSON
  mapRamps(payload.curvas).forEach((r, i) => {
    const nombre = `r${i + 1}`;
    const wall = rampWalls(nombre, r.climb, HALF_WIDTH);
    mesa.solids.push(...wall.solids, lidInV(nombre, wall));
    const [a, b] = r.climb;
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    mesa.rails[nombre] = {
      puntos: [...r.climb, ...r.descent].map(p3),
      fin: "mesa",
      zCost: 0.3,
      // mouth: 10 px before the first point, in the direction of the ramp
      mouth: { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) },
    };
  });

  // the right outlane is narrower than the ball (17.4 px between the divider post and the launch lane wall):
  // the ball wedged on top of it (4500 nudges at (350, 540) on map 03). In the physics a slope closes it and
  // sends the ball to the right inlane
  mesa.solids.push({ nombre: "Relleno_OutlaneDerecho", puntos: [p2([338, 546]), p2([359, 528]), p2([359, 548]), p2([338, 548])] });

  // outlane gates, as on map 05 (same base): the ball that goes down the outside bounces back twice per ball
  const gate = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: segmentBox(p2(a), p2(b), s(4)) });
  mesa.gates = [gate("leftSide", [23.5, 506], [55.4, 520]), gate("rightSide", [359, 506], [326.6, 520])];

  mesa.spinners = spinnersDe(payload);
  return mesa;
}
