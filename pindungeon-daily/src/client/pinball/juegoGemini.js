// La mesa de Gemini jugable: el modelo 3D (GLB) dibujado con el pixel art con toon, y la fisica de
// fisicaGemini.js. La bola y las paletas se mueven; bumpers y blancos destellan al golpe.
//
// Coordenadas de dibujo: px de la mesa de Gemini (400 x 760). En three: X = x - 200, Y = z, Z = y - 380.
// La fisica usa esos px x1.28 (ver mesaGemini.js).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { LW, LH, PALETTE_SHADER, toon } from "./render.js";
import { MesaGemini } from "./fisicaGemini.js";
import { K } from "./mesaGemini.js";
import { Marcador } from "./marcador.js";
import datos from "./mesa_gemini.json";

const DT = 1 / 240;
const canvas = document.getElementById("c");
const hud = document.getElementById("hud");
const help = document.getElementById("help");
const marcador = new Marcador(document.getElementById("dmd"));
const table = new MesaGemini(datos);
// celular (toque) o computadora (teclado): cambia la ayuda en pantalla; los dos controles funcionan siempre
const tactil = matchMedia("(pointer: coarse)").matches;
const AYUDA = tactil
  ? { juego: "Tap left / right half: flippers \u00b7 hold right half to launch", otra: "TAP TO PLAY" }
  : { juego: "Z / \u2190 left flipper \u00b7 M / \u2192 right \u00b7 hold Space to launch \u00b7 B: ball", otra: "PRESS SPACE" };
help.textContent = AYUDA.juego;

// el marcador va arriba de la mesa, como el display de una maquina; los dos caben en la pantalla
function acomodar() {
  const dmd = document.getElementById("dmd");
  const alto = 512 / 288 + 1 / 4; // alto de mesa + marcador por cada px de ancho
  const w = Math.floor(Math.min(innerWidth, innerHeight / alto));
  const top = Math.max(0, Math.floor((innerHeight - w * alto) / 2));
  const left = Math.floor((innerWidth - w) / 2);
  Object.assign(dmd.style, { left: `${left}px`, top: `${top}px`, width: `${w}px`, height: `${Math.round(w / 4)}px` });
  Object.assign(canvas.style, {
    left: `${left}px`,
    top: `${top + Math.round(w / 4)}px`,
    width: `${w}px`,
    height: `${Math.round((w * 512) / 288)}px`,
    transform: "none",
    maxWidth: "none",
    maxHeight: "none",
  });
}
acomodar();
addEventListener("resize", acomodar);
const toV = (x, y, z = 0) => new THREE.Vector3(x / K - 200, z / K, y / K - 380);

// --- dibujo ---------------------------------------------------------------------------------------------
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
r.setPixelRatio(1);
r.setSize(LW, LH, false);
r.shadowMap.enabled = true;
r.shadowMap.type = THREE.BasicShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color("#181425");
const cam = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
cam.position.set(0, 980, 860);
cam.lookAt(0, 0, 30);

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

const amb = new THREE.AmbientLight("#ffffff", 1.15);
const sun = new THREE.DirectionalLight("#ffffff", 2.4);
sun.position.set(-330, 700, -300);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -300, right: 300, top: 480, bottom: -480, near: 10, far: 2000 });
sun.shadow.bias = -0.002;
scene.add(amb, sun, sun.target);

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
  ballMat.needsUpdate = true;
  guardarBola(info.id);
}
fetch("assets/bolas/bolas.json")
  .then((r) => r.json())
  .then((lista) => {
    bolas = lista;
    ponerBola(lista.find((b) => b.id === leerBola()) ?? lista.find((b) => b.id === "acero") ?? lista[0]);
  })
  .catch(() => {});
const antes = new THREE.Vector3();
const giro = new THREE.Quaternion();
const eje = new THREE.Vector3();

const paletas = []; // { fl, pivot }
const destellos = new Map(); // nombre de pieza de fisica -> materiales que destellan

function quitarDelModelo(o) {
  o.parent.remove(o);
}

new GLTFLoader().load("assets/mapa3d_v3.glb", (gltf) => {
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
    o.castShadow = o.receiveShadow = true;
    // las bolas del modelo eran de muestra: la bola de verdad es la de la fisica
    if (/^Pinball_/.test(o.name)) quitarDelModelo(o);
    // piezas que destellan al golpe: la tapa de cada bumper y el cuerpo de cofres, hazards y medallas
    const m = o.name.match(/^(Bumper_\w+?)_(GlowRing|CapBase)$|^(Chest_Center_\d|Hazard_\w\d|Medal_\d)_(Body|Base|TopGem|Crest)$/);
    if (m) {
      const key = m[1] || m[3];
      if (!destellos.has(key)) destellos.set(key, []);
      destellos.get(key).push(...mats.map((mt) => ({ mt, base: mt.emissive.clone(), baseI: mt.emissiveIntensity })));
    }
  }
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
  scene.add(root);
  window.__ready = true;
  requestAnimationFrame(loop);
});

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
  // bolas animadas (varios cuadros en la textura)
  if (bolaActual && bolaActual.frames > 1 && ballMat.map) {
    const f = Math.floor(now / bolaActual.frameMs) % bolaActual.frames;
    ballMat.map.offset.x = f / bolaActual.frames;
    if (ballMat.emissiveMap) ballMat.emissiveMap.offset.x = f / bolaActual.frames;
  }
  for (const p of paletas) p.pivot.rotation.y = -(p.fl.body.getAngle() - p.fl.reposo);
  for (const bm of table.bumpers) destellar(bm.nombre, bm.hit);
  for (const bl of table.blancos) destellar(bl.nombre, bl.hit);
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
const keys = { plunger: false };
let charge = 0;
const setFlip = (i, v) => table.setFlipper(i, v);
function plunger(v) {
  // al terminar la partida, Espacio o un toque empiezan otra
  if (v && table.gameOver) {
    table.nuevaPartida();
    return;
  }
  if (v && table.inLane) keys.plunger = true;
  if (!v && keys.plunger) {
    keys.plunger = false;
    table.launch(charge);
    charge = 0;
  }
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
canvas.addEventListener("pointerdown", (e) => {
  e.preventDefault();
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

// --- ciclo: fisica a paso fijo, dibujo y medidor ------------------------------------------------------
let frames = 0;
let worst = 0;
let fpsText = "";
let lastFpsAt = performance.now();
let last = performance.now();
let acc = 0;
window.__stats = { fps: 0, worstMs: 0, samples: [] };
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  worst = Math.max(worst, now - last);
  last = now;
  if (keys.plunger) charge = Math.min(1, charge + dt * 1.2);
  acc += dt;
  let n = 0;
  while (acc >= DT && n < 12) {
    table.step(DT);
    acc -= DT;
    n++;
  }
  for (const ev of table.events.splice(0)) {
    if (ev.kind === "lock") marcador.avisar("CRYPT LOCK +2,500");
    if (ev.kind === "rail_out" && ev.riel === "balcon") marcador.avisar("BALCONY! +10,000");
    if (ev.kind === "kickout") marcador.avisar("KICKOUT +1,000");
    if (ev.kind === "drain") marcador.avisar(`BALL ${ev.bola}`, 1.2);
  }
  draw(now);
  marcador.dibujar({ score: table.score, bola: table.bola, gameOver: table.gameOver, ayuda: AYUDA.otra }, dt);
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
  hud.textContent = fpsText + (table.inLane && !table.gameOver ? ` \u00b7 launch ${Math.round(charge * 100)}%` : "");
  requestAnimationFrame(loop);
}
window.__table = table;
