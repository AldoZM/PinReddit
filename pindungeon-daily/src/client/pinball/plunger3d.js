// The plunger of the 3D model moves with the charge: the head (plate or rubber tip, rod and knob) slides
// toward the player, the spring squashes against its fixed end and, on the night table, the gauge ticks
// light up. Pieces missing from a model are skipped.
import * as THREE from "three";
import { shownCharge, shake, tug } from "./launcher.ts";

const MOBILE = /^(Plunger_(Plate|Rod|HandleKnob|RubberTip|Knob|Red)|PlungerKnob)$/;
const SPRING = "Plunger_Spring";
const TICK = /^PlungerGauge_Tick_(\d)$/;
const DESCENT = 26; // three units at full charge
const MIN_SPRING = 0.35; // shortest spring, as a share of its length
const SHAKE = 0.9; // three units of sideways shake at full charge
const TICK_COLORS = ["#63c74d", "#fee761", "#feae34", "#f77622", "#ff0044"];

// bakes the world transform into the geometry and hangs the mesh from `padre` (same trick as the flippers)
function toWorld(o, holder) {
  o.geometry = o.geometry.clone();
  o.geometry.applyMatrix4(o.matrixWorld);
  o.position.set(0, 0, 0);
  o.rotation.set(0, 0, 0);
  o.scale.set(1, 1, 1);
  o.parent.remove(o);
  holder.add(o);
}

export function mountPlunger(scene, meshes) {
  const piezas = meshes.filter((o) => /^Plunger/.test(o.name)).map((o) => o.name);
  const head = new THREE.Group();
  scene.add(head);
  for (const o of meshes.filter((x) => MOBILE.test(x.name))) toWorld(o, head);

  let spring = null;
  let span = 1;
  const s = meshes.find((o) => o.name === SPRING);
  if (s) {
    const caja = new THREE.Box3().setFromObject(s);
    span = caja.max.z - caja.min.z;
    spring = new THREE.Group();
    spring.position.z = caja.max.z; // fixed end, against the cabinet
    scene.add(spring);
    toWorld(s, spring);
    s.geometry.translate(0, 0, -caja.max.z);
  }
  // never pull further than the spring can squash
  const descentMax = spring ? Math.min(DESCENT, span * (1 - MIN_SPRING)) : DESCENT;

  const ticks = [];
  for (const o of meshes) {
    const m = o.name.match(TICK);
    if (!m || Array.isArray(o.material)) continue;
    const i = Number(m[1]);
    ticks.push({ i, mat: o.material, base: o.material.emissive.clone(), baseI: o.material.emissiveIntensity, on: false });
  }

  return {
    piezas,
    descentMax,
    update(l) {
      const z = tug(l) * descentMax;
      head.position.set(shake(l) * SHAKE, 0, z);
      if (spring) spring.scale.z = Math.max(MIN_SPRING, (span - Math.max(0, z)) / span);
      const c = l.phase === "listo" ? 0 : shownCharge(l);
      for (const t of ticks) {
        const on = c >= (t.i + 1) * 0.2 - 1e-6;
        if (on === t.on) continue;
        t.on = on;
        if (on) {
          t.mat.emissive.set(TICK_COLORS[t.i] ?? "#ffffff");
          t.mat.emissiveIntensity = 1;
        } else {
          t.mat.emissive.copy(t.base);
          t.mat.emissiveIntensity = t.baseI;
        }
      }
    },
  };
}
