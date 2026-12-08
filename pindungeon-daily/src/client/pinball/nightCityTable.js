// Reads AGY's map 05 "Night Metropolis" (Mapa3D/mapas/mapa_05_nocturna_fisica.json, from the generator
// generar_mapa_05_nocturna.py; mechanics in MAPA_05_NOCTURNA_MECANICAS.md) and turns it into physics pieces
// with the same shape as leerMesa() of the Gemini table, to use the same engine (tablePhysics.js).
//
// Same scale as Gemini (400 x 760, ball of 10, flippers of 60) and the same x1.28 to physics px.
//
// First stage: the base physics (walls, bumpers, slingshots, targets, flippers, lane gate), the 3
// ramps with their walls, the manifold diverter and two motorized portals (hotel elevator and subway
// tunnel). The other interactive zones of the .md are added later, one by one.
import { K, segmentBox, center, flipperDef, rampWalls, spinnersDe, lidInV, sling } from "./geminiTable.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// a piece "collides" if it rests on the table and is taller than half the ball (same as in the .md)
const onTable = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const WHITE = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;

// passive ramps: the curve, its half width in the generator and where the ball goes when it reaches the top
const RAMPS = {
  domo: { curva: "R1_LeftDomeRamp", halfWidth: 13.5 },
  u: { curva: "R2_CenterUTurnRamp", halfWidth: 13.8 },
  torre: { curva: "R3_RightTowerRamp", halfWidth: 12.5 },
};
const MANIFOLD = [327, 166, 58];

export function readNightCityTable(payload) {
  const pz = payload.piezas;
  const byName = (n) => pz.find((p) => p.nombre === n);
  const c = payload.curvas;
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
    portals: [], // sensors that stop the ball and send it along a motorized rail
    kickout: null,
  };

  for (const p of pz) {
    if (NO_SOLIDS.test(p.nombre)) continue;
    if (p.tipo === "muro" && onTable(p)) {
      mesa.solids.push({ nombre: p.nombre, puntos: segmentBox(p2(p.a), p2(p.b), s(p.grosor)) });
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
      else if (!/^Flipper_/.test(p.nombre)) mesa.solids.push({ nombre: p.nombre, puntos });
    }
  }

  // walls of the low part of the 3 ramps, with a V cap where the ramp already passes over the ball
  for (const [nombre, r] of Object.entries(RAMPS)) {
    const wall = rampWalls(nombre, c[r.curva], r.halfWidth);
    mesa.solids.push(...wall.solids, lidInV(nombre, wall));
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

  // --- rails ---
  // left ramp: goes up to the dome and down the wireform to the left inlane
  mesa.rails.domo = { puntos: [...c.R1_LeftDomeRamp, ...c.R1_LeftDome_ToInlane].map(p3), fin: "mesa", zCost: 0.3 };
  // U ramp and tower ramp: they reach the right manifold and go down the right stack to the right inlane
  // (the diagonal that crossed the table was removed: one wire per side, nothing over the center)
  const descents = ["pila"];
  mesa.rails.u = { puntos: [...c.R2_CenterUTurnRamp, MANIFOLD].map(p3), fin: "diverter", next: descents, zCost: 0.3 };
  mesa.rails.torre = { puntos: [...c.R3_RightTowerRamp, MANIFOLD].map(p3), fin: "diverter", next: descents, zCost: 0.3 };
  // way down from the manifold: the right stack to the right inlane
  mesa.rails.pila = { puntos: [MANIFOLD, ...c.R3_RightStackTop_ToInlane].map(p3), fin: "mesa", zCost: 1 };
  // motorized: they go at a fixed speed, they always arrive
  mesa.rails.hotel = { puntos: [...c.R5_HotelElevator_ToRoofExit, MANIFOLD].map(p3), fin: "diverter", next: descents, motor: 560 };
  mesa.rails.subway = { puntos: c.R6_SubwayVUK_ToRedChute.map(p3), fin: "mesa", motor: 600 };

  // ramp mouths: 10 px before the first point, in the direction of the ramp
  const mouth = (curva) => {
    const [a, b] = [curva[0], curva[1]];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) };
  };
  for (const [nombre, r] of Object.entries(RAMPS)) mesa.rails[nombre].mouth = mouth(c[r.curva]);

  // portals of the interactive zones: the ball stops for a moment and leaves along its motorized rail
  const zone = (id) => payload.zonas_interactivas.find((z) => z.id === id);
  const hotel = zone("hotel_lobby_elevador").entrada;
  const subway = zone("subway_vuk_galeria_roja").entrada;
  mesa.portals.push({ nombre: "hotel", x: s(hotel.x), y: s(hotel.y), r: s(hotel.r), wire: "hotel", wait: 0.25 });
  mesa.portals.push({ nombre: "subway", x: s(subway.x), y: s(subway.y), r: s(subway.r), wire: "subway", wait: 0.45 });

  // safety gates above the outlanes: the ball coming down outside bounces back. Each one takes
  // 2 passes per ball and comes back up with the next one (tablePhysics.js). They lean toward the inlane
  // so the ball does not stay still on top: it slides toward the flipper
  const gate = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: segmentBox(p2(a), p2(b), s(4)) });
  mesa.gates = [gate("leftSide", [23.5, 506], [55.4, 520]), gate("rightSide", [359, 506], [326.6, 520])];

  // the left orbit spinner takes more speed: a full plunge comes back down that orbit, and without it the ball
  // crossed the table into the slingshots at ~1,300 px/s
  mesa.spinners = spinnersDe(payload).map((sp) => (sp.nombre === "Spinner_LeftOrbit" ? { ...sp, brake: 0.55 } : sp));
  return mesa;
}
