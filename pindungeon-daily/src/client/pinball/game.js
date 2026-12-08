// The playable Gemini table: the 3D model (GLB) drawn as pixel art with toon, and the physics of
// tablePhysics.js. The ball and the flippers move; bumpers and targets flash when hit.
//
// Drawing coordinates: px of the Gemini table (400 x 760). In three: X = x - 200, Y = z, Z = y - 380.
// The physics uses those px x1.28 (see geminiTable.js).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { LW, LH, PALETTE_SHADER, toon } from "./render.js";
import { GeminiTable, PX, TUNING, GATE_PASSES } from "./tablePhysics.js";
import { K, CENTER_PEG, REMOVED } from "./geminiTable.js";
import { Scoreboard, withCommas } from "./scoreboard.js";
import { Backglass } from "./backglass.js";
import { advance, shownCharge, createLauncher, start, inBand, percent, letGo, shake, tug, zone } from "./launcher.ts";
import { mountLeds, mountLedsCombo } from "./railLeds.js";
import { createSfx } from "./audio.ts";
import { UI_GAIN, uiSound } from "../menu/uiSound.ts";
import { chargeCue, eventCues, NEW_RECORD_DELAY, releaseSound } from "./sfx.ts";
import { advanceFlap, rotateFlap, newFlap } from "./spinnerFlap.ts";
import { mountPlunger } from "./plunger3d.js";
import {
  COMBO_WINDOW,
  advanceEffects,
  comboHeat,
  createEffects,
  cameraOffset,
  comboLevel,
  registerEvent,
} from "./effects.ts";
import { createOverlay2d } from "./overlay2d.js";
import { RECIPES, createEffects3d } from "./effects3d.js";
import { readNightCityTable } from "./nightCityTable.js";
import { readAgyTable } from "./agyTable.js";
import { readPianoTable } from "./pianoTable.js";
import { mountPiano } from "./pianoInteraction.js";
import geminiData from "./table_gemini.json";
import nocturnaData from "./table_nocturna.json";
import ciberciudadData from "./table_ciberciudad.json";
import espacioData from "./table_espacio.json";
import temploData from "./table_templo.json";
import pianoData from "./table_piano.json";
import { context } from "@devvit/web/client";
import { TABLES, TABLE_NAMES, isTable, tableOfDay } from "../../shared/tables.ts";
import { DEFAULT_BALL, browserStore, dailyKey, readDailyBest, readTableBest, recordGame } from "../menu/records.ts";
import { pickTable, readPlayChoice, savePlayChoice } from "../menu/play.ts";
import { SHAPES, capRadius, createDrive, createLiquid, driveStep, floaterPos, stepLiquid, surfaceNormal } from "../menu/liquid.ts";
import { createMusicPlayer } from "../audio/music.ts";
import { trackForTable } from "../audio/musicRules.ts";
import { createPianoState, pianoForEvent, stepPianoRail } from "../audio/pianoRules.ts";
import { createPianoSynth } from "../audio/pianoSynth.ts";

// the five tables of the daily rotation (shared/tables.ts): name on the score display and the names of
// their rails for the animations. For testing: ?mesa=<id>, the T key, or a tap on the board above
const TABLE_LIST = {
  nocturna: { payload: nocturnaData, glb: "assets/mapa_05_nocturna.glb", read: readNightCityTable, nombre: TABLE_NAMES.nocturna },
  gemini: { payload: geminiData, glb: "assets/mapa3d_v3.glb", nombre: TABLE_NAMES.gemini, takeOut: REMOVED },
  ciberciudad: {
    payload: ciberciudadData,
    glb: "assets/mapa_02_ciberciudad.glb",
    read: readAgyTable,
    nombre: TABLE_NAMES.ciberciudad,
    takeOut: CENTER_PEG,
    rails: { r1: "CYBER RAMP", r2: "U-TURN", r3: "TOWER" },
  },
  espacio: {
    payload: espacioData,
    glb: "assets/mapa_03_espacio.glb",
    read: readAgyTable,
    nombre: TABLE_NAMES.espacio,
    takeOut: CENTER_PEG,
    rails: { r1: "ORBIT", r2: "HYPERSPACE" },
  },
  templo: {
    payload: temploData,
    glb: "assets/mapa_04_templo.glb",
    read: readAgyTable,
    nombre: TABLE_NAMES.templo,
    takeOut: CENTER_PEG,
    rails: { r1: "BRIDGE", r2: "GOLEM" },
  },
  piano: {
    payload: pianoData,
    glb: "assets/mapa_06_piano.glb",
    read: readPianoTable,
    nombre: TABLE_NAMES.piano,
    takeOut: CENTER_PEG,
    rails: { r1: "SOLOIST", r2: "GRAND HARP", r3: "ORGAN LOFT", r4: "KEYBOARD", vuk: "RESONANCE", boothRight: "BALCONY", boothLeft: "BALCONY" },
  },
};
// outside Reddit (itch.io build to test with friends) only map 05 goes: the Gemini table copies the
// Space Cadet layout and is not shared
if (import.meta.env.MODE === "itch") delete TABLE_LIST.gemini;
// the table of this Reddit post (saved when the post was made), or null outside Reddit and on old posts
function readPostTable() {
  try {
    const t = context.postData?.table;
    return isTable(t) && TABLE_LIST[t] ? t : null;
  } catch {
    return null; // itch.io build or local file: no Devvit host
  }
}
const POST_TABLE = readPostTable();
const POST_ID = (() => {
  try {
    return context.postId ?? null;
  } catch {
    return null; // itch.io build or local file: no Devvit host
  }
})();
const STORE = browserStore();
const AVAILABLE = TABLES.filter((t) => TABLE_LIST[t]);
// what the menu's PLAY screen chose: the daily table or free play on one table (?mesa= for testing)
const CHOSEN = pickTable({
  query: new URLSearchParams(location.search).get("mesa"),
  choice: readPlayChoice(STORE, AVAILABLE),
  postTable: POST_TABLE,
  dayTable: tableOfDay(Date.now()),
  available: AVAILABLE,
});
savePlayChoice(STORE, { mode: "daily" }); // the choice is for this opening only
const TABLE = CHOSEN.table;
const MODO = CHOSEN.mode;
const music = createMusicPlayer(trackForTable(TABLE));
window.__music = music;
const ES_PIANO = TABLE === "piano";
let pianoState = ES_PIANO ? createPianoState() : null;
const pianoSynth = ES_PIANO ? createPianoSynth(music.isMuted()) : null;
if (pianoSynth) {
  music.onChange((m) => pianoSynth.setMuted(m));
  window.__pianoSynth = pianoSynth;
}
function changeTable() {
  const list = Object.keys(TABLE_LIST);
  if (list.length < 2) return;
  const other = list[(list.indexOf(TABLE) + 1) % list.length];
  try {
    localStorage.setItem("pdd_mesa", other);
  } catch {
    /* no storage: only with ?mesa= */
  }
  const url = new URL(location.href);
  url.searchParams.set("mesa", other);
  location.replace(url);
}

const DT = 1 / 240;
// dev: ?foto=1 downloads a clean 288 x 512 shot of the table (menu thumbnails, tools/thumbnails.py)
const PHOTO = new URLSearchParams(location.search).has("foto");
if (PHOTO) music.pause();
const canvas = document.getElementById("c");
const hud = document.getElementById("hud");
const help = document.getElementById("help");
const scoreboard = new Scoreboard(document.getElementById("dmd"));
const backglass = new Backglass(document.getElementById("backglass"));
const readCurrentBest = () =>
  MODO === "daily" ? readDailyBest(STORE, dailyKey(POST_ID, Date.now())) : readTableBest(STORE, TABLE);
let effects = createEffects(readCurrentBest());
scoreboard.setBest(effects.bestScore);
const fxCanvas = document.getElementById("fx");
const overlay = fxCanvas ? createOverlay2d(fxCanvas) : null;
// a daily post keeps its table: a tap on the board only switches tables outside Reddit
if (!POST_TABLE) document.getElementById("backglass").addEventListener("pointerdown", changeTable);
scoreboard.notify(MODO === "free" ? "FREE PLAY" : TABLE_LIST[TABLE].nombre, 2.5);
const table = new GeminiTable(TABLE_LIST[TABLE].payload, { read: TABLE_LIST[TABLE].read });
// phone (touch) or computer (keyboard): changes the help on screen; both controls always work
const touch = matchMedia("(pointer: coarse)").matches;
const HELP = touch
  ? { game: "Tap left / right half: flippers \u00b7 hold right half to launch", other: "TAP TO PLAY" }
  : { game: "Z/\u2190 \u00b7 M/\u2192 flippers \u00b7 Space launch \u00b7 B ball \u00b7 N music", other: "PRESS SPACE" };
help.textContent = HELP.game;

// from top to bottom: the illustrated board, the score display and the table, like the front of a machine. The table
// and the score display are always shown in full; the board uses what is left (between 0.22 and 0.34 of the width)
function arrange() {
  const dmd = document.getElementById("dmd");
  const bg = document.getElementById("backglass");
  const TABLE = 512 / 288;
  const DMD = 1 / 4;
  const [BG_MIN, BG_MAX] = [0.22, 0.34];
  const w = Math.floor(Math.min(innerWidth, innerHeight / (TABLE + DMD + BG_MIN)));
  const H = Math.round(128 * Math.min(BG_MAX, Math.max(BG_MIN, innerHeight / w - TABLE - DMD)));
  backglass.measure(H);
  const hBg = Math.round((backglass.H * w) / 128);
  const hDmd = Math.round(w / 4);
  const tableH = Math.round((w * 512) / 288);
  const top = Math.max(0, Math.floor((innerHeight - hBg - hDmd - tableH) / 2));
  const left = Math.floor((innerWidth - w) / 2);
  Object.assign(bg.style, { left: `${left}px`, top: `${top}px`, width: `${w}px`, height: `${hBg}px` });
  Object.assign(dmd.style, { left: `${left}px`, top: `${top + hBg}px`, width: `${w}px`, height: `${hDmd}px` });
  if (fxCanvas) Object.assign(fxCanvas.style, { left: `${left}px`, top: `${top + hBg + hDmd}px`, width: `${w}px`, height: `${tableH}px` });
  frame({ left, top: top + hBg + hDmd, w, h: tableH });
}
const toV = (x, y, z = 0) => new THREE.Vector3(x / K - 200, z / K, y / K - 380);

// --- dibujo ---------------------------------------------------------------------------------------------
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: PHOTO });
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
const tableCam = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
tableCam.position.copy(CAM_BASE);
tableCam.lookAt(0, 0, 30);
const projVec = new THREE.Vector3();
const fxPos = new THREE.Vector3();
function projectPoint(x, y, z = 14 * K) {
  projVec.set(x / K - 200, z / K, y / K - 380).project(tableCam);
  return {
    sx: (projVec.x * 0.5 + 0.5) * LW,
    sy: (0.5 - projVec.y * 0.5) * LH,
  };
}
const fx3d = createEffects3d(scene);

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

// AGY's arcade room around the machine (tools/clean_arcade_room.py makes the copy with original
// art). It only shows on a wide screen: there the canvas covers the whole window and the camera sees past
// the table, which stays exactly where it was. A narrow screen (phone) keeps the canvas on the table only
const sala = new THREE.Group();
sala.visible = false;
scene.add(sala);
// the frame of the table on the screen (css px), from acomodar()
let framing = { x0: 0, y0: 0 }; // where the table starts on the render canvas (render px)
function frame(m) {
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
  framing = { x0, y0 };
  const leftSide = -alto * (LW / LH) - x0 * u;
  const up = alto + y0 * u;
  cam.projectionMatrix.makePerspective(leftSide, leftSide + rw * u, up, up - rh * u, cam.near, cam.far);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  sala.visible = ancho;
}
arrange();
addEventListener("resize", arrange);

const amb = new THREE.AmbientLight("#ffffff", 1.15);
const sun = new THREE.DirectionalLight("#ffffff", 2.4);
sun.position.set(-330, 700, -300);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -300, right: 300, top: 480, bottom: -480, near: 10, far: 2000 });
sun.shadow.bias = -0.002;
scene.add(amb, sun, sun.target);

// game lights: one follows the ball while it goes along a rail (it lights the rail it is on) and two take turns
// for the bumper flash. They are always in the scene (at intensity 0 when unused): adding or
// removing lights forces the materials to recompile and causes stutters
const wireLight = new THREE.PointLight("#2ce8f5", 0, 90, 1);
const bumperLights = [0, 1].map(() => new THREE.PointLight("#feae34", 0, 110, 1));
scene.add(wireLight, ...bumperLights);
// outlane gates: one neon bar per gate. Cyan with 2 passes left, orange with 1, white on a
// hit; when they run out it sinks into the table and comes back up with the next ball
const GATE_COLOR = ["#2ce8f5", "#f77622"];
const gates = table.gates.map((v) => {
  const [ax, ay] = [v.a[0] / K, v.a[1] / K];
  const [bx, by] = [v.b[0] / K, v.b[1] / K];
  const span = Math.hypot(bx - ax, by - ay);
  const mat = toon({ color: GATE_COLOR[0], emissive: GATE_COLOR[0], emissiveIntensity: 0.7 });
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(span, 12, 4), mat);
  mesh.position.copy(toV((v.a[0] + v.b[0]) / 2, (v.a[1] + v.b[1]) / 2, 6 * K));
  mesh.rotation.y = -Math.atan2(by - ay, bx - ax);
  mesh.castShadow = true;
  scene.add(mesh);
  return { v, mesh, mat, alto: 1 };
});
let wireLightLevel = 0;
let nextBumperLight = 0;
const bumperFlash = bumperLights.map(() => 0);
const LIGHT = { wire: 300, bumper: 700, bumperSeg: 0.3 };

// ball: one of our own balls (assets/balls, converted by tools/convert_balls.py) that spins
// with the distance it travels, so it is seen rolling. The white cartoon shine does not spin: it always faces the light
const R_BALL = table.mesa.rBall / K;
const ballMat = toon({ color: "#ffffff" });
const ball = new THREE.Mesh(new THREE.SphereGeometry(R_BALL, 24, 16), ballMat);
ball.castShadow = true;
scene.add(ball);
const glint = new THREE.Mesh(new THREE.SphereGeometry(2.2, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
const GLINT = new THREE.Vector3(-3.2, 6.2, 3.4);
scene.add(glint);
// liquid of the 6 glass balls: a sphere inside the glass cut by the surface plane, a disc on the cut,
// and bubbles and floating things on the surface. It does not roll with the ball; menu/liquid.ts moves it
const R_LIQ = 0.86 * R_BALL;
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
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.07 * R_BALL, 6, 4), liqBubbleMat);
  liqGroup.add(m);
  return m;
});
// the glass over the liquid: the ball texture drops its glass pixels (alphaTest) and this thin shell, tinted
// with the color of the liquid, stands in for them (white glass over the liquid turned it gray in the palette)
const liqGlassMat = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.2 });
const liqGlass = new THREE.Mesh(new THREE.SphereGeometry(0.99 * R_BALL, 24, 16), liqGlassMat);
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
  const alto = 0.35 * R_BALL;
  sp.scale.set((alto * w) / h, alto, 1);
  return sp;
}

function setLiquid(info) {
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
function onSurface(x, y, out) {
  if (Math.abs(liqN.y) < 1e-3) return null;
  const h = (liquido.d0 - liqN.x * x - liqN.z * y) / liqN.y;
  if (x * x + h * h + y * y > 0.95) return null;
  return out.set(x, h, y).multiplyScalar(R_LIQ).addScaledVector(liqN, -0.03 * R_BALL).add(ball.position);
}

// each frame: the liquid feels the ball's acceleration on the table, taken from the physics body's velocity
// (differences of positions jitter with the fixed physics step); on rails and stops it settles
function moveLiquid(dt) {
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
    const p = bb ? onSurface(bb.x, bb.y, m.position) : null;
    m.visible = !!p;
  });
  for (const { f, sprite } of liqFloaters) {
    const [fx, fy] = floaterPos(liquido, f);
    sprite.visible = !!onSurface(fx, fy, sprite.position);
  }
}

const textures = new THREE.TextureLoader();
const pixel = (t) => {
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
let balls = [];
let currentBall = null;
function saveBall(id) {
  try {
    localStorage.setItem("pdd_bola", id);
  } catch {
    /* no storage: not remembered */
  }
}
function readBall() {
  try {
    return localStorage.getItem("pdd_bola");
  } catch {
    return null;
  }
}
function setBall(info) {
  currentBall = info;
  const map = pixel(textures.load(`assets/balls/${info.id}.png`));
  map.repeat.set(1 / info.frames, 1);
  ballMat.map = map;
  ballMat.emissiveMap = info.luz ? pixel(textures.load(`assets/balls/${info.id}_luz.png`)) : null;
  if (ballMat.emissiveMap) ballMat.emissiveMap.repeat.set(1 / info.frames, 1);
  ballMat.emissive.set(info.luz ? "#ffffff" : "#000000");
  // glass balls: the glass pixels of the texture (alpha 96) are dropped and the liquid shows inside
  ballMat.alphaTest = info.liquido ? 0.5 : 0;
  setLiquid(info);
  ballMat.needsUpdate = true;
  saveBall(info.id);
}
fetch("assets/balls/balls.json")
  .then((r) => r.json())
  .then((list) => {
    balls = list;
    setBall(list.find((b) => b.id === readBall()) ?? list.find((b) => b.id === DEFAULT_BALL) ?? list[0]);
  })
  .catch(() => {});
const before = new THREE.Vector3();
const spin = new THREE.Quaternion();
const axis = new THREE.Vector3();

const flipperDefs = []; // { fl, pivot }
const flaps = new Map(); // spinner name -> { pivot, eje, a }: the flap turns on its axle (drawing only)
let prevFlaps = performance.now();
let plungerParts = null; // the 3D plunger, once the model is loaded
let leds = null; // the power LEDs on the right cabinet rail (null if the table has no rail)
let ledsCombo = null; // the combo LEDs on the left cabinet rail (null if the table has no rail)
let pianoVisual = null; // 3D interactive piano keys, lid, organ lamps & octave arc (only on piano table)
const flashList = new Map(); // physics piece name -> materials that flash

function removeFromModel(o) {
  o.parent.remove(o);
}

new GLTFLoader().load(TABLE_LIST[TABLE].glb, (gltf) => {
  const root = gltf.scene;
  root.scale.setScalar(200); // meters to Gemini px (1 px = 0.005 m)
  root.updateMatrixWorld(true);
  const meshes = [];
  root.traverse((o) => o.isMesh && meshes.push(o));
  for (const o of meshes) {
    const old = o.material;
    const mats = (Array.isArray(old) ? old : [old]).map((m) =>
      toon({ color: m.color, emissive: m.emissive, emissiveIntensity: Math.min(1, m.emissiveIntensity || 0), map: m.map || null })
    );
    o.material = Array.isArray(old) ? mats : mats[0];
    o.userData.matKey = Array.isArray(old) ? null : old.uuid;
    o.castShadow = o.receiveShadow = true;
    // the model's balls were samples: the real ball is the physics one
    if (/^Pinball_/.test(o.name)) removeFromModel(o);
    // pieces this table leaves out of the game (geminiTable.js QUITADAS)
    if (TABLE_LIST[TABLE].takeOut?.test(o.name)) {
      removeFromModel(o);
      continue;
    }
    // pieces that flash when hit: the cap of each bumper and the body of chests, hazards and medals
    const m = o.name.match(/^(Bumper_\w+?)_(GlowRing|CapBase)$|^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base|TopGem|Crest)$/);
    if (m) {
      const key = m[1] || m[3];
      o.userData.flashing = true;
      if (!flashList.has(key)) flashList.set(key, []);
      flashList.get(key).push(...mats.map((mt) => ({ mt, base: mt.emissive.clone(), baseI: mt.emissiveIntensity })));
    }
  }
  leds = mountLeds(scene, meshes); // before juntarFijas merges the rail away
  ledsCombo = mountLedsCombo(scene, meshes);
  if (ES_PIANO) pianoVisual = mountPiano(meshes);
  fx3d.mountBumpers(meshes, table.bumpers, toV);
  mergeStatic(meshes);
  plungerParts = mountPlunger(scene, meshes);
  window.__plunger = plungerParts; // piezas and bajadaMax, to check each table from the console
  // flippers: their vertices come in world coordinates; they are moved to a pivot on the axle to rotate them
  for (const fl of table.flippers) {
    const whichSide = fl.def.right ? "Right" : "Left";
    const pivot = new THREE.Group();
    const axis = toV(fl.def.x, fl.def.y);
    pivot.position.copy(axis);
    for (const o of meshes.filter((x) => x.name.startsWith(`Flipper_${whichSide}_`))) {
      o.geometry = o.geometry.clone();
      o.geometry.applyMatrix4(o.matrixWorld);
      o.geometry.translate(-axis.x, 0, -axis.z);
      o.position.set(0, 0, 0);
      o.rotation.set(0, 0, 0);
      o.scale.set(1, 1, 1);
      o.parent.remove(o);
      pivot.add(o);
    }
    scene.add(pivot);
    flipperDefs.push({ fl, pivot });
  }
  // spinner flaps: moved to a pivot on the axle, turned around the axle direction
  for (const sp of table.spinners) {
    const o = meshes.find((x) => x.name === `${sp.nombre}_Blade` && x.parent);
    if (!o) continue;
    const pivot = new THREE.Group();
    const center = toV(sp.x, sp.y, sp.z);
    pivot.position.copy(center);
    o.geometry = o.geometry.clone();
    o.geometry.applyMatrix4(o.matrixWorld);
    o.geometry.translate(-center.x, -center.y, -center.z);
    o.position.set(0, 0, 0);
    o.rotation.set(0, 0, 0);
    o.scale.set(1, 1, 1);
    o.parent.remove(o);
    pivot.add(o);
    scene.add(pivot);
    const axis = new THREE.Vector3(Math.cos(sp.angulo), 0, Math.sin(sp.angulo)).normalize();
    flaps.set(sp.nombre, { pivot, axis, a: newFlap() });
  }
  scene.add(root);
  window.__ready = true;
  requestAnimationFrame(loop);
  loadRoom();
});

// the room is loaded after the table, so the game starts as soon as its table is in
function loadRoom() {
  new GLTFLoader().load("assets/arcade_room.glb", (gltf) => {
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
    if (neon) sala.add(neonSign(neon));
  });
}

// neon sign on the back wall where AGY's room had a copied alien: a flipper hitting a ball. Same size and
// place as that sign (cells of 0.10 m, centered at x -4.38 m and 2.92 m high, in front of the wall)
const SIGN = ["00000001110", "00000011111", "00000011111", "00000001110", "11000000000", "11111000000", "01111111000", "00011111110"];
function neonSign(mat) {
  const CELL = 20;
  const [cx, cy, z] = [-876, 584, -1310];
  const piezas = [];
  SIGN.forEach((ledRow, j) => {
    for (const m of ledRow.matchAll(/1+/g)) {
      const span = m[0].length;
      const g = new THREE.BoxGeometry(span * CELL, CELL, 14);
      const x = cx + (m.index + span / 2 - ledRow.length / 2) * CELL;
      const y = cy + (SIGN.length / 2 - j - 0.5) * CELL;
      g.translate(x, y, z);
      piezas.push(g);
    }
  });
  return new THREE.Mesh(mergeGeometries(piezas, false), mat);
}

// Pieces that neither move nor flash are merged into one mesh per material: map 05 has 1078 meshes and
// each one cost a draw call per pass (color, normals and shadow). The flippers stay apart, as do the ones
// that flash and the ones the interactive zones will animate (mallas_animables in the JSON).
function mergeStatic(meshes) {
  const animatable = (TABLE_LIST[TABLE].payload.zonas_interactivas ?? []).flatMap((z) => z.mallas_animables ?? []);
  const groups = new Map();
  for (const o of meshes) {
    if (!o.parent || !o.userData.matKey || o.userData.flashing || o.userData.bumperPop || /^Spinner_\w+_Blade$/.test(o.name)) continue;
    if (/^(Pinball_|Flipper_|Plunger)/.test(o.name) || animatable.some((a) => o.name.startsWith(a))) continue;
    const g = o.geometry;
    const key = `${o.userData.matKey}|${Object.keys(g.attributes).sort().join(",")}|${g.index ? 1 : 0}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(o);
  }
  let before = 0;
  let after = 0;
  for (const list of groups.values()) {
    before += list.length;
    after++;
    if (list.length < 2) continue;
    const geos = list.map((o) => o.geometry.clone().applyMatrix4(o.matrixWorld));
    const seam = mergeGeometries(geos, false);
    if (!seam) continue;
    const mesh = new THREE.Mesh(seam, list[0].material);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.name = `Junta_${list[0].name}`;
    for (const o of list) o.parent.remove(o);
    scene.add(mesh);
  }
  window.__meshes = { before, after };
}

function flashUp(nombre, t) {
  const list = flashList.get(nombre);
  if (!list) return;
  for (const d of list) {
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
  before.copy(ball.position);
  ball.position.copy(toV(b.x, b.y, b.z + table.mesa.rBall));
  // the ball rides back a little with the plunger and shakes with it (drawing only, not physics)
  if (plungerParts) {
    plungerParts.update(launcher);
    ball.position.z += Math.max(0, tug(launcher)) * 8;
    ball.position.x += shake(launcher) * 0.5;
  }
  // rolling: spins around the axis perpendicular to the path; the angle is distance / radius
  const dx = ball.position.x - before.x;
  const dz = ball.position.z - before.z;
  const d = Math.hypot(dx, dz);
  if (d > 0.01 && d < 60) {
    axis.set(dz, 0, -dx).normalize();
    spin.setFromAxisAngle(axis, d / R_BALL);
    ball.quaternion.premultiply(spin);
  }
  glint.position.copy(ball.position).add(GLINT);
  moveLiquid(Math.min(0.1, (now - (draw.liquidBefore ?? now)) / 1000));
  draw.liquidBefore = now;
  // animated balls (several frames in the texture)
  if (currentBall && currentBall.frames > 1 && ballMat.map) {
    const f = Math.floor(now / currentBall.frameMs) % currentBall.frames;
    ballMat.map.offset.x = f / currentBall.frames;
    if (ballMat.emissiveMap) ballMat.emissiveMap.offset.x = f / currentBall.frames;
  }
  for (const p of flipperDefs) p.pivot.rotation.y = -(p.fl.body.getAngle() - p.fl.atRest);
  const dtFlaps = Math.min(0.1, (now - prevFlaps) / 1000);
  prevFlaps = now;
  for (const al of flaps.values()) {
    advanceFlap(al.a, dtFlaps);
    al.pivot.quaternion.setFromAxisAngle(al.axis, al.a.spin);
  }
  for (const bm of table.bumpers) {
    flashUp(bm.nombre, bm.hit);
    // new hit: one of the two lights jumps to the bumper and fades out on its own
    if (bm.hit > 0 && !bm.luz) {
      const i = nextBumperLight++ % bumperLights.length;
      bumperLights[i].position.copy(toV(bm.x, bm.y, 30));
      bumperFlash[i] = LIGHT.bumperSeg;
    }
    bm.luz = bm.hit > 0;
  }
  const dtLight = Math.min(0.05, (now - (draw.before ?? now)) / 1000);
  draw.before = now;
  for (const vl of gates) {
    const up = vl.v.hitCount < GATE_PASSES;
    vl.alto = Math.max(0, Math.min(1, vl.alto + (up ? 5 : -3) * dtLight));
    vl.mesh.visible = vl.alto > 0.02;
    vl.mesh.position.y = 6 - 14 * (1 - vl.alto);
    const color = vl.v.hit > 0 ? "#ffffff" : GATE_COLOR[Math.min(vl.v.hitCount, 1)];
    vl.mat.color.set(color);
    vl.mat.emissive.set(color);
  }
  bumperLights.forEach((l, i) => {
    bumperFlash[i] = Math.max(0, bumperFlash[i] - dtLight);
    l.intensity = LIGHT.bumper * (bumperFlash[i] / LIGHT.bumperSeg) ** 2;
  });
  // on the rail (and in the portals) the light goes with the ball, a little above; it fades in and out
  const onWire = table.modo === "wire" || table.modo === "portal";
  wireLightLevel = Math.max(0, Math.min(1, wireLightLevel + (onWire ? 6 : -4) * dtLight));
  wireLight.intensity = LIGHT.wire * wireLightLevel;
  wireLight.position.copy(ball.position).y += 18;
  for (const bl of table.targets) flashUp(bl.nombre, bl.hit);
  pianoVisual?.update(dtLight, now);
  // deterministic micro-shake offset (exact zero when trauma == 0)
  const off = cameraOffset(effects.trauma, now / 1000);
  cam.position.set(CAM_BASE.x + off.x, CAM_BASE.y + off.y, CAM_BASE.z + off.z);
  tableCam.position.copy(cam.position);
  tableCam.updateMatrixWorld();
  const isWaiting = table.modo === "lock" || table.modo === "kickout" || table.modo === "portal";
  fx3d.update(dtLight, {
    active: isWaiting,
    pos: ball.position,
    progressValue: isWaiting && table.timerTotal > 0 ? 1 - table.timer / table.timerTotal : 0,
  });
  postMat.uniforms.flash.value = effects.flash > 0 ? (effects.flash / 0.12) * 0.32 : 0;
  postMat.uniforms.flashColor.value.set(effects.flashColor);
  postMat.uniforms.drainPulse.value = effects.drainPulse > 0 ? (effects.drainPulse / 0.28) * 0.6 : 0;
  const esFever = comboLevel(effects.combo) === "fever";
  postMat.uniforms.feverPulse.value = esFever ? 0.16 + 0.14 * (0.5 + 0.5 * Math.sin(now * 0.018)) : 0;
  if (overlay) {
    const pb = projectPoint(b.x, b.y, b.z + table.mesa.rBall);
    overlay.registerBall(pb.sx, pb.sy, table.modo, table.ballSpeed(), comboLevel(effects.combo), dtLight);
    overlay.drawFrame(effects, now, dtLight);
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
const BAND = { min: TUNING.skillMin, max: TUNING.skillMax };
const launcher = createLauncher();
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
  // when the game ends, Space or a tap starts another one
  if (v && table.gameOver) {
    table.newRun();
    sfx.play("ball_serve");
    effects = createEffects(readCurrentBest());
    scoreboard.setBest(effects.bestScore);
    window.__effects = effects;
    if (ES_PIANO) {
      pianoState = createPianoState();
      pianoVisual?.setOctave(0, false);
      pianoVisual?.setBoothLamps(0);
    }
    return;
  }
  if (v && table.inLane && launcher.phase !== "loading") start(launcher);
  if (!v && launcher.phase === "loading") {
    const c = letGo(launcher);
    sfx.play(releaseSound(c));
    table.launch(c);
    registerEvent(effects, { kind: "launch", charge: c });
    fx3d.sparks(ball.position, 4 + Math.round(c * 12), RECIPES.launch, 0.7 + c * 0.5);
  }
}
// what the displays read each frame; the band only shows while this ball still has its skill shot
function chargeState() {
  const band = table.skillReady ? BAND : null;
  const c = shownCharge(launcher);
  return {
    loading: launcher.phase === "loading",
    visible: launcher.phase !== "listo",
    pct: percent(c),
    inBand: inBand(c, band),
    band,
    zone: zone(c, band),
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
  // B changes the ball (to test the balls while the picker is made)
  if (e.code === "KeyT") changeTable();
  if (e.code === "KeyN") {
    music.toggleMute();
    sfx.play(uiSound("music", { musicOn: !music.isMuted() }), 1, 0, UI_GAIN);
  }
  if (e.code === "KeyB" && balls.length) {
    const i = (balls.indexOf(currentBall) + 1) % balls.length;
    setBall(balls[i]);
    scoreboard.notify(balls[i].nombre.toUpperCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""), 1.2);
  }
});
addEventListener("keyup", (e) => {
  if (e.code === "KeyZ" || e.code === "ArrowLeft") setFlip(0, false);
  if (e.code === "Slash" || e.code === "KeyM" || e.code === "ArrowRight") setFlip(1, false);
  if (e.code === "Space") plunger(false);
});
// touch: left half = left flipper; right half = right flipper, or the launcher if the ball is waiting
const touches = new Map();
// Reddit shows the game in an iframe: preventDefault keeps the click from focusing it, so focus by hand
// or the keyboard keeps going to the Reddit page
window.focus();
// inside Reddit the frame can't take the focus by itself: until the player clicks it, the keys go to the
// page, so on a computer the score display asks for that click (gameShell.ts shows the big notice too)
const CLICK_PROMPT = "CLICK TO PLAY";
const desktop = matchMedia("(hover: hover) and (pointer: fine)").matches;
function spotNotice() {
  if (!desktop) return;
  const withSpot = document.hasFocus();
  if (!withSpot) scoreboard.notify(CLICK_PROMPT, 1e6);
  else if (scoreboard.message === CLICK_PROMPT) scoreboard.messageUntil = 0;
}
addEventListener("focus", spotNotice);
addEventListener("blur", spotNotice);
spotNotice();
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

// --- animations: each thing on the table has its level (see scoreboard.js) ---------------------------------
const NAMES = {
  ...{ cripta: "CRYPT", balcon: "BALCONY", domo: "DOME", u: "U-TURN", torre: "TOWER", hotel: "ELEVATOR", subway: "SUBWAY" },
  ...(TABLE_LIST[TABLE].rails ?? {}),
};
const BIG = {
  balcon: { title: "BALCONY!", drawing: "star" },
  hotel: { title: "ROOFTOP!", drawing: "star" },
  ...(ES_PIANO
    ? {
        r2: { title: "GRAND HARP!", drawing: "star" },
        r4: { title: "GLISSANDO!", drawing: "star" },
        vuk: { title: "RESONANCE!", drawing: "star" },
      }
    : {}),
};
const PORTAL = { hotel: "GOING UP", subway: "UNDERGROUND", resonance: "RESONANCE VUK" };
function effect(ev) {
  for (const c of eventCues(ev)) sfx.play(c.name, 1, c.delay);
  music.duck(ev.kind, ev.wire);
  if (pianoState && pianoSynth) {
    const res = pianoForEvent(pianoState, ev);
    if (res.triggers.length) {
      pianoSynth.play(res.triggers);
      pianoVisual?.pulseNotes(res.triggers);
    }
    if (ev.kind === "rail_in" && ev.wire === "r1") pianoVisual?.pulseDome();
    if (ev.kind === "portal" && ev.portal === "resonance") pianoVisual?.pulseScoop();
    pianoVisual?.setOctave(res.octaveCompleted ? 0 : res.octaveStep, res.octaveCompleted);
    if (res.octaveCompleted) {
      const bonus = table.addPoints("octave");
      scoreboard.animate("big", { title: "OCTAVE BONUS!", puntos: bonus, drawing: "star" });
      backglass.reaction("big");
      fx3d.sparks(ball.position, 22, RECIPES.big, 1.4);
      fx3d.wave(ball.position, 30, "#fee761");
    }
  }
  const level = (tipo, payload) => {
    scoreboard.animate(tipo, payload);
    backglass.reaction(tipo === "gameover" ? "fin" : tipo);
  };
  const mas = (p) => `+${withCommas(p)}`;
  const fb = table.ballPos();
  const ex = ev.x ?? fb.x;
  const ey = ev.y ?? fb.y;
  const ez = ev.z ?? fb.z + 14 * K;
  const { sx, sy } = projectPoint(ex, ey, ez);
  fxPos.set(ex / K - 200, ez / K, ey / K - 380);
  if (ev.kind === "flipper") {
    overlay?.flipperFlash(sx, sy, Boolean(ev.right));
    fx3d.sparks(fxPos, 4, RECIPES.sling, 0.7);
    return;
  }
  registerEvent(effects, { ...ev, sx, sy });
  switch (ev.kind) {
    case "bumper":
      level("small", { text: mas(ev.puntos) });
      fx3d.popBumper(ev.nombre);
      fx3d.sparks(fxPos, 8, RECIPES.bumper);
      fx3d.wave(fxPos, 22, "#fee761");
      break;
    case "target":
      level("small", { text: mas(ev.puntos) });
      fx3d.sparks(fxPos, 10, RECIPES.target);
      fx3d.wave(fxPos, 18, "#f77622");
      break;
    case "spinner": {
      level("small", { text: mas(ev.puntos) });
      const al = flaps.get(ev.nombre);
      if (al) rotateFlap(al.a, ev.turns);
      break;
    }
    case "sling":
      backglass.reaction("small");
      fx3d.sparks(fxPos, 4, RECIPES.sling, 0.75);
      break;
    case "rail_in":
      if (NAMES[ev.wire]) level("medium", { title: NAMES[ev.wire], sub: "RAMP" });
      break;
    case "portal":
      level("medium", { title: NAMES[ev.portal] ?? "PORTAL", sub: PORTAL[ev.portal] });
      fx3d.sparks(fxPos, 12, RECIPES.target);
      fx3d.wave(fxPos, 24, "#f77622");
      break;
    case "rail_out":
      if (BIG[ev.wire]) level("big", { ...BIG[ev.wire], puntos: ev.puntos });
      else level("medium", { title: NAMES[ev.wire] ?? "RAIL", sub: mas(ev.puntos) });
      if ((ev.puntos ?? 0) >= 1500) {
        fx3d.sparks(fxPos, 20, RECIPES.big, 1.35);
        fx3d.wave(fxPos, 28, "#2ce8f5");
      }
      break;
    case "lock":
      if (ES_PIANO) {
        // balcony of the Grand Piano: one lamp per visit (the third one also sends a "sinfonia" event)
        level("medium", { title: `BALCONY ${ev.lights}/3`, sub: mas(ev.puntos) });
        pianoVisual?.pulseLid();
        pianoVisual?.setBoothLamps(ev.lights);
        fx3d.sparks(fxPos, 16, RECIPES.big, 1.2);
        fx3d.wave(fxPos, 26, "#e43b44");
        break;
      }
      level("big", { title: "CRYPT LOCK", puntos: ev.puntos, drawing: "skull" });
      fx3d.sparks(fxPos, 20, RECIPES.big, 1.35);
      fx3d.wave(fxPos, 28, "#2ce8f5");
      break;
    case "symphony":
      level("big", { title: "SYMPHONY!", puntos: ev.puntos, drawing: "star" });
      pianoVisual?.setBoothLamps(0, true);
      fx3d.sparks(fxPos, 30, RECIPES.big, 1.6);
      fx3d.wave(fxPos, 34, "#fee761");
      break;
    case "kickout":
      level("medium", { title: "KICKOUT", sub: mas(ev.puntos) });
      fx3d.sparks(fxPos, 12, RECIPES.target);
      fx3d.wave(fxPos, 24, "#f77622");
      break;
    case "gate":
      level("medium", { title: "SAVED!", sub: ev.remaining ? `${ev.remaining} GATE LEFT` : "GATE DOWN" });
      fx3d.sparks(fxPos, 12, RECIPES.gate);
      fx3d.wave(fxPos, 20, "#2ce8f5");
      break;
    case "skill":
      level("medium", { title: "SKILL SHOT!", sub: mas(ev.puntos) });
      leds?.landHit();
      fx3d.sparks(fxPos, 20, RECIPES.big, 1.35);
      fx3d.wave(fxPos, 28, "#2ce8f5");
      break;
    case "drain":
      level("fin", { title: "BALL LOST" });
      fx3d.sparks(fxPos, 8, ["#e43b44", "#a22633"], 0.6);
      break;
    case "game_over":
      // daily games count for this post's best (the one that can be shared); free play for this table's
      {
        const r = recordGame(STORE, ev.score, MODO === "daily" ? { mode: "daily", key: dailyKey(POST_ID, Date.now()) } : { mode: "free", table: TABLE });
        if (r.newBest && ev.score > 0) sfx.play("new_record", 1, NEW_RECORD_DELAY);
      }
      level("gameover");
      break;
  }
}
window.__effect = effect; // to test the animations from the console or the screenshots
window.__effects = effects;
window.__tableData = table;

// --- ciclo: fisica a paso fijo, dibujo y medidor ------------------------------------------------------
let frames = 0;
let worst = 0;
let fpsText = "";
let lastFpsAt = performance.now();
let last = performance.now();
let acc = 0;
window.__stats = { fps: 0, worstMs: 0, samples: [] };
let photoFrom = null;
function takePhoto() {
  const c = document.createElement("canvas");
  c.width = LW;
  c.height = LH;
  c.getContext("2d").drawImage(canvas, framing.x0, framing.y0, LW, LH, 0, 0, LW, LH);
  const a = document.createElement("a");
  a.href = c.toDataURL("image/png");
  a.download = `${TABLE}.png`;
  a.click();
}
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  worst = Math.max(worst, now - last);
  last = now;
  advance(launcher, dt);
  // ratchet tick every 10 % of charge, higher as it fills
  if (launcher.phase === "loading") {
    const pct = percent(shownCharge(launcher));
    const step = Math.floor(pct / 10);
    if (step !== tickStep) {
      const c = chargeCue(pct);
      sfx.play(c.name, c.rate);
    }
    tickStep = step;
  } else tickStep = -1;
  if (effects.hitstop <= 0) {
    acc += dt;
    let n = 0;
    while (acc >= DT && n < 12) {
      table.step(DT);
      acc -= DT;
      n++;
    }
  }
  for (const ev of table.events.splice(0)) {
    effect(ev);
  }
  // the rolling sound lasts exactly as long as the ball rides a rail (ramps, lock exits, portals)
  sfx.loop("rail_loop", table.modo === "wire");
  if (pianoState && pianoSynth) {
    const rp = table.railProgress();
    const step = stepPianoRail(pianoState, rp);
    if (step.triggers.length) {
      pianoSynth.play(step.triggers);
      pianoVisual?.pulseNotes(step.triggers);
      music.duck("piano_rail");
    }
    if (step.organLamp !== null) pianoVisual?.pulseOrganLamp(step.organLamp);
    if (step.lidPeak) {
      pianoVisual?.pulseLid();
      fx3d.sparks(ball.position, 18, RECIPES.big, 1.25);
      fx3d.wave(ball.position, 26, "#fee761");
    }
    if (rp?.nombre === "r1" && rp.progress > 0.25 && rp.progress < 0.5) pianoVisual?.pulseDome();
    if (step.melodyTitle) scoreboard.notify(step.melodyTitle, 1.4);
  }
  const { newRecord, comboClosed } = advanceEffects(effects, dt, table.score);
  if (comboClosed) sfx.play("combo_pop");
  if (newRecord) {
    music.duck("new_record");
    if (pianoState && pianoSynth) {
      const nr = pianoForEvent(pianoState, { kind: "new_record" });
      pianoSynth.play(nr.triggers);
      pianoVisual?.pulseNotes(nr.triggers);
      pianoVisual?.pulseLid();
    }
    scoreboard.animate("medium", { title: "NEW RECORD!", sub: withCommas(table.score) });
    backglass.reaction("big");
    fx3d.sparks(ball.position, 20, RECIPES.big, 1.4);
  }
  draw(now);
  if (PHOTO && plungerParts && photoFrom !== -1) { // embolo is set once the model is loaded
    photoFrom ??= now;
    if (now - photoFrom > 1500) {
      photoFrom = -1;
      takePhoto();
    }
  }
  const charge = chargeState();
  scoreboard.drawFrame(
    { score: table.score, curBall: table.curBall, gameOver: table.gameOver, helpPanel: HELP.other, ballInLane: table.inLane && !table.gameOver, touch, charge },
    dt
  );
  leds?.update(charge, dt, now);
  ledsCombo?.update(
    { hits: effects.combo, progressValue: effects.comboTimer / COMBO_WINDOW, level: comboLevel(effects.combo) },
    now
  );
  backglass.setHeat(comboHeat(effects.combo));
  backglass.drawFrame(dt, table.gameOver);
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
