// Reads the map pack tables from AGY (Mapa3D/mapas/mapa_02/03/04_*_fisica.json, built with pinball_base.py)
// into the same physics pieces as leerMesa(), for the same engine (fisicaGemini.js). These maps share the
// base of map 05 (same piece names) and have plain ramps: each ramp climbs from the table (z < 5) and a
// wireform starts where it ends and drops the ball to an inlane.
import { K, cajaDeSegmento, centro, paleta, paredesDeRampa, spinnersDe, tapaEnV, sling, POSTE_CENTRAL } from "./mesaGemini.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// a piece blocks the ball if it stands on the table and is taller than half the ball
const enMesa = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDOS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const BLANCO = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;
// The outlane drains under the funnel, past the bottom of the inlane divider, but the generator leaves less
// than the ball (20 px) there: 19.4 px between the outlane guide and the divider post, and 20 px between the
// guide and the start of the funnel. A ball in the outlane sat there forever (2300 nudges at (50, 660) in each
// map). In the physics the post does not block (it is still drawn) and the funnel starts 6 px later
const SIN_CHOQUE = /^Divider_Inlane_(Left|Right)_PostB$/;
const RECORTE_EMBUDO = 6;
const recortar = (a, b, d) => {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return [a[0] + ((b[0] - a[0]) / l) * d, a[1] + ((b[1] - a[1]) / l) * d];
};
// half width of the ramps in the generators (12.5 to 13.5)
const MEDIO_ANCHO = 13;

// ramps (start on the table) and the wireform that starts where each one ends, in px of the table
export function rampasDeMapa(curvas) {
  const lista = Object.entries(curvas);
  const out = [];
  for (const [nombre, pts] of lista) {
    const a = pts[0];
    if (a[2] >= 5) continue;
    const fin = pts[pts.length - 1];
    // the nearest wireform start, up to 40 px away (on map 03 the helix starts 35 px from its ramp)
    const lejos = ([, q]) => Math.hypot(q[0][0] - fin[0], q[0][1] - fin[1]);
    const bajadas = lista.filter(([n, q]) => n !== nombre && q[0][2] >= 5 && lejos([n, q]) < 40);
    const bajada = bajadas.sort((x, y) => lejos(x) - lejos(y))[0];
    if (bajada) out.push({ nombre, subida: pts, bajada: bajada[1] });
  }
  return out;
}

export function leerMesaAGY(datos) {
  const pz = datos.piezas;
  const porNombre = (n) => pz.find((p) => p.nombre === n);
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
    if (NO_SOLIDOS.test(p.nombre) || SIN_CHOQUE.test(p.nombre) || POSTE_CENTRAL.test(p.nombre)) continue;
    if (p.tipo === "muro" && enMesa(p)) {
      const a = /^Funnel_(Left|Right)$/.test(p.nombre) ? recortar(p.a, p.b, RECORTE_EMBUDO) : p.a;
      mesa.solidos.push({ nombre: p.nombre, puntos: cajaDeSegmento(p2(a), p2(p.b), s(p.grosor)) });
    } else if (p.tipo === "polilinea" && enMesa(p)) {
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
      if (BLANCO.test(p.nombre)) {
        const [cx, cy] = centro(puntos);
        mesa.blancos.push({ nombre: p.nombre.replace(/_Body$/, ""), puntos, cx, cy });
      }
      else mesa.solidos.push({ nombre: p.nombre, puntos });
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
      }
      else mesa.solidos.push({ nombre: p.nombre, puntos });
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
  mesa.compuerta = { a: [s(eje.puntos[0][0] + 3), s(eje.puntos[0][1])], b: [s(eje.puntos[1][0]), s(eje.puntos[1][1])] };

  // each ramp: walls where it is low, a V cover where it already passes over the ball, and a rail that climbs
  // it and comes down its wireform to the inlane. Rails are named r1, r2... in the order of the JSON
  rampasDeMapa(datos.curvas).forEach((r, i) => {
    const nombre = `r${i + 1}`;
    const pared = paredesDeRampa(nombre, r.subida, MEDIO_ANCHO);
    mesa.solidos.push(...pared.solidos, tapaEnV(nombre, pared));
    const [a, b] = r.subida;
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    mesa.rieles[nombre] = {
      puntos: [...r.subida, ...r.bajada].map(p3),
      fin: "mesa",
      zCost: 0.3,
      // mouth: 10 px before the first point, in the direction of the ramp
      boca: { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) },
    };
  });

  // the right outlane is narrower than the ball (17.4 px between the divider post and the launch lane wall):
  // the ball wedged on top of it (4500 nudges at (350, 540) on map 03). In the physics a slope closes it and
  // sends the ball to the right inlane
  mesa.solidos.push({ nombre: "Relleno_OutlaneDerecho", puntos: [p2([338, 546]), p2([359, 528]), p2([359, 548]), p2([338, 548])] });

  // outlane gates, as on map 05 (same base): the ball that goes down the outside bounces back twice per ball
  const valla = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: cajaDeSegmento(p2(a), p2(b), s(4)) });
  mesa.vallas = [valla("izq", [23.5, 506], [55.4, 520]), valla("der", [359, 506], [326.6, 520])];

  mesa.spinners = spinnersDe(datos);
  return mesa;
}
