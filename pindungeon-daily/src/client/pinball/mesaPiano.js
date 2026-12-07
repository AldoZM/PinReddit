// Dedicated physics loader for Mapa 06: Grand Piano / Sala Sinfonica
// (Mapa3D/mapas/mapa_06_piano_fisica.json, documented in MAPA_06_PIANO_MECANICAS.md).
// Reads walls, posts, bumpers (Treble/Alto/Bass), targets, flippers, 4 playable ramps
// paired with their 4 return wireforms, the Resonance Scoop VUK motorized portal (R5),
// and the outlane safety gates. Omits the legacy right-outlane filler of mesaAGY.js
// because mapa_06_piano already has 33.25 px of free clearance in both outlanes.
import { K, cajaDeSegmento, centro, paleta, paredesDeRampa, spinnersDe, tapaEnV, sling, POSTE_CENTRAL } from "./mesaGemini.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

const enMesa = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDOS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const BLANCO = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;
const MEDIO_ANCHO = 13;

// Polyline length in 3D to estimate the climb/wireform split fraction cleanly
function largo3d(pts) {
  let acc = 0;
  for (let i = 1; i < pts.length; i++) {
    acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]);
  }
  return acc;
}

// r1 and r2 end in the side balcony lock on the left wall (their bajada is the wire into the lock)
const RAMPAS_PIANO = [
  { nombre: "r1", subida: "R1_TrebleSpiralRamp", bajada: "R1_LeftStaffWireform", alLock: true },
  { nombre: "r2", subida: "R2_GrandHarpCenterRamp", bajada: "R2_ToPalcoWire", alLock: true },
  { nombre: "r3", subida: "R3_OrganLoftArchRamp", bajada: "R3_OrganLoftToRightWire", premio: "pianoR3" },
  { nombre: "r4", subida: "R4_KeyboardFlankRamp", bajada: "R4_RightKeyboardWireform", premio: "pianoR4" },
];
// balcony exits, fired in turn by the lock (the side balcony has one)
const SALIDAS_PALCO = { palcoIzq: "Palco_ToLeftInlane" };

export function leerMesaPiano(datos) {
  const pz = datos.piezas;
  const porNombre = (n) => pz.find((p) => p.nombre === n);
  const c = datos.curvas;
  const mesa = {
    ancho: s(datos.mesa.ancho),
    alto: s(datos.mesa.alto),
    solidos: [],
    postes: [],
    bumpers: [],
    rebotes: [],
    slings: [],
    blancos: [],
    paletas: [],
    rieles: {},
    portales: [],
    kickout: null,
  };

  for (const p of pz) {
    if (NO_SOLIDOS.test(p.nombre) || POSTE_CENTRAL.test(p.nombre)) continue;
    if (p.tipo === "muro" && enMesa(p)) {
      mesa.solidos.push({ nombre: p.nombre, puntos: cajaDeSegmento(p2(p.a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && enMesa(p)) {
      for (let i = 0; i < p.puntos.length - 1; i++) {
        mesa.solidos.push({
          nombre: p.nombre,
          puntos: cajaDeSegmento(p2(p.puntos[i]), p2(p.puntos[i + 1]), s(p.grosor)),
        });
        if (i > 0) mesa.postes.push({ x: s(p.puntos[i][0]), y: s(p.puntos[i][1]), r: s(p.grosor / 2) });
      }
    } else if (p.tipo === "caja" && enMesa(p)) {
      const puntos = [
        [s(p.x0), s(p.y0)],
        [s(p.x1), s(p.y0)],
        [s(p.x1), s(p.y1)],
        [s(p.x0), s(p.y1)],
      ];
      if (BLANCO.test(p.nombre)) {
        const [cx, cy] = centro(puntos);
        mesa.blancos.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
      } else {
        mesa.solidos.push({ nombre: p.nombre, puntos });
      }
    } else if (p.tipo === "cilindro" && enMesa(p) && p.r >= 2.5) {
      mesa.postes.push({ nombre: p.nombre, x: s(p.x), y: s(p.y), r: s(p.r) });
    } else if (p.tipo === "cono" && /^Bumper_.*_Skirt$/.test(p.nombre)) {
      mesa.bumpers.push({ nombre: p.nombre.replace(/_Skirt$/, ""), x: s(p.x), y: s(p.y), r: s(p.r1 + 1) });
    } else if (p.tipo === "poligono" && enMesa(p)) {
      const puntos = p.puntos.map(p2);
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else if (BLANCO.test(p.nombre)) {
        const [cx, cy] = centro(puntos);
        mesa.blancos.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
      } else {
        mesa.solidos.push({ nombre: p.nombre, puntos });
      }
    }
  }

  mesa.paletas = [paleta(porNombre("Flipper_Left_Rubber"), false), paleta(porNombre("Flipper_Right_Rubber"), true)];

  const bola = porNombre("Pinball_LaunchLane");
  mesa.rBola = s(bola.r);
  mesa.inicio = { x: s(bola.x), y: s(bola.y) };
  const div = porNombre("LaunchLane_Divider");
  mesa.carrilX = s(div.a[0]);
  mesa.carrilArriba = s(Math.min(div.a[1], div.b[1]));
  const eje = porNombre("Launch_OneWay_Axle");
  mesa.compuerta = {
    a: [s(eje.puntos[0][0] + 3), s(eje.puntos[0][1])],
    b: [s(eje.puntos[1][0]), s(eje.puntos[1][1])],
  };

  // 4 playable musical ramps + their paired wireforms
  for (const r of RAMPAS_PIANO) {
    const subida = c[r.subida];
    const bajada = c[r.bajada];
    if (!subida || !bajada) continue;
    const pared = paredesDeRampa(r.nombre, subida, MEDIO_ANCHO);
    mesa.solidos.push(...pared.solidos, tapaEnV(r.nombre, pared));
    const [a, b] = subida;
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const todos = [...subida, ...bajada];
    const lSub = largo3d(subida);
    const lTot = largo3d(todos) || 1;
    mesa.rieles[r.nombre] = {
      puntos: todos.map(p3),
      fin: r.alLock ? "lock" : "mesa",
      premio: r.premio,
      alLock: Boolean(r.alLock),
      zCost: 0.3,
      subidaFrac: Math.max(0.15, Math.min(0.85, lSub / lTot)),
      boca: { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) },
    };
  }

  // Resonance Scoop VUK motorized portal (R5_ResonanceVUK_ToRightInlane)
  const vukZona = (datos.zonas_interactivas ?? []).find((z) => z.id === "resonance_scoop_vuk");
  const vukCurva = c.R5_ResonanceVUK_ToRightInlane;
  if (vukZona?.entrada && vukCurva) {
    mesa.rieles.vuk = {
      puntos: vukCurva.map(p3),
      fin: "mesa",
      premio: "resonance",
      motor: 620,
      subidaFrac: 0.35,
    };
    mesa.portales.push({
      nombre: "resonance",
      x: s(vukZona.entrada.x),
      y: s(vukZona.entrada.y),
      r: s(vukZona.entrada.r),
      riel: "vuk",
      espera: 0.45,
    });
  }

  // Balcony (second floor): lock exits start at the lock point and return there if they run out of speed
  const salidas = Object.entries(SALIDAS_PALCO).filter(([, curva]) => c[curva]);
  for (const [nombre, curva] of salidas) {
    mesa.rieles[nombre] = { puntos: c[curva].map(p3), fin: "mesa", regreso: "lock", zCost: 0.3 };
  }
  if (salidas.length) {
    mesa.lock = { salidas: salidas.map(([n]) => n), premio: "palco", luces: 3, bono: "sinfonia" };
  }

  // Outlane safety gates (2 saves per ball, same geometry as map 05)
  const valla = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: cajaDeSegmento(p2(a), p2(b), s(4)) });
  mesa.vallas = [valla("izq", [23.5, 506], [55.4, 520]), valla("der", [359, 506], [326.6, 520])];

  mesa.spinners = spinnersDe(datos);
  return mesa;
}
