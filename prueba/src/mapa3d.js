// PRUEBA TECNICA (se tira): el mockup de Blender (GLB) dibujado con el pixel art con toon de la prueba.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { LW, LH, PALETTE_SHADER, toon } from "./render.js";

const canvas = document.getElementById("c");
const r = new THREE.WebGLRenderer({ canvas, antialias: false });
r.setPixelRatio(1);
r.setSize(LW, LH, false);
r.shadowMap.enabled = true;
r.shadowMap.type = THREE.BasicShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color("#181425");
const cam = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
const params = new URLSearchParams(location.search);
const view = params.get("vista") || "cadet";
if (view === "arriba") {
  cam.position.set(0, 1900, 1);
  cam.lookAt(0, 0, 0);
} else {
  cam.position.set(0, 980, 860);
  cam.lookAt(0, 0, 30);
}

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

// el modelo viene en metros con 1 px del prototipo = 0.005 m: se escala a px (x200)
new GLTFLoader().load("assets/mapa3d_v3.glb", (gltf) => {
  const root = gltf.scene;
  root.scale.setScalar(200);
  root.traverse((o) => {
    if (!o.isMesh) return;
    const old = o.material;
    const mats = (Array.isArray(old) ? old : [old]).map((m) =>
      toon({
        color: m.color,
        emissive: m.emissive,
        emissiveIntensity: Math.min(1, m.emissiveIntensity || 0),
        map: m.map || null,
      })
    );
    o.material = Array.isArray(old) ? mats : mats[0];
    o.castShadow = o.receiveShadow = true;
  });
  scene.add(root);
  window.__ready = true;
  requestAnimationFrame(loop);
});

function loop() {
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
  requestAnimationFrame(loop);
}
