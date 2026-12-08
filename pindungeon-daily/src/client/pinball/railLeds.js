// Cabinet rail LED strips (20 round domes in dark ring bezels):
// - Right rail (Cabinet_SideRail_R): launch power 0..100% + skill-shot band
// - Left rail (Cabinet_SideRail_L): live combo timer / heat meter
// Geometries are shared between both rails and materials only change when state changes.
import * as THREE from 'three';
import { toon } from './render.js';
import { N_LEDS, ledState, comboLedState } from './leds.ts';

const RIGHT_WIRE = /^Cabinet_SideRail_R/;
const LEFT_WIRE = /^Cabinet_SideRail_L/;
const Z0 = 326; // LED 0, at the bottom of the rail next to the plunger
const STEP = 9.5; // three units between LEDs, toward the top of the table
const FLASH = 0.35; // s of cyan / white after a skill shot
const STRIPE = new THREE.Color('#124e89'); // unlit LEDs of the skill shot band
const BLACK = new THREE.Color(0, 0, 0);
const SHINE_OFF = new THREE.Color('#5a6988');
const WHITE = new THREE.Color('#ffffff');

// shared dome-in-bezel geometries reused by both cabinet rails
const GEO_SOCKET = new THREE.CylinderGeometry(4.5, 4.6, 0.4, 24);
const GEO_DOME = (() => {
  const g = new THREE.SphereGeometry(
    3.5,
    20,
    10,
    0,
    Math.PI * 2,
    0,
    Math.PI / 2
  );
  g.scale(1, 0.6, 1);
  return g;
})();
const GEO_SHINE = new THREE.SphereGeometry(1, 8, 6);

// call before juntarFijas(): reads the rail's own mesh, box and color
function createStrip(scene, meshes, pattern) {
  const wire = meshes.filter((o) => pattern.test(o.name));
  if (!wire.length) return null;
  const caja = new THREE.Box3();
  for (const o of wire) caja.expandByObject(o);
  const mat = Array.isArray(wire[0].material)
    ? wire[0].material[0]
    : wire[0].material;
  const off = (mat?.color ?? new THREE.Color('#feae34'))
    .clone()
    .multiplyScalar(0.7);
  const socketMat = toon({
    color: (mat?.color ?? off).clone().multiplyScalar(0.3),
  });
  const x = (caja.min.x + caja.max.x) / 2;
  const leds = [];
  for (let i = 0; i < N_LEDS; i++) {
    const z = Z0 - i * STEP;
    const socket = new THREE.Mesh(GEO_SOCKET, socketMat);
    socket.position.set(x, caja.max.y, z);
    const m = new THREE.Mesh(
      GEO_DOME,
      toon({
        color: off.clone(),
        emissive: BLACK.clone(),
        emissiveIntensity: 1,
      })
    );
    m.position.set(x, caja.max.y + 0.2, z);
    const shine = new THREE.Mesh(
      GEO_SHINE,
      toon({
        color: SHINE_OFF.clone(),
        emissive: BLACK.clone(),
        emissiveIntensity: 1,
      })
    );
    shine.position.set(x - 1, caja.max.y + 1.6, z - 1);
    for (const o of [socket, m, shine]) {
      o.castShadow = o.receiveShadow = false;
      scene.add(o);
    }
    leds.push({ m, shine });
  }
  return { leds, off };
}

function paintStrip(tira, state) {
  state.forEach((l, i) => {
    const mt = tira.leds[i].m.material;
    const mb = tira.leds[i].shine.material;
    if (l.modo === 'prendido') {
      mb.color.copy(BLACK);
      mb.emissive.copy(WHITE);
      // pure emissive, converted once more: the palette pass compares in sRGB against linear entries,
      // so this lands exactly on the palette color instead of dithering (color plus light washed out to white)
      mt.color.copy(BLACK);
      mt.emissive.set(l.color).convertSRGBToLinear();
    } else {
      mb.color.copy(SHINE_OFF);
      mb.emissive.copy(BLACK);
      mt.color.copy(l.modo === 'stripe' ? STRIPE : tira.off);
      mt.emissive.copy(BLACK);
    }
  });
}

export function mountLeds(scene, meshes) {
  const tira = createStrip(scene, meshes, RIGHT_WIRE);
  if (!tira) return null;
  let flash = 0;
  let key = '';
  return {
    landHit() {
      flash = FLASH;
    },
    // c: { visible, pct, franja } from estadoCarga() in game.js
    update(c, dt, nowValue) {
      flash = Math.max(0, flash - dt);
      const blink = Math.floor(nowValue / 42) % 2 === 1; // 12 Hz
      const state = ledState(c, flash > 0, blink);
      const fresh = state.map((l) => l.color ?? l.modo).join('|');
      if (fresh === key) return;
      key = fresh;
      paintStrip(tira, state);
    },
  };
}

export function mountLedsCombo(scene, meshes) {
  const tira = createStrip(scene, meshes, LEFT_WIRE);
  if (!tira) return null;
  let key = '';
  return {
    update(combo, nowValue) {
      const blink = Math.floor(nowValue / 75) % 2 === 1;
      const state = comboLedState(combo, blink);
      const fresh = state.map((l) => l.color ?? l.modo).join('|');
      if (fresh === key) return;
      key = fresh;
      paintStrip(tira, state);
    },
  };
}
