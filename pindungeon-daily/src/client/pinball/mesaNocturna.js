// Lee el mapa 05 "Metropolis Nocturna" de AGY (Mapa3D/mapas/mapa_05_nocturna_fisica.json, del generador
// generar_mapa_05_nocturna.py; mecanicas en MAPA_05_NOCTURNA_MECANICAS.md) y lo convierte en piezas de fisica
// con la misma forma que leerMesa() de la mesa de Gemini, para usar el mismo motor (fisicaGemini.js).
//
// Misma escala que Gemini (400 x 760, bola de 10, paletas de 60) y el mismo x1.28 a px de fisica.
//
// Primera etapa: la fisica base (muros, bumpers, slingshots, blancos, paletas, compuerta del carril), las 3
// rampas con sus paredes, el desviador del manifold y dos portales motorizados (elevador del hotel y tunel del
// metro). Las demas zonas interactivas del .md se agregan despues, una por una.
import { K, cajaDeSegmento, centro, paleta, paredesDeRampa, spinnersDe, tapaEnV, sling } from "./mesaGemini.js";

const s = (v) => v * K;
const p2 = ([x, y]) => [s(x), s(y)];
const p3 = ([x, y, z]) => [s(x), s(y), s(z)];

// una pieza "choca" si esta apoyada en la mesa y es mas alta que la mitad de la bola (igual que en el .md)
const enMesa = (p) => p.z0 < 5 && p.z1 >= 8;
const NO_SOLIDOS = /^(Flipper_|Plunger_|Kickout_|Pinball_|Playfield_|Drain_|LaunchLane_Floor$|Cabinet_|Apron_Wing_.*_Trim)/;
const BLANCO = /^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_Body$/;

// rampas pasivas: la curva, su medio ancho en el generador y a donde va la bola al llegar arriba
const RAMPAS = {
  domo: { curva: "R1_LeftDomeRamp", medioAncho: 13.5 },
  u: { curva: "R2_CenterUTurnRamp", medioAncho: 13.8 },
  torre: { curva: "R3_RightTowerRamp", medioAncho: 12.5 },
};
const MANIFOLD = [327, 166, 58];

export function leerMesaNocturna(datos) {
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
    portales: [], // sensores que detienen la bola y la mandan por un riel motorizado
    kickout: null,
  };

  for (const p of pz) {
    if (NO_SOLIDOS.test(p.nombre)) continue;
    if (p.tipo === "muro" && enMesa(p)) {
      mesa.solidos.push({ nombre: p.nombre, puntos: cajaDeSegmento(p2(p.a), p2(p.b), s(p.grosor)) });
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
      else if (!/^Flipper_/.test(p.nombre)) mesa.solidos.push({ nombre: p.nombre, puntos });
    }
  }

  // paredes de la parte baja de las 3 rampas, con tapa en V donde la rampa ya pasa por encima de la bola
  for (const [nombre, r] of Object.entries(RAMPAS)) {
    const pared = paredesDeRampa(nombre, c[r.curva], r.medioAncho);
    mesa.solidos.push(...pared.solidos, tapaEnV(nombre, pared));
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

  // --- rieles ---
  // rampa izquierda: sube al domo y baja por el wireform al inlane izquierdo
  mesa.rieles.domo = { puntos: [...c.R1_LeftDomeRamp, ...c.R1_LeftDome_ToInlane].map(p3), fin: "mesa", zCost: 0.3 };
  // rampa en U y rampa de la torre: llegan al manifold derecho, donde el desviador alterna la bajada
  const bajadas = ["cruce", "pila"];
  mesa.rieles.u = { puntos: [...c.R2_CenterUTurnRamp, MANIFOLD].map(p3), fin: "desviador", siguiente: bajadas, zCost: 0.3 };
  mesa.rieles.torre = { puntos: [...c.R3_RightTowerRamp, MANIFOLD].map(p3), fin: "desviador", siguiente: bajadas, zCost: 0.3 };
  // bajadas del manifold: la diagonal que cruza la mesa al inlane izquierdo y la pila derecha al inlane derecho
  mesa.rieles.cruce = { puntos: [MANIFOLD, ...c.R2_CrossDiagonal_ToLeftInlane].map(p3), fin: "mesa", zCost: 1 };
  mesa.rieles.pila = { puntos: [MANIFOLD, ...c.R3_RightStackTop_ToInlane].map(p3), fin: "mesa", zCost: 1 };
  // motorizados: van a rapidez fija, siempre llegan
  mesa.rieles.hotel = { puntos: [...c.R5_HotelElevator_ToRoofExit, MANIFOLD].map(p3), fin: "desviador", siguiente: bajadas, motor: 560 };
  mesa.rieles.metro = { puntos: c.R6_SubwayVUK_ToRedChute.map(p3), fin: "mesa", motor: 600 };

  // bocas de las rampas: 10 px antes del primer punto, en la direccion de la rampa
  const boca = (curva) => {
    const [a, b] = [curva[0], curva[1]];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return { x: s(a[0] - ((b[0] - a[0]) / d) * 10), y: s(a[1] - ((b[1] - a[1]) / d) * 10), r: s(13) };
  };
  for (const [nombre, r] of Object.entries(RAMPAS)) mesa.rieles[nombre].boca = boca(c[r.curva]);

  // portales de las zonas interactivas: la bola se detiene un momento y sale por su riel motorizado
  const zona = (id) => datos.zonas_interactivas.find((z) => z.id === id);
  const hotel = zona("hotel_lobby_elevador").entrada;
  const metro = zona("subway_vuk_galeria_roja").entrada;
  mesa.portales.push({ nombre: "hotel", x: s(hotel.x), y: s(hotel.y), r: s(hotel.r), riel: "hotel", espera: 0.25 });
  mesa.portales.push({ nombre: "metro", x: s(metro.x), y: s(metro.y), r: s(metro.r), riel: "metro", espera: 0.45 });

  // vallas de seguridad arriba de los outlanes: la bola que baja por fuera rebota de vuelta. Cada una aguanta
  // 2 pasadas por bola y vuelve a subir con la siguiente (fisicaGemini.js). Van inclinadas hacia el inlane
  // para que la bola no se quede quieta encima: resbala hacia la paleta
  const valla = (nombre, a, b) => ({ nombre, a: p2(a), b: p2(b), puntos: cajaDeSegmento(p2(a), p2(b), s(4)) });
  mesa.vallas = [valla("izq", [23.5, 506], [55.4, 520]), valla("der", [359, 506], [326.6, 520])];

  // the left orbit spinner takes more speed: a full plunge comes back down that orbit, and without it the ball
  // crossed the table into the slingshots at ~1,300 px/s
  mesa.spinners = spinnersDe(datos).map((sp) => (sp.nombre === "Spinner_LeftOrbit" ? { ...sp, freno: 0.55 } : sp));
  return mesa;
}
