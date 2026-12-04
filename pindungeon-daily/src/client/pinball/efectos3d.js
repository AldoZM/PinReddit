// Pre-allocated 3D arcade VFX (zero runtime geometries, materials or lights):
// 1) 64 pixel sparks in a single InstancedMesh (1 draw call)
// 2) Pool of 8 floor shockwave rings (RingGeometry at Y = 1.6)
// 3) Contracting charge ring while ball is held in lock / kickout / portal
// 4) Elastic squash-and-stretch ("pop") pivots for all table bumpers
import * as THREE from "three";

const MAX_CHISPAS = 64;
const MAX_ONDAS = 8;
const GRAVEDAD = -420;
const DUR_POP = 0.13;

export const RECETAS = {
  sling: ["#ead4aa", "#fee761"],
  bumper: ["#fee761", "#feae34", "#ffffff"],
  blanco: ["#f77622", "#2ce8f5"],
  valla: ["#2ce8f5", "#ffffff"],
  grande: ["#2ce8f5", "#fee761", "#ffffff"],
  launch: ["#63c74d", "#fee761", "#f77622", "#ff0044"],
};

// Endesga 32 colors converted once more to linear so PALETTE_SHADER hits exact entries
function colorLineal(hex, dst) {
  return dst.set(hex).convertSRGBToLinear();
}

export function crearEfectos3d(scene) {
  // --- 1) 64 pixel sparks (1 draw call) ---
  const geoChispa = new THREE.BoxGeometry(3.2, 3.2, 3.2);
  const matChispa = new THREE.MeshBasicMaterial({ color: "#ffffff" });
  const inst = new THREE.InstancedMesh(geoChispa, matChispa, MAX_CHISPAS);
  inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  inst.frustumCulled = false;
  inst.castShadow = inst.receiveShadow = false;
  scene.add(inst);

  const dummy = new THREE.Object3D();
  const colorTmp = new THREE.Color();
  const chispasPool = Array.from({ length: MAX_CHISPAS }, () => ({
    vida: 0,
    dur: 0.3,
    x: 0,
    y: 0,
    z: 0,
    vx: 0,
    vy: 0,
    vz: 0,
  }));
  let cursorChispa = 0;
  let chispasActivas = false;

  // initialize all instances hidden (scale 0)
  dummy.scale.set(0, 0, 0);
  dummy.updateMatrix();
  colorTmp.set("#ffffff");
  for (let i = 0; i < MAX_CHISPAS; i++) {
    inst.setMatrixAt(i, dummy.matrix);
    inst.setColorAt(i, colorTmp);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;

  // --- 2) pool of 8 floor shockwave rings ---
  const geoAro = new THREE.RingGeometry(0.76, 1.0, 16);
  geoAro.rotateX(-Math.PI / 2);
  const ondas = Array.from({ length: MAX_ONDAS }, () => {
    const mat = new THREE.MeshBasicMaterial({ color: "#fee761", side: THREE.DoubleSide });
    const malla = new THREE.Mesh(geoAro, mat);
    malla.visible = false;
    malla.position.y = 1.6;
    scene.add(malla);
    return { malla, mat, t: 1, dur: 0.22, r0: 18 };
  });
  let cursorOnda = 0;

  // --- 3) contracting charge ring for lock / kickout / portal ---
  const matCarga = new THREE.MeshBasicMaterial({ color: "#2ce8f5", side: THREE.DoubleSide });
  colorLineal("#2ce8f5", matCarga.color);
  const aroCarga = new THREE.Mesh(geoAro, matCarga);
  aroCarga.visible = false;
  scene.add(aroCarga);

  // --- 4) bumper squash-and-stretch pivots ---
  const bumperPivots = new Map(); // nombre -> { pivot, pop }

  // deterministic fast PRNG so sparks stay repeatable and allocation-free
  let seed = 1337;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

  return {
    // call before juntarFijas() so upper bumper meshes stay detached and pivot around bumper center
    montarBumpers(mallas, bumpers, toV) {
      for (const bm of bumpers) {
        const prefijo = `${bm.nombre}_`;
        const partes = mallas.filter(
          (o) => o.parent && o.name.startsWith(prefijo) && !o.name.endsWith("_Skirt")
        );
        if (!partes.length) continue;
        const centro = toV(bm.x, bm.y, 0);
        const pivot = new THREE.Group();
        pivot.position.copy(centro);
        for (const o of partes) {
          o.userData.bumperPop = true;
          o.geometry = o.geometry.clone();
          o.geometry.applyMatrix4(o.matrixWorld);
          o.geometry.translate(-centro.x, 0, -centro.z);
          o.position.set(0, 0, 0);
          o.rotation.set(0, 0, 0);
          o.scale.set(1, 1, 1);
          o.parent.remove(o);
          pivot.add(o);
        }
        scene.add(pivot);
        bumperPivots.set(bm.nombre, { pivot, pop: 0 });
      }
    },

    chispas(pos, cantidad, colores = RECETAS.bumper, velEscala = 1) {
      let colorCambio = false;
      for (let k = 0; k < cantidad; k++) {
        const i = cursorChispa;
        cursorChispa = (cursorChispa + 1) % MAX_CHISPAS;
        const p = chispasPool[i];
        const ang = rnd() * Math.PI * 2;
        const spd = (70 + rnd() * 130) * velEscala;
        p.x = pos.x;
        p.y = Math.max(4, pos.y);
        p.z = pos.z;
        p.vx = Math.cos(ang) * spd;
        p.vz = Math.sin(ang) * spd;
        p.vy = (90 + rnd() * 140) * velEscala;
        p.dur = 0.22 + rnd() * 0.2;
        p.vida = p.dur;
        colorLineal(colores[k % colores.length], colorTmp);
        inst.setColorAt(i, colorTmp);
        colorCambio = true;
      }
      chispasActivas = true;
      if (colorCambio && inst.instanceColor) inst.instanceColor.needsUpdate = true;
    },

    onda(pos, radio0 = 20, color = "#fee761") {
      const o = ondas[cursorOnda];
      cursorOnda = (cursorOnda + 1) % MAX_ONDAS;
      o.malla.position.set(pos.x, pos.y > 24 ? pos.y - 10 : 1.6, pos.z);
      colorLineal(color, o.mat.color);
      o.r0 = radio0;
      o.t = 0;
      o.dur = 0.22;
      o.malla.visible = true;
      o.malla.scale.set(radio0, 1, radio0);
    },

    popBumper(nombre) {
      const b = bumperPivots.get(nombre);
      if (b) b.pop = DUR_POP;
    },

    // espera: { activa: boolean, pos: THREE.Vector3, progreso: number } for lock/kickout/portal charge ring
    actualizar(dt, espera) {
      // 1) sparks
      if (chispasActivas) {
        let vivas = 0;
        for (let i = 0; i < MAX_CHISPAS; i++) {
          const p = chispasPool[i];
          if (p.vida <= 0) {
            dummy.scale.set(0, 0, 0);
            dummy.position.set(0, -100, 0);
            dummy.updateMatrix();
            inst.setMatrixAt(i, dummy.matrix);
            continue;
          }
          p.vida = Math.max(0, p.vida - dt);
          p.vy += GRAVEDAD * dt;
          p.x += p.vx * dt;
          p.y = Math.max(2, p.y + p.vy * dt);
          p.z += p.vz * dt;
          const u = p.vida / p.dur;
          // stepped pixel shrink instead of smooth fade
          const sc = u > 0.65 ? 1 : u > 0.35 ? 0.7 : u > 0.1 ? 0.4 : 0;
          dummy.position.set(p.x, p.y, p.z);
          dummy.scale.set(sc, sc, sc);
          dummy.updateMatrix();
          inst.setMatrixAt(i, dummy.matrix);
          if (p.vida > 0) vivas++;
        }
        inst.instanceMatrix.needsUpdate = true;
        chispasActivas = vivas > 0;
      }

      // 2) shockwave rings
      for (const o of ondas) {
        if (!o.malla.visible) continue;
        o.t += dt;
        if (o.t >= o.dur) {
          o.malla.visible = false;
          continue;
        }
        const u = o.t / o.dur;
        const ease = 1 - (1 - u) ** 3;
        const r = o.r0 * (1 + 1.2 * ease);
        o.malla.scale.set(r, 1, r);
        o.malla.visible = o.dur - o.t > 0.04 || Math.floor(o.t * 30) % 2 === 0;
      }

      // 3) contracting charge ring during lock / kickout / portal wait
      if (espera?.activa) {
        const u = Math.max(0, Math.min(1, espera.progreso));
        const r = 34 * (1 - u * 0.72);
        aroCarga.position.set(espera.pos.x, Math.max(2, espera.pos.y - 6), espera.pos.z);
        aroCarga.scale.set(r, 1, r);
        aroCarga.visible = u < 0.8 || Math.floor(u * 30) % 2 === 0;
      } else {
        aroCarga.visible = false;
      }

      // 4) bumper elastic squash & stretch
      for (const b of bumperPivots.values()) {
        if (b.pop <= 0) continue;
        b.pop = Math.max(0, b.pop - dt);
        if (b.pop === 0) {
          b.pivot.scale.set(1, 1, 1);
          continue;
        }
        const u = 1 - b.pop / DUR_POP;
        const pulso = Math.sin(u * Math.PI);
        const sXZ = 1 + 0.22 * pulso;
        const sY = 1 - 0.12 * pulso;
        b.pivot.scale.set(sXZ, sY, sXZ);
      }
    },
  };
}
