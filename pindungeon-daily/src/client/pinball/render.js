// PRUEBA TECNICA (se tira): la mesa en 3D dibujada como pixel art.
// 1) Se dibuja la escena a resolucion baja (LW x LH) en una imagen intermedia con profundidad.
// 2) Un efecto final pasa cada pixel al color mas cercano de Endesga 32 (con tramado ordenado) y pone un
//    contorno de 1 pixel donde una pieza queda delante de otra.
// 3) El canvas se amplia con CSS sin suavizar (image-rendering: pixelated).
// Coordenadas: la mesa usa px (x, y hacia el jugador, z arriba); en three: X = x - 256, Y = z, Z = y - 448.
import * as THREE from "three";
import { TABLE_W, TABLE_H, WALLS, WALL_HEIGHTS, BUMPERS, FLIPPERS, RAIL } from "./table.js";
import { TUNING } from "./physics.js";

export const LW = 288;
export const LH = 512;

const E32 = [
  "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
  "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
  "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
  "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569",
];

// toon: la luz en 3 escalones planos (sombra, medio, luz), sin degradado
const GRADIENT = (() => {
  const t = new THREE.DataTexture(new Uint8Array([90, 170, 255]), 3, 1, THREE.RedFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.needsUpdate = true;
  return t;
})();
export const toon = (params) => new THREE.MeshToonMaterial({ ...params, gradientMap: GRADIENT });

const toV = (x, y, z = 0) => new THREE.Vector3(x - TABLE_W / 2, z, y - TABLE_H / 2);

function loadImage(src) {
  return new Promise((ok, fail) => {
    const im = new Image();
    im.onload = () => ok(im);
    im.onerror = fail;
    im.src = src;
  });
}

function pixelTexture(canvas, repeatX = 1, repeatY = 1) {
  const t = new THREE.CanvasTexture(canvas);
  t.magFilter = THREE.NearestFilter;
  t.minFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeatX, repeatY);
  return t;
}

// un cuadro de 32x32 del atlas de la cripta (16 columnas)
function tileCanvas(atlas, index) {
  const c = document.createElement("canvas");
  c.width = c.height = 32;
  c.getContext("2d").drawImage(atlas, (index % 16) * 32, Math.floor(index / 16) * 32, 32, 32, 0, 0, 32, 32);
  return c;
}

function shrinkable(t) {
  // el piso se ve a ~la mitad de su tamano: promediar al encoger (mipmaps), nitido al ampliar
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  return t;
}

function floorTexture(atlas) {
  const c = document.createElement("canvas");
  c.width = TABLE_W;
  c.height = TABLE_H;
  const g = c.getContext("2d");
  g.fillStyle = "#181425";
  g.fillRect(0, 0, TABLE_W, TABLE_H);
  let seed = 3;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let r = 0; r < TABLE_H / 32; r++) {
    for (let col = 0; col < TABLE_W / 32; col++) {
      // pisos 0..5 sin sombra de muro (indices 2, 10, 18, 26, 34, 42) y a veces un adorno (50..55)
      let idx = 2 + 8 * Math.floor(rnd() * 6);
      if (rnd() < 0.06) idx = 50 + Math.floor(rnd() * 6);
      g.drawImage(atlas, (idx % 16) * 32, Math.floor(idx / 16) * 32, 32, 32, col * 32, r * 32, 32, 32);
    }
  }
  return shrinkable(pixelTexture(c));
}

export const PALETTE_SHADER = {
  uniforms: {
    tColor: { value: null },
    tDepth: { value: null },
    tNormal: { value: null },
    palette: { value: E32.map((h) => new THREE.Color("#" + h)) },
    res: { value: new THREE.Vector2(LW, LH) },
    near: { value: 1 },
    far: { value: 4000 },
    flash: { value: 0 },
    flashColor: { value: new THREE.Color("#ffffff") },
    drainPulso: { value: 0 },
    feverPulso: { value: 0 },
  },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tColor; uniform sampler2D tDepth; uniform sampler2D tNormal; uniform vec3 palette[32];
    uniform vec2 res; uniform float near; uniform float far;
    uniform float flash; uniform vec3 flashColor; uniform float drainPulso; uniform float feverPulso;
    varying vec2 vUv;
    float lin(float d){ float z = d * 2.0 - 1.0; return 2.0 * near * far / (far + near - z * (far - near)); }
    float bayer(vec2 p){
      int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
      int i = x + y * 4;
      float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
      for (int k = 0; k < 16; k++) if (k == i) return (m[k] + 0.5) / 16.0;
      return 0.5;
    }
    vec3 toSRGB(vec3 c){ return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
    vec3 nearestColor(vec3 c){
      vec3 best = palette[0]; float bd = 1e9;
      for (int i = 0; i < 32; i++) {
        vec3 d = c - palette[i];
        float e = 2.0 * d.r * d.r + 4.0 * d.g * d.g + 3.0 * d.b * d.b;
        if (e < bd) { bd = e; best = palette[i]; }
      }
      return best;
    }
    vec3 nrm(vec2 uv){ return normalize(texture2D(tNormal, uv).xyz * 2.0 - 1.0); }
    void main(){
      vec2 px = 1.0 / res;
      vec3 c = toSRGB(texture2D(tColor, vUv).rgb);
      float dith = (bayer(gl_FragCoord.xy) - 0.5) * 0.03;
      // 1) silueta: este pixel es la orilla de algo que esta delante de lo que lo rodea
      float d0 = lin(texture2D(tDepth, vUv).r);
      float dn = max(max(lin(texture2D(tDepth, vUv + vec2(px.x, 0.0)).r), lin(texture2D(tDepth, vUv - vec2(px.x, 0.0)).r)),
                     max(lin(texture2D(tDepth, vUv + vec2(0.0, px.y)).r), lin(texture2D(tDepth, vUv - vec2(0.0, px.y)).r)));
      // contorno de color (guia de pixel art de PinDungeon): un tono muy oscuro del color de la pieza, no negro;
      // asi lo delgado (el alambre del riel) sigue leyendose como metal
      if (dn - d0 > 14.0) { gl_FragColor = vec4(nearestColor(c * 0.58), 1.0); return; }
      // 2) orilla interna: la cara cambia de direccion (por ejemplo, tapa y frente de un muro) -> un tono
      //    mas oscuro del mismo color, no negro, como en el pixel art hecho a mano
      vec3 n0 = nrm(vUv);
      float edge = 0.0;
      vec2 nb[2]; nb[0] = vec2(-px.x, 0.0); nb[1] = vec2(0.0, px.y);
      for (int k = 0; k < 2; k++) {
        float dk = lin(texture2D(tDepth, vUv + nb[k]).r);
        if (abs(dk - d0) < 14.0 && dot(n0, nrm(vUv + nb[k])) < 0.8) edge = 1.0;
      }
      if (edge > 0.5) c *= 0.62;
      c = mix(c, flashColor, clamp(flash, 0.0, 0.35));
      float bordeAbajo = smoothstep(0.28, 0.0, vUv.y);
      c = mix(c, vec3(0.635, 0.149, 0.2), bordeAbajo * clamp(drainPulso, 0.0, 0.65));
      float bordeLado = smoothstep(0.14, 0.0, min(vUv.x, 1.0 - vUv.x));
      c = mix(c, vec3(0.173, 0.91, 0.961), bordeLado * clamp(feverPulso, 0.0, 0.35));
      gl_FragColor = vec4(nearestColor(c + dith), 1.0);
    }`,
};

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
    this.r.setPixelRatio(1);
    this.r.setSize(LW, LH, false);
    this.r.shadowMap.enabled = true;
    this.r.shadowMap.type = THREE.BasicShadowMap;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color("#181425");
    this.camera = new THREE.PerspectiveCamera(29.5, LW / LH, 1, 4000);
    this.camera.position.set(0, 1200, 1060);
    this.camera.lookAt(0, 0, 40);

    this.rt = new THREE.WebGLRenderTarget(LW, LH, {
      minFilter: THREE.NearestFilter,
      magFilter: THREE.NearestFilter,
      depthTexture: new THREE.DepthTexture(LW, LH),
    });
    // pasada de normales (la direccion de cada cara) para las orillas internas del toon
    this.rtN = new THREE.WebGLRenderTarget(LW, LH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.normalMat = new THREE.MeshNormalMaterial();
    this.post = new THREE.Scene();
    this.postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.postMat = new THREE.ShaderMaterial(PALETTE_SHADER);
    this.postMat.uniforms.tColor.value = this.rt.texture;
    this.postMat.uniforms.tDepth.value = this.rt.depthTexture;
    this.postMat.uniforms.tNormal.value = this.rtN.texture;
    this.postMat.uniforms.near.value = this.camera.near;
    this.postMat.uniforms.far.value = this.camera.far;
    this.post.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.postMat));

    const amb = new THREE.AmbientLight("#ffffff", 1.15);
    const sun = new THREE.DirectionalLight("#ffffff", 2.4);
    sun.position.set(-420, 900, -380);
    sun.target.position.set(0, 0, 0);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -340, right: 340, top: 520, bottom: -520, near: 10, far: 2400 });
    sun.shadow.bias = -0.002;
    this.scene.add(amb, sun, sun.target);
  }

  async build(table) {
    const atlas = await loadImage("assets/cripta_atlas.png");
    const bumperImg = await loadImage("assets/bumper.png");

    // piso
    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(TABLE_W, TABLE_H),
      toon({ map: floorTexture(atlas) })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    this.scene.add(floor);

    // muros: cada tramo es una caja; arriba la tapa del muro, a los lados el frente de la cripta
    const tapa = tileCanvas(atlas, 63);
    const frente = tileCanvas(atlas, 57);
    WALLS.forEach((line, wi) => {
      const h = WALL_HEIGHTS[wi];
      const thick = wi === 0 ? 30 : 8;
      for (let i = 0; i < line.length - 1; i++) {
        const [x0, y0] = line[i];
        const [x1, y1] = line[i + 1];
        const len = Math.hypot(x1 - x0, y1 - y0);
        if (len < 0.5) continue;
        const dx = (x1 - x0) / len;
        const dy = (y1 - y0) / len;
        // el contorno crece hacia afuera (a la izquierda de su sentido); los demas, centrados
        const off = wi === 0 ? thick / 2 : 0;
        const cx = (x0 + x1) / 2 + dy * off;
        const cy = (y0 + y1) / 2 - dx * off;
        const top = toon({ map: shrinkable(pixelTexture(tapa, (len + 2) / 32, thick / 32)) });
        const side = toon({ map: shrinkable(pixelTexture(frente, (len + 2) / 32, h / 32)) });
        const end = toon({ map: shrinkable(pixelTexture(frente, thick / 32, h / 32)) });
        const box = new THREE.Mesh(new THREE.BoxGeometry(len + 2, h, thick), [end, end, top, top, side, side]);
        box.position.copy(toV(cx, cy, h / 2));
        box.rotation.y = -Math.atan2(dy, dx);
        box.castShadow = box.receiveShadow = true;
        this.scene.add(box);
      }
    });

    // bumpers: cilindro de metal con la cara del bumper de la cripta encima (cuadro 0 normal, 1 golpe)
    this.bumperMeshes = BUMPERS.map((b) => {
      const frames = [0, 1].map((k) => {
        const c = document.createElement("canvas");
        c.width = c.height = 72;
        c.getContext("2d").drawImage(bumperImg, k * 72, 0, 72, 72, 0, 0, 72, 72);
        return pixelTexture(c);
      });
      const side = toon({ color: "#5a6988" });
      const topMat = toon({ map: frames[0], transparent: true, alphaTest: 0.5 });
      const g = new THREE.Group();
      const body = new THREE.Mesh(new THREE.CylinderGeometry(TUNING.bumperRadius, TUNING.bumperRadius + 2, 18, 24), [
        side,
        toon({ color: "#3a4466" }),
        side,
      ]);
      body.position.y = 9;
      const cap = new THREE.Mesh(new THREE.CircleGeometry(TUNING.bumperRadius + 6, 32), topMat);
      cap.rotation.x = -Math.PI / 2;
      cap.position.y = 18.5;
      body.castShadow = true;
      g.add(body, cap);
      g.position.copy(toV(b.x, b.y));
      this.scene.add(g);
      return { def: b, group: g, topMat, frames };
    });

    // paletas: cuerpo de metal claro con puntas redondas, liga de goma verde alrededor y tornillo dorado
    const flipperOutline = (dir, grow) => {
      // contorno de la paleta de PinDungeon (base r 11 en el eje, punta r 6 a 76 px), crecido "grow" px
      const rb = 11 + grow;
      const rt = 6 + grow;
      const L = 76;
      const a = Math.asin((rb - rt) / L); // angulo de las rectas tangentes a los dos circulos
      const pts = [];
      for (let i = 0; i <= 10; i++) {
        const t = -Math.PI / 2 - a + ((Math.PI + 2 * a) * i) / 10; // punta: de abajo a arriba por la derecha
        pts.push([L + Math.cos(t + Math.PI) * -rt, Math.sin(t + Math.PI) * -rt]);
      }
      for (let i = 0; i <= 16; i++) {
        const t = Math.PI / 2 + a + ((Math.PI - 2 * a) * i) / 16; // base: de arriba a abajo por la izquierda
        pts.push([Math.cos(t) * rb, Math.sin(t) * rb]);
      }
      const shape = new THREE.Shape();
      const m = pts.map(([x, y]) => [x * dir, y]);
      if (dir < 0) m.reverse();
      shape.moveTo(m[0][0], m[0][1]);
      for (const [x, y] of m.slice(1)) shape.lineTo(x, y);
      shape.closePath();
      return shape;
    };
    const slab = (shape, z0, h) => {
      const g = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, curveSegments: 8 });
      g.rotateX(Math.PI / 2); // forma en el plano de la mesa, grosor hacia arriba
      g.translate(0, z0 + h, 0);
      return g;
    };
    this.flipperMeshes = table.flippers.map((fl) => {
      const dir = fl.def.right ? -1 : 1;
      const g = new THREE.Group();
      const rubber = new THREE.Mesh(slab(flipperOutline(dir, 2), 1, 8), toon({ color: "#3e8948" }));
      const body = new THREE.Mesh(slab(flipperOutline(dir, 0), 2, 12), toon({ color: "#c0cbdc" }));
      const bolt = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 3, 10), toon({ color: "#feae34" }));
      bolt.position.y = 15.5;
      rubber.castShadow = body.castShadow = true;
      g.add(rubber, body, bolt);
      g.position.copy(toV(fl.def.x, fl.def.y));
      this.scene.add(g);
      return { fl, mesh: g };
    });

    // riel: dos alambres, travesanos y postes al piso
    const path = table.rail;
    const steel = toon({ color: "#ffffff" });
    const dark = toon({ color: "#8b9bb4" });
    for (const side of [-1, 1]) {
      const pts = [];
      for (let s = 0; s <= path.length; s += 6) {
        const { p, t } = path.at(s);
        const n = Math.hypot(t[0], t[1]) || 1;
        pts.push(toV(p[0] - (t[1] / n) * RAIL.gauge * side, p[1] + (t[0] / n) * RAIL.gauge * side, p[2] + TUNING.ballRadius - 7));
      }
      const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), pts.length * 2, 2.2, 6), steel);
      tube.castShadow = true;
      this.scene.add(tube);
    }
    for (let s = 20; s < path.length - 6; s += 44) {
      const { p, t } = path.at(s);
      const ang = Math.atan2(t[1], t[0]);
      const tie = new THREE.Mesh(new THREE.BoxGeometry(2, 2, RAIL.gauge * 2 + 4), dark);
      tie.position.copy(toV(p[0], p[1], p[2] + TUNING.ballRadius - 9));
      tie.rotation.y = -ang;
      this.scene.add(tie);
      if (p[2] > 10 && Math.round(s / 44) % 2 === 0) {
        const h = p[2] + TUNING.ballRadius - 9;
        const post = new THREE.Mesh(new THREE.BoxGeometry(3, h, 3), dark);
        post.position.copy(toV(p[0], p[1], h / 2));
        post.castShadow = true;
        this.scene.add(post);
      }
    }

    // bola
    this.ball = new THREE.Mesh(new THREE.SphereGeometry(TUNING.ballRadius, 16, 12), toon({ color: "#c0cbdc" }));
    this.ball.castShadow = true;
    const glint = new THREE.Mesh(new THREE.SphereGeometry(3, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
    glint.position.set(-4.5, 8, 4); // del lado de la luz y de la camara
    this.ball.add(glint);
    this.scene.add(this.ball);
  }

  draw(table) {
    const b = table.ballPos();
    this.ball.position.copy(toV(b.x, b.y, b.z + TUNING.ballRadius));
    for (const fm of this.flipperMeshes) fm.mesh.rotation.y = -fm.fl.body.getAngle();
    for (const bm of this.bumperMeshes) {
      const hit = bm.def.hit > 0;
      bm.topMat.map = bm.frames[hit ? 1 : 0];
      bm.group.scale.setScalar(hit ? 1.08 : 1);
    }
    this.r.setRenderTarget(this.rt);
    this.r.render(this.scene, this.camera);
    const bg = this.scene.background;
    this.scene.background = null;
    this.scene.overrideMaterial = this.normalMat;
    this.r.setRenderTarget(this.rtN);
    this.r.render(this.scene, this.camera);
    this.scene.overrideMaterial = null;
    this.scene.background = bg;
    this.r.setRenderTarget(null);
    this.r.render(this.post, this.postCam);
  }
}
