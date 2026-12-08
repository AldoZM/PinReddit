// Dedicated physics loader for Mapa 06: Grand Piano / Sala Sinfonica
// (Mapa3D/mapas/mapa_06_piano_fisica.json, documented in MAPA_06_PIANO_MECANICAS.md).
// Reads walls, posts, bumpers (Treble/Alto/Bass), targets, flippers, 4 playable ramps
// paired with their 4 return wireforms, the Resonance Scoop VUK motorized portal (R5),
// and the outlane safety gates. Omits the legacy right-outlane filler of agyTable.js
// because mapa_06_piano already has 33.25 px of free clearance in both outlanes.
import { K, segmentBox, center, flipperDef, rampWalls, spinnersDe, lidInV, sling, CENTER_PEG } from "./geminiTable.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

const onTable = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const WHITE = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;
const HALF_WIDTH = 13;

// Polyline length in 3D to estimate the climb/wireform split fraction cleanly
function length3d(pts) {
  let acc = 0;
  for (let i = 1; i < pts.length; i++) {
    acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]);
  }
  return acc;
}

// r1 and r2 end in the side balcony lock on the left wall (their bajada is the wire into the lock)
const PIANO_RAMPS = [
  { nombre: "r1", climb: "R1_TrebleSpiralRamp", descent: "R1_LeftStaffWireform", alLock: true },
  { nombre: "r2", climb: "R2_GrandHarpCenterRamp", descent: "R2_ToPalcoWire", alLock: true },
  { nombre: "r3", climb: "R3_OrganLoftArchRamp", descent: "R3_OrganLoftToRightWire", prize: "pianoR3" },
  { nombre: "r4", climb: "R4_KeyboardFlankRamp", descent: "R4_RightKeyboardWireform", prize: "pianoR4" },
];
// balcony exits, fired in turn by the lock (the side balcony has one)
const BOOTH_EXITS = { boothLeft: "Palco_ToLeftInlane" };

export function readPianoTable(payload) {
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
    portals: [],
    kickout: null,
  };

  for (const p of pz) {
    if (NO_SOLIDS.test(p.nombre) || CENTER_PEG.test(p.nombre)) continue;
    if (p.tipo === "muro" && onTable(p)) {
      mesa.solids.push({ nombre: p.nombre, puntos: segmentBox(p2(p.a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && onTable(p)) {
      for (let i = 0; i < p.puntos.length - 1; i++) {
        mesa.solids.push({
          nombre: p.nombre,
          puntos: segmentBox(p2(p.puntos[i]), p2(p.puntos[i + 1]), s(p.grosor)),
        });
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
      } else {
        mesa.solids.push({ nombre: p.nombre, puntos });
      }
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
      } else {
        mesa.solids.push({ nombre: p.nombre, puntos });
      }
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
  mesa.door = {
    a: [s(axis.puntos[0][0] + 3), s(axis.puntos[0][1])],
    b: [s(axis.puntos[1][0]), s(axis.puntos[1][1])],
  };

  // 4 playable musical ramps + their paired wireforms
  for (const r of PIANO_RAMPS) {
    const climb = c[r.climb];
    const descent = c[r.descent];
    if (!climb || !descent) continue;
    const wall = rampWalls(r.nombre, climb, HALF_WIDTH);
    mesa.solids.push(...wall.solids, lidInV(r.nombre, wall));
    const [a, b] = climb;
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const all = [...climb, ...descent];
    const lSub = length3d(climb);
    const lTot = length3d(all) || 1;
    mesa.rails[r.nombre] = {
      puntos: all.map(p3),
      fin: r.alLock ? "lock" : "mesa",
      prize: r.prize,
      alLock: Boolean(r.alLock),
      zCost: 0.3,
      climbFrac: Math.max(0.15, Math.min(0.85, lSub / lTot)),
      mouth: { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) },
    };
  }

  // Resonance Scoop VUK motorized portal (R5_ResonanceVUK_ToRightInlane)
  const vukZone = (payload.zonas_interactivas ?? []).find((z) => z.id === "resonance_scoop_vuk");
  const vukCurve = c.R5_ResonanceVUK_ToRightInlane;
  if (vukZone?.entrada && vukCurve) {
    mesa.rails.vuk = {
      puntos: vukCurve.map(p3),
      fin: "mesa",
      prize: "resonance",
      motor: 620,
      climbFrac: 0.35,
    };
    mesa.portals.push({
      nombre: "resonance",
      x: s(vukZone.entrada.x),
      y: s(vukZone.entrada.y),
      r: s(vukZone.entrada.r),
      wire: "vuk",
      wait: 0.45,
    });
  }

  // Balcony (second floor): lock exits start at the lock point and return there if they run out of speed
  const exits = Object.entries(BOOTH_EXITS).filter(([, curva]) => c[curva]);
  for (const [nombre, curva] of exits) {
    mesa.rails[nombre] = { puntos: c[curva].map(p3), fin: "mesa", comeback: "lock", zCost: 0.3 };
  }
  if (exits.length) {
    mesa.lock = { exits: exits.map(([n]) => n), prize: "booth", lights: 3, bonus: "symphony" };
  }

  // Outlane safety gates (2 saves per ball, same geometry as map 05)
  const gate = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: segmentBox(p2(a), p2(b), s(4)) });
  mesa.gates = [gate("leftSide", [23.5, 506], [55.4, 520]), gate("rightSide", [359, 506], [326.6, 520])];

  mesa.spinners = spinnersDe(payload);
  return mesa;
}
