// Pre-allocated 3D arcade VFX (zero runtime geometries, materials or lights):
// 1) 64 pixel sparks in a single InstancedMesh (1 draw call)
// 2) Pool of 8 floor shockwave rings (RingGeometry at Y = 1.6)
// 3) Contracting charge ring while ball is held in lock / kickout / portal
// 4) Elastic squash-and-stretch ("pop") pivots for all table bumpers
import * as THREE from "three";

const MAX_SPARKS = 64;
const MAX_WAVES = 8;
const GRAVITY = -420;
const DUR_POP = 0.13;

export const RECIPES = {
  sling: ["#ead4aa", "#fee761"],
  bumper: ["#fee761", "#feae34", "#ffffff"],
  target: ["#f77622", "#2ce8f5"],
  gate: ["#2ce8f5", "#ffffff"],
  big: ["#2ce8f5", "#fee761", "#ffffff"],
  launch: ["#63c74d", "#fee761", "#f77622", "#ff0044"],
};

// Endesga 32 colors converted once more to linear so PALETTE_SHADER hits exact entries
function linearColor(hex, dst) {
  return dst.set(hex).convertSRGBToLinear();
}

export function createEffects3d(scene) {
  // --- 1) 64 pixel sparks (1 draw call) ---
  const geoSpark = new THREE.BoxGeometry(3.2, 3.2, 3.2);
  const sparkMat = new THREE.MeshBasicMaterial({ color: "#ffffff" });
  const inst = new THREE.InstancedMesh(geoSpark, sparkMat, MAX_SPARKS);
  inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  inst.frustumCulled = false;
  inst.castShadow = inst.receiveShadow = false;
  scene.add(inst);

  const dummy = new THREE.Object3D();
  const colorTmp = new THREE.Color();
  const sparkPool = Array.from({ length: MAX_SPARKS }, () => ({
    life: 0,
    dur: 0.3,
    x: 0,
    y: 0,
    z: 0,
    vx: 0,
    vy: 0,
    vz: 0,
  }));
  let cursorSpark = 0;
  let activeSparks = false;

  // initialize all instances hidden (scale 0)
  dummy.scale.set(0, 0, 0);
  dummy.updateMatrix();
  colorTmp.set("#ffffff");
  for (let i = 0; i < MAX_SPARKS; i++) {
    inst.setMatrixAt(i, dummy.matrix);
    inst.setColorAt(i, colorTmp);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;

  // --- 2) pool of 8 floor shockwave rings ---
  const geoRing = new THREE.RingGeometry(0.76, 1.0, 16);
  geoRing.rotateX(-Math.PI / 2);
  const waves = Array.from({ length: MAX_WAVES }, () => {
    const mat = new THREE.MeshBasicMaterial({ color: "#fee761", side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(geoRing, mat);
    mesh.visible = false;
    mesh.position.y = 1.6;
    scene.add(mesh);
    return { mesh, mat, t: 1, dur: 0.22, r0: 18 };
  });
  let cursorWave = 0;

  // --- 3) contracting charge ring for lock / kickout / portal ---
  const chargeMat = new THREE.MeshBasicMaterial({ color: "#2ce8f5", side: THREE.DoubleSide });
  linearColor("#2ce8f5", chargeMat.color);
  const chargeRing = new THREE.Mesh(geoRing, chargeMat);
  chargeRing.visible = false;
  scene.add(chargeRing);

  // --- 4) bumper squash-and-stretch pivots ---
  const bumperPivots = new Map(); // nombre -> { pivot, pop }

  // deterministic fast PRNG so sparks stay repeatable and allocation-free
  let seed = 1337;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

  return {
    // call before juntarFijas() so upper bumper meshes stay detached and pivot around bumper center
    mountBumpers(meshes, bumpers, toV) {
      for (const bm of bumpers) {
        const prefix = `${bm.nombre}_`;
        const parts = meshes.filter(
          (o) => o.parent && o.name.startsWith(prefix) && !o.name.endsWith("_Skirt")
        );
        if (!parts.length) continue;
        const center = toV(bm.x, bm.y, 0);
        const pivot = new THREE.Group();
        pivot.position.copy(center);
        for (const o of parts) {
          o.userData.bumperPop = true;
          o.geometry = o.geometry.clone();
          o.geometry.applyMatrix4(o.matrixWorld);
          o.geometry.translate(-center.x, 0, -center.z);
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

    sparks(pos, amount, colors = RECIPES.bumper, velScale = 1) {
      let changeColor = false;
      for (let k = 0; k < amount; k++) {
        const i = cursorSpark;
        cursorSpark = (cursorSpark + 1) % MAX_SPARKS;
        const p = sparkPool[i];
        const ang = rnd() * Math.PI * 2;
        const spd = (70 + rnd() * 130) * velScale;
        p.x = pos.x;
        p.y = Math.max(4, pos.y);
        p.z = pos.z;
        p.vx = Math.cos(ang) * spd;
        p.vz = Math.sin(ang) * spd;
        p.vy = (90 + rnd() * 140) * velScale;
        p.dur = 0.22 + rnd() * 0.2;
        p.life = p.dur;
        linearColor(colors[k % colors.length], colorTmp);
        inst.setColorAt(i, colorTmp);
        changeColor = true;
      }
      activeSparks = true;
      if (changeColor && inst.instanceColor) inst.instanceColor.needsUpdate = true;
    },

    wave(pos, radio0 = 20, color = "#fee761") {
      const o = waves[cursorWave];
      cursorWave = (cursorWave + 1) % MAX_WAVES;
      o.mesh.position.set(pos.x, pos.y > 24 ? pos.y - 10 : 1.6, pos.z);
      linearColor(color, o.mat.color);
      o.r0 = radio0;
      o.t = 0;
      o.dur = 0.22;
      o.mesh.visible = true;
      o.mesh.scale.set(radio0, 1, radio0);
    },

    popBumper(nombre) {
      const b = bumperPivots.get(nombre);
      if (b) b.pop = DUR_POP;
    },

    // espera: { activa: boolean, pos: THREE.Vector3, progreso: number } for lock/kickout/portal charge ring
    update(dt, wait) {
      // 1) sparks
      if (activeSparks) {
        let live = 0;
        for (let i = 0; i < MAX_SPARKS; i++) {
          const p = sparkPool[i];
          if (p.life <= 0) {
            dummy.scale.set(0, 0, 0);
            dummy.position.set(0, -100, 0);
            dummy.updateMatrix();
            inst.setMatrixAt(i, dummy.matrix);
            continue;
          }
          p.life = Math.max(0, p.life - dt);
          p.vy += GRAVITY * dt;
          p.x += p.vx * dt;
          p.y = Math.max(2, p.y + p.vy * dt);
          p.z += p.vz * dt;
          const u = p.life / p.dur;
          // stepped pixel shrink instead of smooth fade
          const sc = u > 0.65 ? 1 : u > 0.35 ? 0.7 : u > 0.1 ? 0.4 : 0;
          dummy.position.set(p.x, p.y, p.z);
          dummy.scale.set(sc, sc, sc);
          dummy.updateMatrix();
          inst.setMatrixAt(i, dummy.matrix);
          if (p.life > 0) live++;
        }
        inst.instanceMatrix.needsUpdate = true;
        activeSparks = live > 0;
      }

      // 2) shockwave rings
      for (const o of waves) {
        if (!o.mesh.visible) continue;
        o.t += dt;
        if (o.t >= o.dur) {
          o.mesh.visible = false;
          continue;
        }
        const u = o.t / o.dur;
        const ease = 1 - (1 - u) ** 3;
        const r = o.r0 * (1 + 1.2 * ease);
        o.mesh.scale.set(r, 1, r);
        o.mesh.visible = o.dur - o.t > 0.04 || Math.floor(o.t * 30) % 2 === 0;
      }

      // 3) contracting charge ring during lock / kickout / portal wait
      if (wait?.active) {
        const u = Math.max(0, Math.min(1, wait.progressValue));
        const r = 34 * (1 - u * 0.72);
        chargeRing.position.set(wait.pos.x, Math.max(2, wait.pos.y - 6), wait.pos.z);
        chargeRing.scale.set(r, 1, r);
        chargeRing.visible = u < 0.8 || Math.floor(u * 30) % 2 === 0;
      } else {
        chargeRing.visible = false;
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
        const pulse = Math.sin(u * Math.PI);
        const sXZ = 1 + 0.22 * pulse;
        const sY = 1 - 0.12 * pulse;
        b.pivot.scale.set(sXZ, sY, sXZ);
      }
    },
  };
}
