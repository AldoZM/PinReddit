// The plunger of the 3D model moves with the charge: the head (plate or rubber tip, rod and knob) slides
// toward the player, the spring squashes against its fixed end and, on the night table, the gauge ticks
// light up. Pieces missing from a model are skipped.
import * as THREE from "three";
import { cargaMostrada, temblor, tiron } from "./lanzador.ts";

const MOVILES = /^(Plunger_(Plate|Rod|HandleKnob|RubberTip|Knob|Red)|PlungerKnob)$/;
const RESORTE = "Plunger_Spring";
const TICK = /^PlungerGauge_Tick_(\d)$/;
const BAJADA = 26; // three units at full charge
const MIN_RESORTE = 0.35; // shortest spring, as a share of its length
const TEMBLOR = 0.9; // three units of sideways shake at full charge
const COLORES_TICK = ["#63c74d", "#fee761", "#feae34", "#f77622", "#ff0044"];

// bakes the world transform into the geometry and hangs the mesh from `padre` (same trick as the flippers)
function aMundo(o, padre) {
  o.geometry = o.geometry.clone();
  o.geometry.applyMatrix4(o.matrixWorld);
  o.position.set(0, 0, 0);
  o.rotation.set(0, 0, 0);
  o.scale.set(1, 1, 1);
  o.parent.remove(o);
  padre.add(o);
}

export function montarEmbolo(scene, mallas) {
  const piezas = mallas.filter((o) => /^Plunger/.test(o.name)).map((o) => o.name);
  const cabeza = new THREE.Group();
  scene.add(cabeza);
  for (const o of mallas.filter((x) => MOVILES.test(x.name))) aMundo(o, cabeza);

  let resorte = null;
  let largo = 1;
  const s = mallas.find((o) => o.name === RESORTE);
  if (s) {
    const caja = new THREE.Box3().setFromObject(s);
    largo = caja.max.z - caja.min.z;
    resorte = new THREE.Group();
    resorte.position.z = caja.max.z; // fixed end, against the cabinet
    scene.add(resorte);
    aMundo(s, resorte);
    s.geometry.translate(0, 0, -caja.max.z);
  }
  // never pull further than the spring can squash
  const bajadaMax = resorte ? Math.min(BAJADA, largo * (1 - MIN_RESORTE)) : BAJADA;

  const ticks = [];
  for (const o of mallas) {
    const m = o.name.match(TICK);
    if (!m || Array.isArray(o.material)) continue;
    const i = Number(m[1]);
    ticks.push({ i, mat: o.material, base: o.material.emissive.clone(), baseI: o.material.emissiveIntensity, on: false });
  }

  return {
    piezas,
    bajadaMax,
    actualizar(l) {
      const z = tiron(l) * bajadaMax;
      cabeza.position.set(temblor(l) * TEMBLOR, 0, z);
      if (resorte) resorte.scale.z = Math.max(MIN_RESORTE, (largo - Math.max(0, z)) / largo);
      const c = l.fase === "listo" ? 0 : cargaMostrada(l);
      for (const t of ticks) {
        const on = c >= (t.i + 1) * 0.2 - 1e-6;
        if (on === t.on) continue;
        t.on = on;
        if (on) {
          t.mat.emissive.set(COLORES_TICK[t.i] ?? "#ffffff");
          t.mat.emissiveIntensity = 1;
        } else {
          t.mat.emissive.copy(t.base);
          t.mat.emissiveIntensity = t.baseI;
        }
      }
    },
  };
}
