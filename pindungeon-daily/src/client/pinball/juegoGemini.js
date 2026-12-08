// La mesa de Gemini jugable: el modelo 3D (GLB) dibujado con el pixel art con toon, y la fisica de
// fisicaGemini.js. La bola y las paletas se mueven; bumpers y blancos destellan al golpe.
//
// Coordenadas de dibujo: px de la mesa de Gemini (400 x 760). En three: X = x - 200, Y = z, Z = y - 380.
// La fisica usa esos px x1.28 (ver mesaGemini.js).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { LW, LH, PALETTE_SHADER, toon } from "./render.js";
import { MesaGemini, PX, TUNING, VALLA_PASADAS } from "./fisicaGemini.js";
import { K, POSTE_CENTRAL, QUITADAS } from "./mesaGemini.js";
import { Marcador, conComas } from "./marcador.js";
import { Tablero } from "./tablero.js";
import { avanzar, cargaMostrada, crearLanzador, empezar, enFranja, porcentaje, soltar, temblor, tiron, zona } from "./lanzador.ts";
import { montarLeds, montarLedsCombo } from "./ledsRiel.js";
import { createSfx } from "./audio.ts";
import { UI_GAIN, uiSound } from "../menu/uiSound.ts";
import { chargeCue, eventCues, NEW_RECORD_DELAY, releaseSound } from "./sfx.ts";
import { avanzarAleta, girarAleta, nuevaAleta } from "./aletas.ts";
import { montarEmbolo } from "./plunger3d.js";
import {
  COMBO_VENTANA,
  avanzarEfectos,
  calorCombo,
  crearEfectos,
  desplazamientoCamara,
  nivelCombo,
  registrarEvento,
} from "./efectos.ts";
import { crearOverlay2d } from "./overlay2d.js";
import { RECETAS, crearEfectos3d } from "./efectos3d.js";
import { leerMesaNocturna } from "./mesaNocturna.js";
import { leerMesaAGY } from "./mesaAGY.js";
import { leerMesaPiano } from "./mesaPiano.js";
import { montarPiano } from "./interaccionPiano.js";
import datosGemini from "./mesa_gemini.json";
import datosNocturna from "./mesa_nocturna.json";
import datosCiberciudad from "./mesa_ciberciudad.json";
import datosEspacio from "./mesa_espacio.json";
import datosTemplo from "./mesa_templo.json";
import datosPiano from "./mesa_piano.json";
import { context } from "@devvit/web/client";
import { TABLES, TABLE_NAMES, isTable, tableOfDay } from "../../shared/tables.ts";
import { DEFAULT_BALL, browserStore, dailyKey, readDailyBest, readTableBest, recordGame } from "../menu/records.ts";
import { pickTable, readPlayChoice, savePlayChoice } from "../menu/play.ts";
import { SHAPES, capRadius, createDrive, createLiquid, driveStep, floaterPos, stepLiquid, surfaceNormal } from "../menu/liquid.ts";
import { createMusicPlayer } from "../audio/musica.ts";
import { trackForTable } from "../audio/musicaReglas.ts";
import { createPianoState, pianoForEvent, stepPianoRail } from "../audio/pianoReglas.ts";
import { createPianoSynth } from "../audio/pianoSynth.ts";

// the five tables of the daily rotation (shared/tables.ts): name on the score display and the names of
// their rails for the animations. For testing: ?mesa=<id>, the T key, or a tap on the board above
const MESAS = {
  nocturna: { datos: datosNocturna, glb: "assets/mapa_05_nocturna.glb", leer: leerMesaNocturna, nombre: TABLE_NAMES.nocturna },
  gemini: { datos: datosGemini, glb: "assets/mapa3d_v3.glb", nombre: TABLE_NAMES.gemini, quitar: QUITADAS },
  ciberciudad: {
    datos: datosCiberciudad,
    glb: "assets/mapa_02_ciberciudad.glb",
    leer: leerMesaAGY,
    nombre: TABLE_NAMES.ciberciudad,
    quitar: POSTE_CENTRAL,
    rieles: { r1: "CYBER RAMP", r2: "U-TURN", r3: "TOWER" },
  },
  espacio: {
    datos: datosEspacio,
    glb: "assets/mapa_03_espacio.glb",
    leer: leerMesaAGY,
    nombre: TABLE_NAMES.espacio,
    quitar: POSTE_CENTRAL,
    rieles: { r1: "ORBIT", r2: "HYPERSPACE" },
  },
  templo: {
    datos: datosTemplo,
    glb: "assets/mapa_04_templo.glb",
    leer: leerMesaAGY,
    nombre: TABLE_NAMES.templo,
    quitar: POSTE_CENTRAL,
    rieles: { r1: "BRIDGE", r2: "GOLEM" },
  },
  piano: {
    datos: datosPiano,
    glb: "assets/mapa_06_piano.glb",
    leer: leerMesaPiano,
    nombre: TABLE_NAMES.piano,
    quitar: POSTE_CENTRAL,
    rieles: { r1: "SOLOIST", r2: "GRAND HARP", r3: "ORGAN LOFT", r4: "KEYBOARD", vuk: "RESONANCE", palcoDer: "BALCONY", palcoIzq: "BALCONY" },
  },
};
// fuera de Reddit (build de itch.io para probar con amigos) solo va el mapa 05: la mesa de Gemini copia el
// acomodo de Space Cadet y no se comparte
if (import.meta.env.MODE === "itch") delete MESAS.gemini;
// the table of this Reddit post (saved when the post was made), or null outside Reddit and on old posts
function mesaDelPost() {
  try {
    const t = context.postData?.table;
    return isTable(t) && MESAS[t] ? t : null;
  } catch {
    return null; // itch.io build or local file: no Devvit host
  }
}
const MESA_DEL_POST = mesaDelPost();
const POST_ID = (() => {
  try {
    return context.postId ?? null;
  } catch {
    return null; // itch.io build or local file: no Devvit host
  }
})();
const ALMACEN = browserStore();
const DISPONIBLES = TABLES.filter((t) => MESAS[t]);
// what the menu's PLAY screen chose: the daily table or free play on one table (?mesa= for testing)
const ELEGIDA = pickTable({
  query: new URLSearchParams(location.search).get("mesa"),
  choice: readPlayChoice(ALMACEN, DISPONIBLES),
  postTable: MESA_DEL_POST,
  dayTable: tableOfDay(Date.now()),
  available: DISPONIBLES,
});
savePlayChoice(ALMACEN, { mode: "daily" }); // the choice is for this opening only
const MESA = ELEGIDA.table;
const MODO = ELEGIDA.mode;
const music = createMusicPlayer(trackForTable(MESA));
window.__music = music;
const ES_PIANO = MESA === "piano";
let pianoState = ES_PIANO ? createPianoState() : null;
const pianoSynth = ES_PIANO ? createPianoSynth(music.isMuted()) : null;
if (pianoSynth) {
  music.onChange((m) => pianoSynth.setMuted(m));
  window.__pianoSynth = pianoSynth;
}
function cambiarMesa() {
  const lista = Object.keys(MESAS);
  if (lista.length < 2) return;
  const otra = lista[(lista.indexOf(MESA) + 1) % lista.length];
  try {
    localStorage.setItem("pdd_mesa", otra);
  } catch {
    /* sin almacenamiento: solo con ?mesa= */
  }
  const url = new URL(location.href);
  url.searchParams.set("mesa", otra);
  location.replace(url);
}

const DT = 1 / 240;
// dev: ?foto=1 downloads a clean 288 x 512 shot of the table (menu thumbnails, herramientas/miniaturas.py)
const FOTO = new URLSearchParams(location.search).has("foto");
if (FOTO) music.pause();
const canvas = document.getElementById("c");
const hud = document.getElementById("hud");
const help = document.getElementById("help");
const marcador = new Marcador(document.getElementById("dmd"));
const tablero = new Tablero(document.getElementById("tablero"));
const leerBestActual = () =>
  MODO === "daily" ? readDailyBest(ALMACEN, dailyKey(POST_ID, Date.now())) : readTableBest(ALMACEN, MESA);
let efectos = crearEfectos(leerBestActual());
marcador.setBest(efectos.bestScore);
const fxCanvas = document.getElementById("fx");
const overlay = fxCanvas ? crearOverlay2d(fxCanvas) : null;
// a daily post keeps its table: a tap on the board only switches tables outside Reddit
if (!MESA_DEL_POST) document.getElementById("tablero").addEventListener("pointerdown", cambiarMesa);
marcador.avisar(MODO === "free" ? "FREE PLAY" : MESAS[MESA].nombre, 2.5);
const table = new MesaGemini(MESAS[MESA].datos, { leer: MESAS[MESA].leer });
// celular (toque) o computadora (teclado): cambia la ayuda en pantalla; los dos controles funcionan siempre
const tactil = matchMedia("(pointer: coarse)").matches;
const AYUDA = tactil
  ? { juego: "Tap left / right half: flippers \u00b7 hold right half to launch", otra: "TAP TO PLAY" }
  : { juego: "Z/\u2190 \u00b7 M/\u2192 flippers \u00b7 Space launch \u00b7 B ball \u00b7 N music", otra: "PRESS SPACE" };
help.textContent = AYUDA.juego;

// de arriba a abajo: el tablero ilustrado, el marcador y la mesa, como el frente de una maquina. La mesa
// y el marcador se ven completos siempre; el tablero usa lo que sobre (entre 0.22 y 0.34 del ancho)
function acomodar() {
  const dmd = document.getElementById("dmd");
  const bg = document.getElementById("tablero");
  const MESA = 512 / 288;
  const DMD = 1 / 4;
  const [BG_MIN, BG_MAX] = [0.22, 0.34];
  const w = Math.floor(Math.min(innerWidth, innerHeight / (MESA + DMD + BG_MIN)));
  const H = Math.round(128 * Math.min(BG_MAX, Math.max(BG_MIN, innerHeight / w - MESA - DMD)));
  tablero.medir(H);
  const hBg = Math.round((tablero.H * w) / 128);
  const hDmd = Math.round(w / 4);
  const hMesa = Math.round((w * 512) / 288);
  const top = Math.max(0, Math.floor((innerHeight - hBg - hDmd - hMesa) / 2));
  const left = Math.floor((innerWidth - w) / 2);
  Object.assign(bg.style, { left: `${left}px`, top: `${top}px`, width: `${w}px`, height: `${hBg}px` });
  Object.assign(dmd.style, { left: `${left}px`, top: `${top + hBg}px`, width: `${w}px`, height: `${hDmd}px` });
  if (fxCanvas) Object.assign(fxCanvas.style, { left: `${left}px`, top: `${top + hBg + hDmd}px`, width: `${w}px`, height: `${hMesa}px` });
  encuadrar({ left, top: top + hBg + hDmd, w, h: hMesa });
}
const toV = (x, y, z = 0) => new THREE.Vector3(x / K - 200, z / K, y / K - 380);

// --- dibujo ---------------------------------------------------------------------------------------------
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: FOTO });
r.setPixelRatio(1);
r.setSize(LW, LH, false);
r.shadowMap.enabled = true;
r.shadowMap.type = THREE.BasicShadowMap;
r.localClippingEnabled = true; // the liquid inside the glass balls is a sphere cut by a plane

const scene = new THREE.Scene();
scene.background = new THREE.Color("#181425");
const CAM_BASE = new THREE.Vector3(0, 980, 860);
const cam = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
cam.position.copy(CAM_BASE);
cam.lookAt(0, 0, 30);
// fixed 288x512 camera used to project 3D impacts onto #fx identically on phone and wide arcade room
const camMesa = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
camMesa.position.copy(CAM_BASE);
camMesa.lookAt(0, 0, 30);
const projVec = new THREE.Vector3();
const fxPos = new THREE.Vector3();
function proyectar(x, y, z = 14 * K) {
  projVec.set(x / K - 200, z / K, y / K - 380).project(camMesa);
  return {
    sx: (projVec.x * 0.5 + 0.5) * LW,
    sy: (0.5 - projVec.y * 0.5) * LH,
  };
}
const fx3d = crearEfectos3d(scene);

const rt = new THREE.WebGLRenderTarget(LW, LH, {
  minFilter: THREE.NearestFilter,
  magFilter: THREE.NearestFilter,
  depthTexture: new THREE.DepthTexture(LW, LH),
});
const rtN = new THREE.WebGLRenderTarget(LW, LH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const normalMat = new THREE.MeshNormalMaterial();
const post = new THREE.Scene();
const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const postMat = new THREE.ShaderMaterial(PALETTE_SHADER);
postMat.uniforms.tColor.value = rt.texture;
postMat.uniforms.tDepth.value = rt.depthTexture;
postMat.uniforms.tNormal.value = rtN.texture;
postMat.uniforms.near.value = cam.near;
postMat.uniforms.far.value = cam.far;
post.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

// AGY's arcade room around the machine (herramientas/limpiar_fondo_arcade.py makes the copy with original
// art). It only shows on a wide screen: there the canvas covers the whole window and the camera sees past
// the table, which stays exactly where it was. A narrow screen (phone) keeps the canvas on the table only
const sala = new THREE.Group();
sala.visible = false;
scene.add(sala);
// the frame of the table on the screen (css px), from acomodar()
let encuadre = { x0: 0, y0: 0 }; // where the table starts on the render canvas (render px)
function encuadrar(m) {
  const ancho = innerWidth - m.w > 48;
  const sc = m.h / LH; // css px per render px
  const rw = ancho ? Math.ceil(innerWidth / sc) : LW;
  const rh = ancho ? Math.ceil(innerHeight / sc) : LH;
  r.setSize(rw, rh, false);
  rt.setSize(rw, rh);
  rtN.setSize(rw, rh);
  postMat.uniforms.res.value.set(rw, rh);
  const caja = ancho ? { left: 0, top: 0, width: rw * sc, height: rh * sc } : { left: m.left, top: m.top, width: m.w, height: m.h };
  Object.assign(canvas.style, {
    left: `${caja.left}px`,
    top: `${caja.top}px`,
    width: `${caja.width}px`,
    height: `${caja.height}px`,
    transform: "none",
    maxWidth: "none",
    maxHeight: "none",
  });
  // the camera keeps the table's view and widens it by whole render pixels around it
  const alto = cam.near * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
  const u = (2 * alto) / LH; // view units per render px at the near plane
  const x0 = ancho ? m.left / sc : 0;
  const y0 = ancho ? m.top / sc : 0;
  encuadre = { x0, y0 };
  const izq = -alto * (LW / LH) - x0 * u;
  const arriba = alto + y0 * u;
  cam.projectionMatrix.makePerspective(izq, izq + rw * u, arriba, arriba - rh * u, cam.near, cam.far);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  sala.visible = ancho;
}
acomodar();
addEventListener("resize", acomodar);

const amb = new THREE.AmbientLight("#ffffff", 1.15);
const sun = new THREE.DirectionalLight("#ffffff", 2.4);
sun.position.set(-330, 700, -300);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -300, right: 300, top: 480, bottom: -480, near: 10, far: 2000 });
sun.shadow.bias = -0.002;
scene.add(amb, sun, sun.target);

// luces de juego: una sigue a la bola mientras va por un riel (ilumina el riel donde va) y dos se turnan
// para el destello de los bumpers. Siempre estan en la escena (con intensidad 0 si no se usan): agregar o
// quitar luces obliga a recompilar los materiales y da tirones
const luzRiel = new THREE.PointLight("#2ce8f5", 0, 90, 1);
const lucesBumper = [0, 1].map(() => new THREE.PointLight("#feae34", 0, 110, 1));
scene.add(luzRiel, ...lucesBumper);
// vallas de los outlanes: una barra de neon por valla. Cian con las 2 pasadas, naranja con 1, blanca al
// golpe; cuando se acaban se hunde en la mesa y sube con la siguiente bola
const COLOR_VALLA = ["#2ce8f5", "#f77622"];
const vallas = table.vallas.map((v) => {
  const [ax, ay] = [v.a[0] / K, v.a[1] / K];
  const [bx, by] = [v.b[0] / K, v.b[1] / K];
  const largo = Math.hypot(bx - ax, by - ay);
  const mat = toon({ color: COLOR_VALLA[0], emissive: COLOR_VALLA[0], emissiveIntensity: 0.7 });
  const malla = new THREE.Mesh(new THREE.BoxGeometry(largo, 12, 4), mat);
  malla.position.copy(toV((v.a[0] + v.b[0]) / 2, (v.a[1] + v.b[1]) / 2, 6 * K));
  malla.rotation.y = -Math.atan2(by - ay, bx - ax);
  malla.castShadow = true;
  scene.add(malla);
  return { v, malla, mat, alto: 1 };
});
let luzRielNivel = 0;
let siguienteLuzBumper = 0;
const destelloBumper = lucesBumper.map(() => 0);
const LUZ = { riel: 300, bumper: 700, bumperSeg: 0.3 };

// bola: una de las 50 de PinDungeon (assets/bolas, convertidas por herramientas/convertir_bolas.py) que gira
// segun lo que recorre, para que se vea rodar. El brillo blanco de caricatura no gira: mira siempre a la luz
const R_BOLA = table.mesa.rBola / K;
const ballMat = toon({ color: "#ffffff" });
const ball = new THREE.Mesh(new THREE.SphereGeometry(R_BOLA, 24, 16), ballMat);
ball.castShadow = true;
scene.add(ball);
const glint = new THREE.Mesh(new THREE.SphereGeometry(2.2, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
const GLINT = new THREE.Vector3(-3.2, 6.2, 3.4);
scene.add(glint);
// liquid of the 6 glass balls: a sphere inside the glass cut by the surface plane, a disc on the cut,
// and bubbles and floating things on the surface. It does not roll with the ball; menu/liquid.ts moves it
const R_LIQ = 0.86 * R_BOLA;
const liqPlane = new THREE.Plane();
const liqGroup = new THREE.Group();
liqGroup.visible = false;
scene.add(liqGroup);
const liqBodyMat = toon({ color: "#ffffff", clippingPlanes: [liqPlane] });
const liqBody = new THREE.Mesh(new THREE.SphereGeometry(R_LIQ, 24, 16), liqBodyMat);
liqGroup.add(liqBody);
const liqTopMat = toon({ color: "#ffffff", side: THREE.DoubleSide });
const liqTop = new THREE.Mesh(new THREE.CircleGeometry(1, 24), liqTopMat);
liqGroup.add(liqTop);
const liqBubbleMat = new THREE.MeshBasicMaterial({ color: "#ffffff" });
const liqBubbles = Array.from({ length: 6 }, () => {
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.07 * R_BOLA, 6, 4), liqBubbleMat);
  liqGroup.add(m);
  return m;
});
// the glass over the liquid: the ball texture drops its glass pixels (alphaTest) and this thin shell, tinted
// with the color of the liquid, stands in for them (white glass over the liquid turned it gray in the palette)
const liqGlassMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.2 });
const liqGlass = new THREE.Mesh(new THREE.SphereGeometry(0.99 * R_BOLA, 24, 16), liqGlassMat);
liqGlass.renderOrder = 2; // after the floating things, which sit inside it
liqGroup.add(liqGlass);
let liqFloaters = []; // { f, sprite }
let liquido = null;
let liqDrive = createDrive();
const Z_AXIS = new THREE.Vector3(0, 0, 1);
const liqN = new THREE.Vector3();
const liqP = new THREE.Vector3();

// pixel sprite of a floating thing ('#' first color, 'o' second)
function floaterSprite(f) {
  const rows = SHAPES[f.shape] ?? [];
  const w = Math.max(1, ...rows.map((row) => row.length));
  const h = Math.max(1, rows.length);
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const g = cv.getContext("2d");
  rows.forEach((row, y) => {
    [...row].forEach((ch, x) => {
      if (ch === ".") return;
      g.fillStyle = "#" + (ch === "#" ? f.cols[0] : f.cols[1]);
      g.fillRect(x, y, 1, 1);
    });
  });
  const t = new THREE.CanvasTexture(cv);
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true }));
  const alto = 0.35 * R_BOLA;
  sp.scale.set((alto * w) / h, alto, 1);
  return sp;
}

function ponerLiquido(info) {
  for (const { sprite } of liqFloaters) {
    liqGroup.remove(sprite);
    sprite.material.map.dispose();
    sprite.material.dispose();
  }
  liqFloaters = [];
  const q = info.liquido;
  liquido = q ? createLiquid({ fill: q.fill, ramp: q.ramp, floaters: q.floaters ?? [] }, 7) : null;
  liqGroup.visible = !!liquido;
  liqDrive = createDrive();
  if (!liquido) return;
  liqTopMat.color.set("#" + q.ramp[0]);
  liqBodyMat.color.set("#" + q.ramp[1]);
  liqBubbleMat.color.set("#" + q.ramp[0]);
  liqGlassMat.color.set("#" + q.ramp[1]);
  liqFloaters = liquido.spec.floaters.map((f) => {
    const sprite = floaterSprite(f);
    sprite.renderOrder = 1;
    liqGroup.add(sprite);
    return { f, sprite };
  });
}

// a point of the liquid surface over (x, y) in ball units, a hair above it; null outside the sphere
function enSuperficie(x, y, out) {
  if (Math.abs(liqN.y) < 1e-3) return null;
  const h = (liquido.d0 - liqN.x * x - liqN.z * y) / liqN.y;
  if (x * x + h * h + y * y > 0.95) return null;
  return out.set(x, h, y).multiplyScalar(R_LIQ).addScaledVector(liqN, -0.03 * R_BOLA).add(ball.position);
}

// each frame: the liquid feels the ball's acceleration on the table, taken from the physics body's velocity
// (differences of positions jitter with the fixed physics step); on rails and stops it settles
function moverLiquido(dt) {
  if (!liquido || dt <= 0) return;
  const v = table.modo === "mesa" ? table.ball.getLinearVelocity() : null;
  const { ax, ay, kick } = driveStep(liqDrive, v ? v.x * PX : 0, v ? v.y * PX : 0, dt);
  stepLiquid(liquido, ax, ay, dt, TUNING.gravity, kick);
  const [nx, ny, nz] = surfaceNormal(liquido);
  liqN.set(nx, ny, nz);
  liqBody.position.copy(ball.position);
  liqGlass.position.copy(ball.position);
  liqPlane.set(liqN, -liqN.dot(ball.position) - liquido.d0 * R_LIQ);
  // the disc covers the cut, facing the air side
  liqTop.position.copy(ball.position).addScaledVector(liqN, liquido.d0 * R_LIQ);
  liqTop.quaternion.setFromUnitVectors(Z_AXIS, liqP.copy(liqN).negate());
  const rc = capRadius(liquido.d0) * R_LIQ * 0.98;
  liqTop.scale.set(rc, rc, 1);
  liqTop.visible = rc > 0.01;
  liqBubbles.forEach((m, i) => {
    const bb = liquido.bubbles[i];
    const p = bb ? enSuperficie(bb.x, bb.y, m.position) : null;
    m.visible = !!p;
  });
  for (const { f, sprite } of liqFloaters) {
    const [fx, fy] = floaterPos(liquido, f);
    sprite.visible = !!enSuperficie(fx, fy, sprite.position);
  }
}

const texturas = new THREE.TextureLoader();
const pixel = (t) => {
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
let bolas = [];
let bolaActual = null;
function guardarBola(id) {
  try {
    localStorage.setItem("pdd_bola", id);
  } catch {
    /* sin almacenamiento: no se recuerda */
  }
}
function leerBola() {
  try {
    return localStorage.getItem("pdd_bola");
  } catch {
    return null;
  }
}
function ponerBola(info) {
  bolaActual = info;
  const map = pixel(texturas.load(`assets/bolas/${info.id}.png`));
  map.repeat.set(1 / info.frames, 1);
  ballMat.map = map;
  ballMat.emissiveMap = info.luz ? pixel(texturas.load(`assets/bolas/${info.id}_luz.png`)) : null;
  if (ballMat.emissiveMap) ballMat.emissiveMap.repeat.set(1 / info.frames, 1);
  ballMat.emissive.set(info.luz ? "#ffffff" : "#000000");
  // glass balls: the glass pixels of the texture (alpha 96) are dropped and the liquid shows inside
  ballMat.alphaTest = info.liquido ? 0.5 : 0;
  ponerLiquido(info);
  ballMat.needsUpdate = true;
  guardarBola(info.id);
}
fetch("assets/bolas/bolas.json")
  .then((r) => r.json())
  .then((lista) => {
    bolas = lista;
    ponerBola(lista.find((b) => b.id === leerBola()) ?? lista.find((b) => b.id === DEFAULT_BALL) ?? lista[0]);
  })
  .catch(() => {});
const antes = new THREE.Vector3();
const giro = new THREE.Quaternion();
const eje = new THREE.Vector3();

const paletas = []; // { fl, pivot }
const aletas = new Map(); // spinner name -> { pivot, eje, a }: the flap turns on its axle (drawing only)
let aletasAntes = performance.now();
let embolo = null; // the 3D plunger, once the model is loaded
let leds = null; // the power LEDs on the right cabinet rail (null if the table has no rail)
let ledsCombo = null; // the combo LEDs on the left cabinet rail (null if the table has no rail)
let pianoVisual = null; // 3D interactive piano keys, lid, organ lamps & octave arc (only on piano table)
const destellos = new Map(); // nombre de pieza de fisica -> materiales que destellan

function quitarDelModelo(o) {
  o.parent.remove(o);
}

new GLTFLoader().load(MESAS[MESA].glb, (gltf) => {
  const root = gltf.scene;
  root.scale.setScalar(200); // metros a px de Gemini (1 px = 0.005 m)
  root.updateMatrixWorld(true);
  const mallas = [];
  root.traverse((o) => o.isMesh && mallas.push(o));
  for (const o of mallas) {
    const old = o.material;
    const mats = (Array.isArray(old) ? old : [old]).map((m) =>
      toon({ color: m.color, emissive: m.emissive, emissiveIntensity: Math.min(1, m.emissiveIntensity || 0), map: m.map || null })
    );
    o.material = Array.isArray(old) ? mats : mats[0];
    o.userData.matKey = Array.isArray(old) ? null : old.uuid;
    o.castShadow = o.receiveShadow = true;
    // las bolas del modelo eran de muestra: la bola de verdad es la de la fisica
    if (/^Pinball_/.test(o.name)) quitarDelModelo(o);
    // pieces this table leaves out of the game (mesaGemini.js QUITADAS)
    if (MESAS[MESA].quitar?.test(o.name)) {
      quitarDelModelo(o);
      continue;
    }
    // piezas que destellan al golpe: la tapa de cada bumper y el cuerpo de cofres, hazards y medallas
    const m = o.name.match(/^(Bumper_\w+?)_(GlowRing|CapBase)$|^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base|TopGem|Crest)$/);
    if (m) {
      const key = m[1] || m[3];
      o.userData.destella = true;
      if (!destellos.has(key)) destellos.set(key, []);
      destellos.get(key).push(...mats.map((mt) => ({ mt, base: mt.emissive.clone(), baseI: mt.emissiveIntensity })));
    }
  }
  leds = montarLeds(scene, mallas); // before juntarFijas merges the rail away
  ledsCombo = montarLedsCombo(scene, mallas);
  if (ES_PIANO) pianoVisual = montarPiano(mallas);
  fx3d.montarBumpers(mallas, table.bumpers, toV);
  juntarFijas(mallas);
  embolo = montarEmbolo(scene, mallas);
  window.__embolo = embolo; // piezas and bajadaMax, to check each table from the console
  // paletas: sus vertices vienen en coordenadas del mundo; se pasan a un pivote en el eje para girarlas
  for (const fl of table.flippers) {
    const lado = fl.def.right ? "Right" : "Left";
    const pivot = new THREE.Group();
    const eje = toV(fl.def.x, fl.def.y);
    pivot.position.copy(eje);
    for (const o of mallas.filter((x) => x.name.startsWith(`Flipper_${lado}_`))) {
      o.geometry = o.geometry.clone();
      o.geometry.applyMatrix4(o.matrixWorld);
      o.geometry.translate(-eje.x, 0, -eje.z);
      o.position.set(0, 0, 0);
      o.rotation.set(0, 0, 0);
      o.scale.set(1, 1, 1);
      o.parent.remove(o);
      pivot.add(o);
    }
    scene.add(pivot);
    paletas.push({ fl, pivot });
  }
  // spinner flaps: moved to a pivot on the axle, turned around the axle direction
  for (const sp of table.spinners) {
    const o = mallas.find((x) => x.name === `${sp.nombre}_Blade` && x.parent);
    if (!o) continue;
    const pivot = new THREE.Group();
    const centro = toV(sp.x, sp.y, sp.z);
    pivot.position.copy(centro);
    o.geometry = o.geometry.clone();
    o.geometry.applyMatrix4(o.matrixWorld);
    o.geometry.translate(-centro.x, -centro.y, -centro.z);
    o.position.set(0, 0, 0);
    o.rotation.set(0, 0, 0);
    o.scale.set(1, 1, 1);
    o.parent.remove(o);
    pivot.add(o);
    scene.add(pivot);
    const eje = new THREE.Vector3(Math.cos(sp.angulo), 0, Math.sin(sp.angulo)).normalize();
    aletas.set(sp.nombre, { pivot, eje, a: nuevaAleta() });
  }
  scene.add(root);
  window.__ready = true;
  requestAnimationFrame(loop);
  cargarSala();
});

// the room is loaded after the table, so the game starts as soon as its table is in
function cargarSala() {
  new GLTFLoader().load("assets/fondo_arcade.glb", (gltf) => {
    const root = gltf.scene;
    root.scale.setScalar(200);
    let neon = null;
    root.traverse((o) => {
      if (!o.isMesh) return;
      const m = o.material;
      o.material = toon({ color: m.color, emissive: m.emissive, emissiveIntensity: Math.min(1, m.emissiveIntensity || 0), map: m.map || null });
      if (o.name === "Arcade_A_Neon_Green") neon = o.material;
    });
    sala.add(root);
    if (neon) sala.add(letreroNeon(neon));
  });
}

// neon sign on the back wall where AGY's room had a copied alien: a flipper hitting a ball. Same size and
// place as that sign (cells of 0.10 m, centered at x -4.38 m and 2.92 m high, in front of the wall)
const LETRERO = ["00000001110", "00000011111", "00000011111", "00000001110", "11000000000", "11111000000", "01111111000", "00011111110"];
function letreroNeon(mat) {
  const CELDA = 20;
  const [cx, cy, z] = [-876, 584, -1310];
  const piezas = [];
  LETRERO.forEach((fila, j) => {
    for (const m of fila.matchAll(/1+/g)) {
      const largo = m[0].length;
      const g = new THREE.BoxGeometry(largo * CELDA, CELDA, 14);
      const x = cx + (m.index + largo / 2 - fila.length / 2) * CELDA;
      const y = cy + (LETRERO.length / 2 - j - 0.5) * CELDA;
      g.translate(x, y, z);
      piezas.push(g);
    }
  });
  return new THREE.Mesh(mergeGeometries(piezas, false), mat);
}

// Las piezas que no se mueven ni destellan se juntan en una malla por material: el mapa 05 trae 1078 mallas y
// cada una costaba un dibujo por pasada (color, normales y sombra). Se dejan sueltas las paletas, las que
// destellan y las que las zonas interactivas van a animar (mallas_animables del JSON).
function juntarFijas(mallas) {
  const animables = (MESAS[MESA].datos.zonas_interactivas ?? []).flatMap((z) => z.mallas_animables ?? []);
  const grupos = new Map();
  for (const o of mallas) {
    if (!o.parent || !o.userData.matKey || o.userData.destella || o.userData.bumperPop || /^Spinner_\w+_Blade$/.test(o.name)) continue;
    if (/^(Pinball_|Flipper_|Plunger)/.test(o.name) || animables.some((a) => o.name.startsWith(a))) continue;
    const g = o.geometry;
    const key = `${o.userData.matKey}|${Object.keys(g.attributes).sort().join(",")}|${g.index ? 1 : 0}`;
    if (!grupos.has(key)) grupos.set(key, []);
    grupos.get(key).push(o);
  }
  let antes = 0;
  let despues = 0;
  for (const lista of grupos.values()) {
    antes += lista.length;
    despues++;
    if (lista.length < 2) continue;
    const geos = lista.map((o) => o.geometry.clone().applyMatrix4(o.matrixWorld));
    const junta = mergeGeometries(geos, false);
    if (!junta) continue;
    const malla = new THREE.Mesh(junta, lista[0].material);
    malla.castShadow = malla.receiveShadow = true;
    malla.name = `Junta_${lista[0].name}`;
    for (const o of lista) o.parent.remove(o);
    scene.add(malla);
  }
  window.__mallas = { antes, despues };
}

function destellar(nombre, t) {
  const lista = destellos.get(nombre);
  if (!lista) return;
  for (const d of lista) {
    if (t > 0) {
      d.mt.emissive.set("#fee761");
      d.mt.emissiveIntensity = 0.9;
    } else {
      d.mt.emissive.copy(d.base);
      d.mt.emissiveIntensity = d.baseI;
    }
  }
}

function draw(now) {
  const b = table.ballPos();
  antes.copy(ball.position);
  ball.position.copy(toV(b.x, b.y, b.z + table.mesa.rBola));
  // the ball rides back a little with the plunger and shakes with it (drawing only, not physics)
  if (embolo) {
    embolo.actualizar(lanzador);
    ball.position.z += Math.max(0, tiron(lanzador)) * 8;
    ball.position.x += temblor(lanzador) * 0.5;
  }
  // rodar: gira alrededor del eje perpendicular al recorrido; el angulo es recorrido / radio
  const dx = ball.position.x - antes.x;
  const dz = ball.position.z - antes.z;
  const d = Math.hypot(dx, dz);
  if (d > 0.01 && d < 60) {
    eje.set(dz, 0, -dx).normalize();
    giro.setFromAxisAngle(eje, d / R_BOLA);
    ball.quaternion.premultiply(giro);
  }
  glint.position.copy(ball.position).add(GLINT);
  moverLiquido(Math.min(0.1, (now - (draw.antesLiq ?? now)) / 1000));
  draw.antesLiq = now;
  // bolas animadas (varios cuadros en la textura)
  if (bolaActual && bolaActual.frames > 1 && ballMat.map) {
    const f = Math.floor(now / bolaActual.frameMs) % bolaActual.frames;
    ballMat.map.offset.x = f / bolaActual.frames;
    if (ballMat.emissiveMap) ballMat.emissiveMap.offset.x = f / bolaActual.frames;
  }
  for (const p of paletas) p.pivot.rotation.y = -(p.fl.body.getAngle() - p.fl.reposo);
  const dtAletas = Math.min(0.1, (now - aletasAntes) / 1000);
  aletasAntes = now;
  for (const al of aletas.values()) {
    avanzarAleta(al.a, dtAletas);
    al.pivot.quaternion.setFromAxisAngle(al.eje, al.a.giro);
  }
  for (const bm of table.bumpers) {
    destellar(bm.nombre, bm.hit);
    // golpe nuevo: una de las dos luces salta al bumper y se apaga sola
    if (bm.hit > 0 && !bm.luz) {
      const i = siguienteLuzBumper++ % lucesBumper.length;
      lucesBumper[i].position.copy(toV(bm.x, bm.y, 30));
      destelloBumper[i] = LUZ.bumperSeg;
    }
    bm.luz = bm.hit > 0;
  }
  const dtLuz = Math.min(0.05, (now - (draw.antes ?? now)) / 1000);
  draw.antes = now;
  for (const vl of vallas) {
    const arriba = vl.v.golpes < VALLA_PASADAS;
    vl.alto = Math.max(0, Math.min(1, vl.alto + (arriba ? 5 : -3) * dtLuz));
    vl.malla.visible = vl.alto > 0.02;
    vl.malla.position.y = 6 - 14 * (1 - vl.alto);
    const color = vl.v.hit > 0 ? "#ffffff" : COLOR_VALLA[Math.min(vl.v.golpes, 1)];
    vl.mat.color.set(color);
    vl.mat.emissive.set(color);
  }
  lucesBumper.forEach((l, i) => {
    destelloBumper[i] = Math.max(0, destelloBumper[i] - dtLuz);
    l.intensity = LUZ.bumper * (destelloBumper[i] / LUZ.bumperSeg) ** 2;
  });
  // en el riel (y en los portales) la luz va con la bola, un poco arriba; prende y apaga suave
  const enRiel = table.modo === "riel" || table.modo === "portal";
  luzRielNivel = Math.max(0, Math.min(1, luzRielNivel + (enRiel ? 6 : -4) * dtLuz));
  luzRiel.intensity = LUZ.riel * luzRielNivel;
  luzRiel.position.copy(ball.position).y += 18;
  for (const bl of table.blancos) destellar(bl.nombre, bl.hit);
  pianoVisual?.actualizar(dtLuz, now);
  // deterministic micro-shake offset (exact zero when trauma == 0)
  const off = desplazamientoCamara(efectos.trauma, now / 1000);
  cam.position.set(CAM_BASE.x + off.x, CAM_BASE.y + off.y, CAM_BASE.z + off.z);
  camMesa.position.copy(cam.position);
  camMesa.updateMatrixWorld();
  const enEspera = table.modo === "lock" || table.modo === "kickout" || table.modo === "portal";
  fx3d.actualizar(dtLuz, {
    activa: enEspera,
    pos: ball.position,
    progreso: enEspera && table.timerTotal > 0 ? 1 - table.timer / table.timerTotal : 0,
  });
  postMat.uniforms.flash.value = efectos.flash > 0 ? (efectos.flash / 0.12) * 0.32 : 0;
  postMat.uniforms.flashColor.value.set(efectos.flashColor);
  postMat.uniforms.drainPulso.value = efectos.drainPulso > 0 ? (efectos.drainPulso / 0.28) * 0.6 : 0;
  const esFever = nivelCombo(efectos.combo) === "fever";
  postMat.uniforms.feverPulso.value = esFever ? 0.16 + 0.14 * (0.5 + 0.5 * Math.sin(now * 0.018)) : 0;
  if (overlay) {
    const pb = proyectar(b.x, b.y, b.z + table.mesa.rBola);
    overlay.registrarBola(pb.sx, pb.sy, table.modo, table.ballSpeed(), nivelCombo(efectos.combo), dtLuz);
    overlay.dibujar(efectos, now, dtLuz);
  }
  r.setRenderTarget(rt);
  r.render(scene, cam);
  const bg = scene.background;
  scene.background = null;
  scene.overrideMaterial = normalMat;
  r.setRenderTarget(rtN);
  r.render(scene, cam);
  scene.overrideMaterial = null;
  scene.background = bg;
  r.setRenderTarget(null);
  r.render(post, postCam);
}

// --- controles: teclado y tactil ------------------------------------------------------------------------
const FRANJA = { min: TUNING.skillMin, max: TUNING.skillMax };
const lanzador = crearLanzador();
const sfx = createSfx();
window.__sfx = sfx; // the shell buttons (gameShell.ts) play their sounds through it
// frames stop in a hidden tab, so the rail loop would keep going: cut it there
addEventListener("visibilitychange", () => {
  if (document.hidden) sfx.loop("rail_loop", false);
});
const flipDown = [false, false];
const setFlip = (i, v) => {
  // sound only on a real change: holding the key or a second finger doesn't retrigger it
  if (flipDown[i] !== v) sfx.play(v ? "flipper_up" : "flipper_down");
  flipDown[i] = v;
  table.setFlipper(i, v);
};
let tickStep = -1;
function plunger(v) {
  // al terminar la partida, Espacio o un toque empiezan otra
  if (v && table.gameOver) {
    table.nuevaPartida();
    sfx.play("ball_serve");
    efectos = crearEfectos(leerBestActual());
    marcador.setBest(efectos.bestScore);
    window.__efectos = efectos;
    if (ES_PIANO) {
      pianoState = createPianoState();
      pianoVisual?.setOctava(0, false);
      pianoVisual?.setLamparasPalco(0);
    }
    return;
  }
  if (v && table.inLane && lanzador.fase !== "cargando") empezar(lanzador);
  if (!v && lanzador.fase === "cargando") {
    const c = soltar(lanzador);
    sfx.play(releaseSound(c));
    table.launch(c);
    registrarEvento(efectos, { kind: "launch", carga: c });
    fx3d.chispas(ball.position, 4 + Math.round(c * 12), RECETAS.launch, 0.7 + c * 0.5);
  }
}
// what the displays read each frame; the band only shows while this ball still has its skill shot
function estadoCarga() {
  const franja = table.skillListo ? FRANJA : null;
  const c = cargaMostrada(lanzador);
  return {
    cargando: lanzador.fase === "cargando",
    visible: lanzador.fase !== "listo",
    pct: porcentaje(c),
    enFranja: enFranja(c, franja),
    franja,
    zona: zona(c, franja),
  };
}
addEventListener("keydown", (e) => {
  if (e.repeat) return;
  if (e.code === "KeyZ" || e.code === "ArrowLeft") setFlip(0, true);
  if (e.code === "Slash" || e.code === "KeyM" || e.code === "ArrowRight") setFlip(1, true);
  if (e.code === "Space") {
    e.preventDefault();
    plunger(true);
  }
  // B cambia de bola (para probar las de PinDungeon mientras se hace el selector)
  if (e.code === "KeyT") cambiarMesa();
  if (e.code === "KeyN") {
    music.toggleMute();
    sfx.play(uiSound("music", { musicOn: !music.isMuted() }), 1, 0, UI_GAIN);
  }
  if (e.code === "KeyB" && bolas.length) {
    const i = (bolas.indexOf(bolaActual) + 1) % bolas.length;
    ponerBola(bolas[i]);
    marcador.avisar(bolas[i].nombre.toUpperCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""), 1.2);
  }
});
addEventListener("keyup", (e) => {
  if (e.code === "KeyZ" || e.code === "ArrowLeft") setFlip(0, false);
  if (e.code === "Slash" || e.code === "KeyM" || e.code === "ArrowRight") setFlip(1, false);
  if (e.code === "Space") plunger(false);
});
// tactil: mitad izquierda = paleta izquierda; mitad derecha = paleta derecha, o el lanzador si la bola espera
const touches = new Map();
// Reddit shows the game in an iframe: preventDefault keeps the click from focusing it, so focus by hand
// or the keyboard keeps going to the Reddit page
window.focus();
// inside Reddit the frame can't take the focus by itself: until the player clicks it, the keys go to the
// page, so on a computer the score display asks for that click (gameShell.ts shows the big notice too)
const PIDE_CLIC = "CLICK TO PLAY";
const escritorio = matchMedia("(hover: hover) and (pointer: fine)").matches;
function avisoFoco() {
  if (!escritorio) return;
  const conFoco = document.hasFocus();
  if (!conFoco) marcador.avisar(PIDE_CLIC, 1e6);
  else if (marcador.mensaje === PIDE_CLIC) marcador.mensajeHasta = 0;
}
addEventListener("focus", avisoFoco);
addEventListener("blur", avisoFoco);
avisoFoco();
canvas.addEventListener("pointerdown", (e) => {
  e.preventDefault();
  window.focus();
  const rect = canvas.getBoundingClientRect();
  const side = e.clientX - rect.left < rect.width / 2 ? "L" : "R";
  const what = table.gameOver || (side === "R" && table.inLane) ? "P" : side;
  touches.set(e.pointerId, what);
  if (what === "L") setFlip(0, true);
  else if (what === "R") setFlip(1, true);
  else plunger(true);
});
const release = (e) => {
  const what = touches.get(e.pointerId);
  touches.delete(e.pointerId);
  if (what === "L") setFlip(0, false);
  else if (what === "R") setFlip(1, false);
  else if (what === "P") plunger(false);
};
canvas.addEventListener("pointerup", release);
canvas.addEventListener("pointercancel", release);

// --- animaciones: cada cosa de la mesa tiene su nivel (ver marcador.js) ---------------------------------
const NOMBRES = {
  ...{ cripta: "CRYPT", balcon: "BALCONY", domo: "DOME", u: "U-TURN", torre: "TOWER", hotel: "ELEVATOR", metro: "SUBWAY" },
  ...(MESAS[MESA].rieles ?? {}),
};
const GRANDES = {
  balcon: { titulo: "BALCONY!", dibujo: "estrella" },
  hotel: { titulo: "ROOFTOP!", dibujo: "estrella" },
  ...(ES_PIANO
    ? {
        r2: { titulo: "GRAND HARP!", dibujo: "estrella" },
        r4: { titulo: "GLISSANDO!", dibujo: "estrella" },
        vuk: { titulo: "RESONANCE!", dibujo: "estrella" },
      }
    : {}),
};
const PORTAL = { hotel: "GOING UP", metro: "UNDERGROUND", resonance: "RESONANCE VUK" };
function efecto(ev) {
  for (const c of eventCues(ev)) sfx.play(c.name, 1, c.delay);
  music.duck(ev.kind, ev.riel);
  if (pianoState && pianoSynth) {
    const res = pianoForEvent(pianoState, ev);
    if (res.triggers.length) {
      pianoSynth.play(res.triggers);
      pianoVisual?.pulsarNotas(res.triggers);
    }
    if (ev.kind === "rail_in" && ev.riel === "r1") pianoVisual?.pulsarDomo();
    if (ev.kind === "portal" && ev.portal === "resonance") pianoVisual?.pulsarScoop();
    pianoVisual?.setOctava(res.octaveCompleted ? 0 : res.octaveStep, res.octaveCompleted);
    if (res.octaveCompleted) {
      const bonus = table.sumar("octava");
      marcador.animar("grande", { titulo: "OCTAVE BONUS!", puntos: bonus, dibujo: "estrella" });
      tablero.reaccion("grande");
      fx3d.chispas(ball.position, 22, RECETAS.grande, 1.4);
      fx3d.onda(ball.position, 30, "#fee761");
    }
  }
  const nivel = (tipo, datos) => {
    marcador.animar(tipo, datos);
    tablero.reaccion(tipo === "gameover" ? "fin" : tipo);
  };
  const mas = (p) => `+${conComas(p)}`;
  const fb = table.ballPos();
  const ex = ev.x ?? fb.x;
  const ey = ev.y ?? fb.y;
  const ez = ev.z ?? fb.z + 14 * K;
  const { sx, sy } = proyectar(ex, ey, ez);
  fxPos.set(ex / K - 200, ez / K, ey / K - 380);
  if (ev.kind === "flipper") {
    overlay?.destelloPaleta(sx, sy, Boolean(ev.right));
    fx3d.chispas(fxPos, 4, RECETAS.sling, 0.7);
    return;
  }
  registrarEvento(efectos, { ...ev, sx, sy });
  switch (ev.kind) {
    case "bumper":
      nivel("chico", { texto: mas(ev.puntos) });
      fx3d.popBumper(ev.nombre);
      fx3d.chispas(fxPos, 8, RECETAS.bumper);
      fx3d.onda(fxPos, 22, "#fee761");
      break;
    case "blanco":
      nivel("chico", { texto: mas(ev.puntos) });
      fx3d.chispas(fxPos, 10, RECETAS.blanco);
      fx3d.onda(fxPos, 18, "#f77622");
      break;
    case "spinner": {
      nivel("chico", { texto: mas(ev.puntos) });
      const al = aletas.get(ev.nombre);
      if (al) girarAleta(al.a, ev.vueltas);
      break;
    }
    case "sling":
      tablero.reaccion("chico");
      fx3d.chispas(fxPos, 4, RECETAS.sling, 0.75);
      break;
    case "rail_in":
      if (NOMBRES[ev.riel]) nivel("mediano", { titulo: NOMBRES[ev.riel], sub: "RAMP" });
      break;
    case "portal":
      nivel("mediano", { titulo: NOMBRES[ev.portal] ?? "PORTAL", sub: PORTAL[ev.portal] });
      fx3d.chispas(fxPos, 12, RECETAS.blanco);
      fx3d.onda(fxPos, 24, "#f77622");
      break;
    case "rail_out":
      if (GRANDES[ev.riel]) nivel("grande", { ...GRANDES[ev.riel], puntos: ev.puntos });
      else nivel("mediano", { titulo: NOMBRES[ev.riel] ?? "RAIL", sub: mas(ev.puntos) });
      if ((ev.puntos ?? 0) >= 1500) {
        fx3d.chispas(fxPos, 20, RECETAS.grande, 1.35);
        fx3d.onda(fxPos, 28, "#2ce8f5");
      }
      break;
    case "lock":
      if (ES_PIANO) {
        // balcony of the Grand Piano: one lamp per visit (the third one also sends a "sinfonia" event)
        nivel("mediano", { titulo: `BALCONY ${ev.luces}/3`, sub: mas(ev.puntos) });
        pianoVisual?.pulsarTapa();
        pianoVisual?.setLamparasPalco(ev.luces);
        fx3d.chispas(fxPos, 16, RECETAS.grande, 1.2);
        fx3d.onda(fxPos, 26, "#e43b44");
        break;
      }
      nivel("grande", { titulo: "CRYPT LOCK", puntos: ev.puntos, dibujo: "calavera" });
      fx3d.chispas(fxPos, 20, RECETAS.grande, 1.35);
      fx3d.onda(fxPos, 28, "#2ce8f5");
      break;
    case "sinfonia":
      nivel("grande", { titulo: "SYMPHONY!", puntos: ev.puntos, dibujo: "estrella" });
      pianoVisual?.setLamparasPalco(0, true);
      fx3d.chispas(fxPos, 30, RECETAS.grande, 1.6);
      fx3d.onda(fxPos, 34, "#fee761");
      break;
    case "kickout":
      nivel("mediano", { titulo: "KICKOUT", sub: mas(ev.puntos) });
      fx3d.chispas(fxPos, 12, RECETAS.blanco);
      fx3d.onda(fxPos, 24, "#f77622");
      break;
    case "valla":
      nivel("mediano", { titulo: "SAVED!", sub: ev.quedan ? `${ev.quedan} GATE LEFT` : "GATE DOWN" });
      fx3d.chispas(fxPos, 12, RECETAS.valla);
      fx3d.onda(fxPos, 20, "#2ce8f5");
      break;
    case "skill":
      nivel("mediano", { titulo: "SKILL SHOT!", sub: mas(ev.puntos) });
      leds?.acertar();
      fx3d.chispas(fxPos, 20, RECETAS.grande, 1.35);
      fx3d.onda(fxPos, 28, "#2ce8f5");
      break;
    case "drain":
      nivel("fin", { titulo: "BALL LOST" });
      fx3d.chispas(fxPos, 8, ["#e43b44", "#a22633"], 0.6);
      break;
    case "game_over":
      // daily games count for this post's best (the one that can be shared); free play for this table's
      {
        const r = recordGame(ALMACEN, ev.score, MODO === "daily" ? { mode: "daily", key: dailyKey(POST_ID, Date.now()) } : { mode: "free", table: MESA });
        if (r.newBest && ev.score > 0) sfx.play("new_record", 1, NEW_RECORD_DELAY);
      }
      nivel("gameover");
      break;
  }
}
window.__efecto = efecto; // para probar las animaciones desde la consola o las capturas
window.__efectos = efectos;
window.__mesa = table;

// --- ciclo: fisica a paso fijo, dibujo y medidor ------------------------------------------------------
let frames = 0;
let worst = 0;
let fpsText = "";
let lastFpsAt = performance.now();
let last = performance.now();
let acc = 0;
window.__stats = { fps: 0, worstMs: 0, samples: [] };
let fotoDesde = null;
function tomarFoto() {
  const c = document.createElement("canvas");
  c.width = LW;
  c.height = LH;
  c.getContext("2d").drawImage(canvas, encuadre.x0, encuadre.y0, LW, LH, 0, 0, LW, LH);
  const a = document.createElement("a");
  a.href = c.toDataURL("image/png");
  a.download = `${MESA}.png`;
  a.click();
}
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  worst = Math.max(worst, now - last);
  last = now;
  avanzar(lanzador, dt);
  // ratchet tick every 10 % of charge, higher as it fills
  if (lanzador.fase === "cargando") {
    const pct = porcentaje(cargaMostrada(lanzador));
    const step = Math.floor(pct / 10);
    if (step !== tickStep) {
      const c = chargeCue(pct);
      sfx.play(c.name, c.rate);
    }
    tickStep = step;
  } else tickStep = -1;
  if (efectos.hitstop <= 0) {
    acc += dt;
    let n = 0;
    while (acc >= DT && n < 12) {
      table.step(DT);
      acc -= DT;
      n++;
    }
  }
  for (const ev of table.events.splice(0)) {
    efecto(ev);
  }
  // the rolling sound lasts exactly as long as the ball rides a rail (ramps, lock exits, portals)
  sfx.loop("rail_loop", table.modo === "riel");
  if (pianoState && pianoSynth) {
    const rp = table.railProgress();
    const step = stepPianoRail(pianoState, rp);
    if (step.triggers.length) {
      pianoSynth.play(step.triggers);
      pianoVisual?.pulsarNotas(step.triggers);
      music.duck("piano_rail");
    }
    if (step.organLamp !== null) pianoVisual?.pulsarLamparaOrgano(step.organLamp);
    if (step.lidPeak) {
      pianoVisual?.pulsarTapa();
      fx3d.chispas(ball.position, 18, RECETAS.grande, 1.25);
      fx3d.onda(ball.position, 26, "#fee761");
    }
    if (rp?.nombre === "r1" && rp.progress > 0.25 && rp.progress < 0.5) pianoVisual?.pulsarDomo();
    if (step.melodyTitle) marcador.avisar(step.melodyTitle, 1.4);
  }
  const { nuevoRecord, comboCerrado } = avanzarEfectos(efectos, dt, table.score);
  if (comboCerrado) sfx.play("combo_pop");
  if (nuevoRecord) {
    music.duck("new_record");
    if (pianoState && pianoSynth) {
      const nr = pianoForEvent(pianoState, { kind: "new_record" });
      pianoSynth.play(nr.triggers);
      pianoVisual?.pulsarNotas(nr.triggers);
      pianoVisual?.pulsarTapa();
    }
    marcador.animar("mediano", { titulo: "NEW RECORD!", sub: conComas(table.score) });
    tablero.reaccion("grande");
    fx3d.chispas(ball.position, 20, RECETAS.grande, 1.4);
  }
  draw(now);
  if (FOTO && embolo && fotoDesde !== -1) { // embolo is set once the model is loaded
    fotoDesde ??= now;
    if (now - fotoDesde > 1500) {
      fotoDesde = -1;
      tomarFoto();
    }
  }
  const carga = estadoCarga();
  marcador.dibujar(
    { score: table.score, bola: table.bola, gameOver: table.gameOver, ayuda: AYUDA.otra, enCarril: table.inLane && !table.gameOver, tactil, carga },
    dt
  );
  leds?.actualizar(carga, dt, now);
  ledsCombo?.actualizar(
    { hits: efectos.combo, progreso: efectos.comboTimer / COMBO_VENTANA, nivel: nivelCombo(efectos.combo) },
    now
  );
  tablero.setCalor(calorCombo(efectos.combo));
  tablero.dibujar(dt, table.gameOver);
  frames++;
  if (now - lastFpsAt >= 1000) {
    const fps = (frames * 1000) / (now - lastFpsAt);
    Object.assign(window.__stats, { fps, worstMs: worst });
    window.__stats.samples.push(fps);
    fpsText = `${fps.toFixed(0)} fps`;
    frames = 0;
    worst = 0;
    lastFpsAt = now;
  }
  hud.textContent = fpsText;
  requestAnimationFrame(loop);
}
window.__table = table;
