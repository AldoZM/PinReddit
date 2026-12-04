// Cabinet rail LED strips (20 round domes in dark ring bezels):
// - Right rail (Cabinet_SideRail_R): launch power 0..100% + skill-shot band
// - Left rail (Cabinet_SideRail_L): live combo timer / heat meter
// Geometries are shared between both rails and materials only change when state changes.
import * as THREE from 'three';
import { toon } from './render.js';
import { N_LEDS, estadoLeds, estadoLedsCombo } from './leds.ts';

const RIEL_DER = /^Cabinet_SideRail_R/;
const RIEL_IZQ = /^Cabinet_SideRail_L/;
const Z0 = 326; // LED 0, at the bottom of the rail next to the plunger
const PASO = 9.5; // three units between LEDs, toward the top of the table
const DESTELLO = 0.35; // s of cyan / white after a skill shot
const BANDA = new THREE.Color('#124e89'); // unlit LEDs of the skill shot band
const NEGRO = new THREE.Color(0, 0, 0);
const BRILLO_APAGADO = new THREE.Color('#5a6988');
const BLANCO = new THREE.Color('#ffffff');

// shared dome-in-bezel geometries reused by both cabinet rails
const GEO_ZOCALO = new THREE.CylinderGeometry(4.5, 4.6, 0.4, 24);
const GEO_DOMO = (() => {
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
const GEO_BRILLO = new THREE.SphereGeometry(1, 8, 6);

// call before juntarFijas(): reads the rail's own mesh, box and color
function crearTira(scene, mallas, patron) {
  const riel = mallas.filter((o) => patron.test(o.name));
  if (!riel.length) return null;
  const caja = new THREE.Box3();
  for (const o of riel) caja.expandByObject(o);
  const mat = Array.isArray(riel[0].material)
    ? riel[0].material[0]
    : riel[0].material;
  const apagado = (mat?.color ?? new THREE.Color('#feae34'))
    .clone()
    .multiplyScalar(0.7);
  const matZocalo = toon({
    color: (mat?.color ?? apagado).clone().multiplyScalar(0.3),
  });
  const x = (caja.min.x + caja.max.x) / 2;
  const leds = [];
  for (let i = 0; i < N_LEDS; i++) {
    const z = Z0 - i * PASO;
    const zocalo = new THREE.Mesh(GEO_ZOCALO, matZocalo);
    zocalo.position.set(x, caja.max.y, z);
    const m = new THREE.Mesh(
      GEO_DOMO,
      toon({
        color: apagado.clone(),
        emissive: NEGRO.clone(),
        emissiveIntensity: 1,
      })
    );
    m.position.set(x, caja.max.y + 0.2, z);
    const brillo = new THREE.Mesh(
      GEO_BRILLO,
      toon({
        color: BRILLO_APAGADO.clone(),
        emissive: NEGRO.clone(),
        emissiveIntensity: 1,
      })
    );
    brillo.position.set(x - 1, caja.max.y + 1.6, z - 1);
    for (const o of [zocalo, m, brillo]) {
      o.castShadow = o.receiveShadow = false;
      scene.add(o);
    }
    leds.push({ m, brillo });
  }
  return { leds, apagado };
}

function pintarTira(tira, estado) {
  estado.forEach((l, i) => {
    const mt = tira.leds[i].m.material;
    const mb = tira.leds[i].brillo.material;
    if (l.modo === 'prendido') {
      mb.color.copy(NEGRO);
      mb.emissive.copy(BLANCO);
      // pure emissive, converted once more: the palette pass compares in sRGB against linear entries,
      // so this lands exactly on the palette color instead of dithering (color plus light washed out to white)
      mt.color.copy(NEGRO);
      mt.emissive.set(l.color).convertSRGBToLinear();
    } else {
      mb.color.copy(BRILLO_APAGADO);
      mb.emissive.copy(NEGRO);
      mt.color.copy(l.modo === 'banda' ? BANDA : tira.apagado);
      mt.emissive.copy(NEGRO);
    }
  });
}

export function montarLeds(scene, mallas) {
  const tira = crearTira(scene, mallas, RIEL_DER);
  if (!tira) return null;
  let destello = 0;
  let clave = '';
  return {
    acertar() {
      destello = DESTELLO;
    },
    // c: { visible, pct, franja } from estadoCarga() in juegoGemini.js
    actualizar(c, dt, ahora) {
      destello = Math.max(0, destello - dt);
      const parpadeo = Math.floor(ahora / 42) % 2 === 1; // 12 Hz
      const estado = estadoLeds(c, destello > 0, parpadeo);
      const nueva = estado.map((l) => l.color ?? l.modo).join('|');
      if (nueva === clave) return;
      clave = nueva;
      pintarTira(tira, estado);
    },
  };
}

export function montarLedsCombo(scene, mallas) {
  const tira = crearTira(scene, mallas, RIEL_IZQ);
  if (!tira) return null;
  let clave = '';
  return {
    actualizar(combo, ahora) {
      const parpadeo = Math.floor(ahora / 75) % 2 === 1;
      const estado = estadoLedsCombo(combo, parpadeo);
      const nueva = estado.map((l) => l.color ?? l.modo).join('|');
      if (nueva === clave) return;
      clave = nueva;
      pintarTira(tira, estado);
    },
  };
}
