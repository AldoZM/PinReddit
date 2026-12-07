// Lee la mesa de Gemini (mesa_gemini.json, exportada de Mapa3D/generar_mapa_pinball.py por
// Mapa3D/exportar_fisica.py) y la convierte en piezas de fisica. No usa nada del navegador (corre en Node).
//
// Escala: la mesa de Gemini mide 400 x 760 px con bola de radio 10 y paletas de 60. Se amplia x1.28 para
// que la bola (12.8) y las paletas (76.8) queden del tamano de PinDungeon (12 y 76): asi sirven tal cual
// los numeros de fisica ya medidos. Todo lo que sale de aqui esta en px de fisica (x1.28).

import { RailPath } from "./rail.js";

export const K = 1.28;

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// una pieza "choca" si esta apoyada en la mesa y es mas alta que la mitad de la bola
const enMesa = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDOS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Corner_Spandrel_|Cabinet_|MissionBank_|Lockdown|Apron_Wing_.*_Trim)/;

// rectangulo de un muro (segmento con grosor) como 4 puntos
export function cajaDeSegmento(a, b, grosor) {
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
export function spinnersDe(datos) {
  return datos.piezas
    .filter((p) => p.tipo === "spinner")
    .map((p) => ({ nombre: p.nombre, x: s(p.x), y: s(p.y), z: s(p.z ?? 20), ancho: s(p.ancho ?? 22), angulo: p.angulo ?? 0 }));
}

export function centro(pts) {
  const n = pts.length;
  return [pts.reduce((t, p) => t + p[0], 0) / n, pts.reduce((t, p) => t + p[1], 0) / n];
}

// paleta: el contorno de Gemini es media vuelta alrededor del eje y media alrededor de la punta
export function paleta(rubber, derecha) {
  const pts = rubber.puntos;
  const m = pts.length / 2;
  const eje = [(pts[0][0] + pts[m - 1][0]) / 2, (pts[0][1] + pts[m - 1][1]) / 2];
  const punta = [(pts[m][0] + pts[pts.length - 1][0]) / 2, (pts[m][1] + pts[pts.length - 1][1]) / 2];
  const rEje = Math.hypot(pts[0][0] - pts[m - 1][0], pts[0][1] - pts[m - 1][1]) / 2;
  const rPunta = Math.hypot(pts[m][0] - pts[pts.length - 1][0], pts[m][1] - pts[pts.length - 1][1]) / 2;
  const largo = Math.hypot(punta[0] - eje[0], punta[1] - eje[1]);
  // angulo de reposo de la paleta: hacia abajo y al centro (Gemini lo pone a 30 grados)
  const reposo = Math.atan2(punta[1] - eje[1], Math.abs(punta[0] - eje[0]));
  return { x: s(eje[0]), y: s(eje[1]), largo: s(largo), rEje: s(rEje), rPunta: s(rPunta), reposo, right: derecha };
}

// Ajustes de fisica a la mesa de Gemini, cada uno con su motivo (medidos con herramientas/sim_gemini.mjs).
// Son cosas que en el modelo 3D no se notan pero en juego atoran la bola: hay que pasarselas a Gemini para
// que las corrija en el generador y entonces quitarlas de aqui.
export const AJUSTES = {
  // postes que no chocan (se siguen viendo)
  sinChoque: {
    // soporte de la rampa izquierda: deja 19.5 px con el muro izquierdo y la bola mide 20; la bola caia en
    // el hueco y no salia (93 atorones de 100 lanzamientos en (34, 208))
    R1_Pillar_4: "hueco de 19.5 px con el muro izquierdo: atora la bola",
    // postes de las esquinas de los slingshots: con el poste del divisor del inlane dejaban 18.5 px y la bola
    // no entraba al inlane (atorones en (74, 605) y (326, 605)). La goma del slingshot sigue chocando
    Slingshot_Left_Post_1: "con el divisor del inlane deja 18.5 px",
    Slingshot_Left_Post_2: "esquina interior de la goma",
    Slingshot_Left_Post_3: "esquina de abajo de la goma",
    Slingshot_Right_Post_1: "con el divisor del inlane deja 18.5 px",
    Slingshot_Right_Post_2: "esquina interior de la goma",
    Slingshot_Right_Post_3: "esquina de abajo de la goma",
  },
  // muros con otra forma en la fisica
  forma: {
    // embudos: Gemini los termina en el centro del eje de la paleta, y el eje (r 8.5) sobresale 5 px sobre la
    // cara del embudo; la bola se quedaba en ese escalon (atorones en (121, 667) y (279, 667)). En la fisica
    // el embudo termina tangente a la cara de arriba de la paleta en reposo, como en la prueba tecnica
    Funnel_Left: { a: [62, 655], b: [131.0, 680.3], grosor: 6 },
    Funnel_Right: { a: [338, 655], b: [269.0, 680.3], grosor: 6 },
    // slingshots: su esquina de abajo quedaba a 20 px del embudo (lo que mide la bola) y la bola se acunaba
    // al bajar del inlane (atorones en (100, 655)). En la fisica esa esquina sube 6 px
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
    // techo plano del chute derecho: la bola caia encima y se quedaba quieta en (352, 287). En la fisica la
    // parte de arriba baja 8 px hacia la izquierda para que la bola resbale fuera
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
export const POSTE_CENTRAL = /^CenterPost_/;
export const QUITADAS = /^(Medal_\d_|CenterPost_)/;

// Rellenos que solo existen en la fisica: bolsas sin salida donde la bola caia y ya no salia.
export const RELLENOS = [
  // entre la columna de hazards derechos (x 339), el divisor del carril (x 362) y el techo del chute (y 300)
  // quedaba un canal de 23 px abierto solo hacia arriba: la bola que bajaba pegada al divisor caia al fondo y
  // no salia (1585 empujones en (350, 280)). Se rellena con una rampa que la manda arriba de los hazards
  { nombre: "Relleno_BolsaHazardsDerechos", puntos: [[339, 241], [362, 190], [362, 300], [339, 300]] },
];

export function leerMesa(datos) {
  const pz = datos.piezas;
  const porNombre = (n) => pz.find((p) => p.nombre === n);
  const mesa = {
    ancho: s(datos.mesa.ancho),
    alto: s(datos.mesa.alto),
    solidos: [], // poligonos convexos [[x, y], ...]
    postes: [], // { x, y, r }
    bumpers: [],
    rebotes: [], // poligonos de goma (rebote fuerte)
    slings: [], // { puntos, borde: [a, b], normal: [nx, ny] }
    blancos: [], // { nombre, puntos }
    paletas: [],
    rieles: {},
  };

  for (const p of pz) {
    if (NO_SOLIDOS.test(p.nombre) || AJUSTES.sinChoque[p.nombre] || QUITADAS.test(p.nombre)) continue;
    const f = AJUSTES.forma[p.nombre];
    if (f) {
      const puntos = Array.isArray(f) ? f.map(p2) : cajaDeSegmento(p2(f.a), p2(f.b), s(f.grosor));
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else mesa.solidos.push({ nombre: p.nombre, puntos });
    } else if (p.tipo === "muro" && enMesa(p) && !/Rail$/.test(p.nombre)) {
      mesa.solidos.push({ nombre: p.nombre, puntos: cajaDeSegmento(p2(p.a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && enMesa(p)) {
      // cada tramo es una caja y cada union un poste del mismo grosor, sin huecos entre tramos
      for (let i = 0; i < p.puntos.length - 1; i++) {
        mesa.solidos.push({ nombre: p.nombre, puntos: cajaDeSegmento(p2(p.puntos[i]), p2(p.puntos[i + 1]), s(p.grosor)) });
        if (i > 0) mesa.postes.push({ x: s(p.puntos[i][0]), y: s(p.puntos[i][1]), r: s(p.grosor / 2) });
      }
    } else if (p.tipo === "caja" && enMesa(p)) {
      const puntos = [
        [s(p.x0), s(p.y0)],
        [s(p.x1), s(p.y0)],
        [s(p.x1), s(p.y1)],
        [s(p.x0), s(p.y1)],
      ];
      if (/^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base)$/.test(p.nombre)) {
        const [cx, cy] = centro(puntos);
        mesa.blancos.push({ nombre: p.nombre.replace(/_(Body|Base)$/, ""), puntos, cx, cy });
      }
      else mesa.solidos.push({ nombre: p.nombre, puntos });
    } else if (p.tipo === "cilindro" && enMesa(p) && p.r >= 2.5) {
      mesa.postes.push({ nombre: p.nombre, x: s(p.x), y: s(p.y), r: s(p.r) });
    } else if (p.tipo === "cono" && /^Bumper_.*_Skirt$/.test(p.nombre)) {
      mesa.bumpers.push({ nombre: p.nombre.replace(/_Skirt$/, ""), x: s(p.x), y: s(p.y), r: s(p.r1 + 1) });
    } else if (p.tipo === "poligono" && enMesa(p)) {
      const puntos = p.puntos.map(p2);
      if (/^Slingshot_.*_Rubber$/.test(p.nombre)) mesa.slings.push(sling(puntos));
      else if (/^Rebound_.*_Rubber$/.test(p.nombre)) mesa.rebotes.push(puntos);
      else mesa.solidos.push({ nombre: p.nombre, puntos });
    }
  }

  for (const r of RELLENOS) mesa.solidos.push({ nombre: r.nombre, puntos: r.puntos.map(p2) });
  // costados de la parte baja de las dos rampas (a 13.5 px del centro, donde estan los postes de la entrada)
  const r1 = paredesDeRampa("R1_LeftRamp", datos.curvas.ramp1_ctrl, 13.5);
  const rc = paredesDeRampa("CryptRamp", datos.curvas.crypt_ramp_ctrl, 13.5);
  mesa.solidos.push(...r1.solidos, ...rc.solidos, tapaEnV("CryptRamp", rc));
  // La parte baja de la rampa izquierda queda encima del pasillo izquierdo: entre el muro de la mesa (x 23.5)
  // y el costado de la rampa quedan 13.5 px para una bola de 20, un callejon sin salida (25 empujones en
  // (30, 470)). Se rellena con una pendiente que manda la bola a la derecha, por debajo de la parte alta de
  // la rampa, hacia la mesa. Para Gemini: separar la entrada de la rampa del pasillo izquierdo.
  const finDer = r1.der[r1.der.length - 1];
  const der540 = r1.der.reduce((m, q) => (Math.abs(q[1] - 540) < Math.abs(m[1] - 540) ? q : m));
  mesa.solidos.push({
    nombre: "Relleno_PasilloBajoRampaIzquierda",
    puntos: [[23.5, finDer[1] - 40], [finDer[0] + 2, finDer[1]], der540, [23.5, 566]].map(p2),
  });

  mesa.paletas = [paleta(porNombre("Flipper_Left_Rubber"), false), paleta(porNombre("Flipper_Right_Rubber"), true)];

  const bola = porNombre("Pinball_LaunchLane");
  mesa.rBola = s(bola.r);
  mesa.inicio = { x: s(bola.x), y: s(bola.y) };

  const div = porNombre("LaunchLane_Divider");
  mesa.carrilX = s(div.a[0]); // a la derecha de esto esta el carril del lanzador
  mesa.carrilArriba = s(Math.min(div.a[1], div.b[1]));
  // compuerta de un solo sentido arriba del carril: la bola sube, no regresa
  const eje = porNombre("Launch_OneWay_Axle");
  // en la fisica empieza 3 px adentro del carril: pegada al poste del divisor acunaba la bola que bajaba
  // por fuera del carril (atoron en (356, 99))
  mesa.compuerta = { a: [s(eje.puntos[0][0] + 3), s(eje.puntos[0][1])], b: [s(eje.puntos[1][0]), s(eje.puntos[1][1])] };

  const k = porNombre("Kickout_OuterRing");
  mesa.kickout = { x: s(k.x), y: s(k.y), r: s(k.r0) };

  // rieles con altura: la bola deja la fisica plana en la boca y la recupera al final
  const c = datos.curvas;
  const zb = datos.niveles.balcon;
  const zc = datos.niveles.cripta;
  // rampa izquierda -> cruza el balcon (sobre el puente norte del agujero) -> riel 2 -> kickout derecho
  const balcon = [
    [104, 150, zb],
    [124, 122, zb],
    [160, 115, zb],
    [240, 115, zb],
    [310, 115, zb],
  ];
  mesa.rieles.balcon = { puntos: [...c.ramp1_ctrl, ...balcon, ...c.R2_BalconyToKickout].map(p3), fin: "kickout" };
  // rampa de la cripta -> el lock de la camara elevada (espera) -> riel 3 o riel 4 a los inlanes
  // el lock queda 3 px sobre la cubierta: los rieles 3 y 4 de Gemini salen 2 px mas arriba que la cubierta,
  // y una bola que sale despacio del lock no subia ese escalon
  const lock = [278, 384, zc + 3];
  mesa.rieles.cripta = { puntos: [...c.crypt_ramp_ctrl, [278, 402, zc + 2], lock].map(p3), fin: "lock" };
  mesa.rieles.r3 = { puntos: [lock, [262, 386, zc + 1], ...c.R3_CrossTable_ToLeftInlane].map(p3), fin: "mesa", regreso: "lock" };
  mesa.rieles.r4 = { puntos: [lock, [296, 392, zc + 1], ...c.R4_CryptToRightInlane].map(p3), fin: "mesa", regreso: "lock" };
  // bocas: un poco antes de los postes de la entrada, para que la bola entre sin pegarles
  const boca = (curva) => {
    const [a, b] = [curva[0], curva[1]];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) };
  };
  mesa.rieles.balcon.boca = boca(c.ramp1_ctrl);
  // the balcony mouth sits low by the left inlane and the ramp climbs the whole side: a good shot (min, px/s
  // along the ramp) rides a lift at a fixed speed up to the balcony level, then rolls on by itself
  mesa.rieles.balcon.ascensor = { min: s(90), v: s(600), hastaZ: s(zb) - 1 };
  mesa.spinners = spinnersDe(datos);
  mesa.rieles.cripta.boca = boca(c.crypt_ramp_ctrl);

  return mesa;
}

// Paredes laterales de la parte baja de una rampa: desde la boca hasta donde la cubierta queda arriba de la
// bola (debajo de esa altura la bola del piso no puede pasar por debajo de la rampa). Asi una bola que va por
// el piso choca con el costado de la rampa en vez de cruzarla; a la rampa solo se entra por la boca.
// En px de Gemini: la bola mide 20 de alto y la cubierta tiene 4 de grosor.
const ALTURA_LIBRE = 26;
export function paredesDeRampa(nombre, ctrl, medioAncho) {
  const path = new RailPath(ctrl);
  const lados = [[], []];
  let fin = null;
  for (let d = 0; d <= path.length; d += 5) {
    const { p, t } = path.at(d);
    const n = Math.hypot(t[0], t[1]) || 1;
    const nx = -t[1] / n;
    const ny = t[0] / n;
    lados[0].push([p[0] + nx * medioAncho, p[1] + ny * medioAncho]);
    lados[1].push([p[0] - nx * medioAncho, p[1] - ny * medioAncho]);
    fin = { p, t: [t[0] / n, t[1] / n] };
    if (p[2] > ALTURA_LIBRE) break;
  }
  const solidos = [];
  for (const lado of lados) {
    for (let i = 0; i < lado.length - 1; i++) solidos.push({ nombre: `${nombre}_ParedFisica`, puntos: cajaDeSegmento(p2(lado[i]), p2(lado[i + 1]), s(3)) });
  }
  // ladoIzq/ladoDer: los costados ordenados por x; fin: el centro y la direccion donde la rampa ya es alta
  const [izq, der] = lados[0][lados[0].length - 1][0] < lados[1][lados[1].length - 1][0] ? lados : [lados[1], lados[0]];
  return { solidos, izq, der, fin };
}

// tapa en "V" en el extremo alto de las paredes: la bola que viene de arriba (pasando por debajo de la rampa)
// resbala hacia un lado en vez de meterse al piso de la parte baja de la rampa
export function tapaEnV(nombre, r) {
  const a = r.izq[r.izq.length - 1];
  const b = r.der[r.der.length - 1];
  const punta = [(a[0] + b[0]) / 2 + r.fin.t[0] * 12, (a[1] + b[1]) / 2 + r.fin.t[1] * 12];
  return { nombre: `${nombre}_TapaFisica`, puntos: [a, punta, b].map(p2) };
}

// slingshot: el lado de goma es el que mira al centro de la mesa; solo ese lado patea
export function sling(puntos) {
  const c = centro(puntos);
  let mejor = null;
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
    const haciaCentro = nx * Math.sign(200 * K - c[0]);
    if (!mejor || haciaCentro > mejor.haciaCentro) mejor = { borde: [a, b], normal: [nx, ny], haciaCentro };
  }
  return { puntos, borde: mejor.borde, normal: mejor.normal };
}
