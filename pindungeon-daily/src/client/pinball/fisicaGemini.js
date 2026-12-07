// Fisica de la mesa de Gemini: planck.js (Box2D, el motor de PinDungeon) con los numeros de PinDungeon.
// La geometria sale de mesaGemini.js (que lee el JSON exportado del generador de Blender). Sin nada del
// navegador: corre en Node para medir (herramientas/sim_gemini.mjs).
//
// La bola esta en uno de cuatro modos:
//   "mesa"    fisica plana de planck;
//   "riel"    sobre una curva con altura (rail.js): rampa del balcon, rampa de la cripta, rieles 3 y 4;
//   "lock"    detenida en el lock de la camara elevada de la cripta, antes de bajar por el riel 3 o el 4;
//   "kickout" detenida en el kickout derecho, antes de que la escupa;
//   "portal"  detenida en la entrada de un riel motorizado (mapa 05: elevador del hotel, tunel del metro).
//
// La misma clase corre otras mesas: opciones.leer es la funcion que convierte su JSON (mesaNocturna.js).
import { World, Vec2, Circle, Polygon, Edge, RevoluteJoint } from "planck";
import { K as K_MESA, leerMesa } from "./mesaGemini.js";
import { G_PLANE, G_SCALE as K, RailPath, RailRide } from "./rail.js";

export const PX = 32; // px por metro, como PinDungeon (love.physics.setMeter(32))
const m = (px) => px / PX;
const V = (x, y) => new Vec2(m(x), m(y));

export const TUNING = {
  // heavier ball: real table slope; speeds below are the PinDungeon ones times K = sqrt(980 / 720)
  gravity: G_PLANE,
  flipperTorque: (4200000 / (PX * PX)) * K * K,
  flipperUp: 22 * K,
  flipperDown: 20 * K,
  flipperDensity: 4.0,
  ballRestitution: 0.36, // steel ball on rubber: less bounce reads as weight
  ballFriction: 0.04,
  ballDamping: 0.08 * K,
  maxSpeed: 1800 * K,
  bumperKick: 620 * K,
  slingKick: 520 * K,
  // speed grows with the pull like a real spring (energy ~ pull^2, so speed ~ pull): below ~65 % the
  // ball climbs part of the lane and rolls back (exit needs ~1,200 * K px/s in the 5 tables)
  launchMin: 0,
  launchMax: 1800 * K, // the table caps every ball at maxSpeed, so more than this does nothing
  // cuanto cuesta subir en cada riel (ver rail.js); se calibra con la sonda
  zCost: { balcon: 0.3, cripta: 0.3, r3: 1, r4: 1 },
  lockTime: 0.8,
  kickoutTime: 0.9,
  kickoutSpeed: 520 * K,
  // empujon automatico si la bola se queda quieta en la mesa (encima de algo plano), como el nudge de los
  // pinballs de video; no cuenta si esta sobre una paleta (ahi el jugador decide cuando tirar)
  nudgeAfter: 1.5,
  nudgeSpeed: 420 * K,
  // skill shot: releasing the plunger inside this band (whole percent, as shown) scores PUNTOS.skill
  // spinner: share of the ball speed it keeps after spinning the flap (a real spinner takes energy); one
  // turn per spinnerVuelta px/s, up to 12
  spinnerFreno: 0.8,
  spinnerVuelta: 250 * K,
  spinnerEspera: 4, // s a ramp-mouth spinner waits after the ball goes up its ramp
  skillMin: 0.72,
  skillMax: 0.84,
};
// Puntos de cada cosa (primera version; se ajustan cuando se disene el juego diario)
export const PUNTOS = {
  bumper: 100,
  sling: 10,
  blanco: 250,
  kickout: 1000,
  lock: 2500, // la rampa de la cripta completa
  balcon: 10000, // la rampa del balcon completa
  rielBajada: 500, // la bola baja del lock por el riel 3 o el 4
  // mapa 05
  domo: 1500, // la rampa del domo completa
  rampa: 2000, // la rampa en U o la de la torre hasta el manifold
  hotel: 5000, // el elevador del hotel
  metro: 3000, // el tunel del metro
  skill: 1500, // soltar el lanzador dentro de la franja, una vez por bola
  // mapa 06 (Grand Piano)
  pianoR1: 1500, // rampa espiral Clave de Sol
  pianoR2: 2500, // rampa Arpa Carmesi bajo la tapa del Gran Piano
  pianoR3: 2000, // puente del organo de 21 tubos
  pianoR4: 2000, // rampa-teclado de 2 octavas
  resonance: 3000, // scoop acustico VUK
  octava: 2500, // bono al completar el arco de 8 notas
  palco: 3000, // la bola llega al lock del palco del Gran Piano
  sinfonia: 15000, // las 3 lamparas del palco prendidas
  spinner: 100, // por cada vuelta del spinner
};
export const VALLA_PASADAS = 2; // pasadas que aguanta cada valla de outlane por bola
const WALL_BIT = 0x0002; // las paletas no chocan con los muros (los embudos tocan su base)

// patada activa de kick.lua: conserva casi todo lo lateral y suma la patada sobre la normal
function kickApply(vx, vy, nx, ny, strength) {
  const vn = vx * nx + vy * ny;
  const tx = vx - vn * nx;
  const ty = vy - vn * ny;
  const out = Math.max(vn, 0) * 0.5 + strength;
  return [tx * 0.9 + nx * out, ty * 0.9 + ny * out];
}

export class MesaGemini {
  // opciones.bolas: bolas por partida (3 en el juego; Infinity para la sonda)
  constructor(datos, opciones = {}) {
    this.bolasPorPartida = opciones.bolas ?? 3;
    this.score = 0;
    this.bola = 1;
    this.gameOver = false;
    const mesa = (this.mesa = (opciones.leer ?? leerMesa)(datos));
    this.world = new World({ gravity: new Vec2(0, m(TUNING.gravity)) });
    this.events = [];
    this.pending = [];
    this.modo = "mesa";
    this.timer = 0;
    this.timerTotal = 0;
    this.cooldown = 0;
    this.flipperCooldown = 0;
    // lock: exit rails (alternating), prize per arrival, and optional lamps with a bonus on the last one
    this.lockConf = { salidas: ["r3", "r4"], premio: "lock", ...mesa.lock };
    this.lockIdx = 0;
    this.lucesLock = 0;
    this.quieta = 0;
    this.nudgeSeed = 11;
    this.plunger = 0;
    this.inLane = true;
    this.skillListo = true; // the first launch of each ball can be a skill shot
    this.stats = {
      balcon: 0, balconIntentos: 0, cripta: 0, criptaIntentos: 0, regresos: 0,
      bumpers: 0, slings: 0, blancos: 0, kickouts: 0, drains: 0, sinfonias: 0,
    };
    for (const [nombre, r] of Object.entries(mesa.rieles)) {
      this.stats[nombre] ??= 0;
      if (r.boca) this.stats[nombre + "Intentos"] ??= 0;
    }
    this.desviador = 0; // a que bajada manda el desviador la siguiente bola

    const fijos = this.world.createBody({ type: "static" });
    const solido = (shape, rest, data) =>
      fijos.createFixture({ shape, restitution: rest, friction: 0.1, filterCategoryBits: WALL_BIT, userData: data });
    for (const s of mesa.solidos) solido(new Polygon(s.puntos.map(([x, y]) => V(x, y))), 0.3, { type: "muro", ref: s });
    for (const p of mesa.postes) solido(new Circle(V(p.x, p.y), m(p.r)), 0.4, { type: "poste" });
    for (const r of mesa.rebotes) solido(new Polygon(r.map(([x, y]) => V(x, y))), 0.75, { type: "rebote" });
    for (const s of mesa.slings) solido(new Polygon(s.puntos.map(([x, y]) => V(x, y))), 0.5, { type: "sling", ref: s });
    this.blancos = mesa.blancos.map((b) => {
      b.hit = 0;
      solido(new Polygon(b.puntos.map(([x, y]) => V(x, y))), 0.3, { type: "blanco", ref: b });
      return b;
    });
    this.bumpers = mesa.bumpers.map((b) => {
      b.hit = 0;
      fijos.createFixture({ shape: new Circle(V(b.x, b.y), m(b.r)), restitution: 0.6, userData: { type: "bumper", ref: b } });
      return b;
    });
    // compuerta del carril: solo deja subir
    fijos.createFixture({
      shape: new Edge(V(...mesa.compuerta.a), V(...mesa.compuerta.b)),
      restitution: 0.2,
      filterCategoryBits: WALL_BIT,
      userData: { type: "compuerta" },
    });
    if (mesa.kickout) {
      fijos.createFixture({
        shape: new Circle(V(mesa.kickout.x, mesa.kickout.y), m(mesa.kickout.r * 0.45)),
        isSensor: true,
        userData: { type: "kickout" },
      });
    }
    // vallas de los outlanes: solidas hasta que la bola pasa VALLA_PASADAS veces; suben con cada bola nueva
    this.vallas = (mesa.vallas ?? []).map((v) => {
      v.fixture = solido(new Polygon(v.puntos.map(([x, y]) => V(x, y))), 0.5, { type: "valla", ref: v });
      v.golpes = 0;
      v.hit = 0;
      v.espera = 0;
      return v;
    });
    // spinners: a sensor across the flap. One at a ramp mouth scores but does not brake (the ramp needs the speed)
    this.spinners = (mesa.spinners ?? []).map((sp) => {
      sp.hit = 0;
      // the ramp whose mouth it guards: the mouth takes the ball first, so entrarBoca spins it
      sp.riel = Object.entries(mesa.rieles).find(([, r]) => r.boca && Math.hypot(r.boca.x - sp.x, r.boca.y - sp.y) < 36 * K_MESA)?.[0];
      sp.freno = sp.riel ? 1 : (sp.freno ?? TUNING.spinnerFreno);
      const [ca, sa] = [Math.cos(sp.angulo), Math.sin(sp.angulo)];
      const [hx, hy] = [(ca * sp.ancho) / 2, (sa * sp.ancho) / 2];
      const [nx, ny] = [-sa * 2, ca * 2];
      const pts = [[-hx - nx, -hy - ny], [hx - nx, hy - ny], [hx + nx, hy + ny], [-hx + nx, -hy + ny]];
      fijos.createFixture({ shape: new Polygon(pts.map(([x, y]) => V(sp.x + x, sp.y + y))), isSensor: true, userData: { type: "spinner", ref: sp } });
      return sp;
    });
    // portales: la bola entra al sensor, se detiene y sale por un riel motorizado
    for (const p of mesa.portales ?? []) {
      this.stats[p.nombre] = 0;
      fijos.createFixture({ shape: new Circle(V(p.x, p.y), m(p.r * 0.6)), isSensor: true, userData: { type: "portal", ref: p } });
    }

    this.rieles = {};
    for (const [nombre, r] of Object.entries(mesa.rieles)) {
      const path = new RailPath(r.puntos);
      this.rieles[nombre] = { nombre, def: r, path, ride: new RailRide(path, r.zCost ?? TUNING.zCost[nombre] ?? 1, r.motor) };
      if (r.boca) {
        fijos.createFixture({ shape: new Circle(V(r.boca.x, r.boca.y), m(r.boca.r)), isSensor: true, userData: { type: "boca", riel: nombre } });
      }
    }

    this.flippers = mesa.paletas.map((f) => this.makeFlipper(f));

    this.ball = this.world.createBody({ type: "dynamic", bullet: true, position: V(mesa.inicio.x, mesa.inicio.y), linearDamping: TUNING.ballDamping });
    this.ball.createFixture({
      shape: new Circle(m(mesa.rBola)),
      density: 1.2,
      restitution: TUNING.ballRestitution,
      friction: TUNING.ballFriction,
      userData: { type: "ball" },
    });

    const otro = (c) => {
      const a = c.getFixtureA().getUserData();
      const b = c.getFixtureB().getUserData();
      return a && a.type === "ball" ? b : b && b.type === "ball" ? a : null;
    };
    this.world.on("pre-solve", (c) => {
      const o = otro(c);
      if (o && o.type === "compuerta" && this.ball.getLinearVelocity().y < 0) c.setEnabled(false);
    });
    this.world.on("begin-contact", (c) => {
      const o = otro(c);
      if (o) this.pending.push(o);
    });
  }

  sumar(kind) {
    const p = PUNTOS[kind] ?? 0;
    if (p && !this.gameOver) this.score += p;
    return p;
  }

  nuevaPartida() {
    this.score = 0;
    this.lucesLock = 0;
    this.bola = 1;
    this.gameOver = false;
    this.resetBall();
  }

  makeFlipper(f) {
    const dir = f.right ? -1 : 1;
    const anchor = this.world.createBody({ type: "static", position: V(f.x, f.y) });
    const body = this.world.createBody({ type: "dynamic", bullet: true, position: V(f.x, f.y), gravityScale: 0, angularDamping: 26 });
    const opts = { density: TUNING.flipperDensity, restitution: 0.25, friction: 0.2, filterMaskBits: 0xffff & ~WALL_BIT, userData: { type: "flipper", right: f.right } };
    body.createFixture({
      shape: new Polygon([
        new Vec2(0, -m(f.rEje)),
        new Vec2(dir * m(f.largo), -m(f.rPunta)),
        new Vec2(dir * m(f.largo), m(f.rPunta)),
        new Vec2(0, m(f.rEje)),
      ]),
      ...opts,
    });
    body.createFixture({ shape: new Circle(m(f.rEje)), ...opts });
    body.createFixture({ shape: new Circle(new Vec2(dir * m(f.largo), 0), m(f.rPunta)), ...opts });
    const lim = f.reposo;
    const joint = this.world.createJoint(
      new RevoluteJoint(
        { enableLimit: true, lowerAngle: -lim, upperAngle: lim, enableMotor: true, maxMotorTorque: TUNING.flipperTorque, motorSpeed: f.right ? -TUNING.flipperDown : TUNING.flipperDown },
        anchor,
        body,
        V(f.x, f.y)
      )
    );
    body.setAngle(f.right ? -lim : lim);
    return { def: f, body, joint, pressed: false, reposo: f.right ? -lim : lim };
  }

  setFlipper(i, pressed) {
    const fl = this.flippers[i];
    fl.pressed = pressed;
    if (fl.def.right) fl.joint.setMotorSpeed(pressed ? TUNING.flipperUp : -TUNING.flipperDown);
    else fl.joint.setMotorSpeed(pressed ? -TUNING.flipperUp : TUNING.flipperDown);
  }

  // potencia 0..1 al soltar el lanzador
  launch(power) {
    if (!this.inLane || this.modo !== "mesa" || this.gameOver) return;
    const p = this.ball.getPosition();
    if (p.x * PX < this.mesa.carrilX || p.y * PX < this.mesa.alto * 0.8) return;
    const v = TUNING.launchMin + (TUNING.launchMax - TUNING.launchMin) * Math.max(0, Math.min(1, power));
    this.ball.setLinearVelocity(new Vec2(0, -m(v)));
    this.inLane = false;
    if (this.skillListo) {
      this.skillListo = false;
      const pct = Math.round(Math.max(0, Math.min(1, power)) * 100);
      if (pct >= Math.round(TUNING.skillMin * 100) && pct <= Math.round(TUNING.skillMax * 100)) {
        this.events.push({ kind: "skill", puntos: this.sumar("skill"), x: p.x * PX, y: p.y * PX, z: 16 * K_MESA });
      }
    }
  }

  resetBall() {
    for (const v of this.vallas ?? []) {
      v.golpes = 0;
      v.fixture.setSensor(false);
    }
    this.modo = "mesa";
    this.ball.setActive(true);
    this.ball.setTransform(V(this.mesa.inicio.x, this.mesa.inicio.y), 0);
    this.ball.setLinearVelocity(new Vec2(0, 0));
    this.ball.setAngularVelocity(0);
    this.inLane = true;
    this.skillListo = true;
  }

  detener(modo, x, y, t) {
    this.modo = modo;
    this.timer = t;
    this.timerTotal = t;
    this.parada = { x, y };
    this.ball.setActive(false);
    this.ball.setTransform(V(x, y), 0);
  }

  soltar(x, y, vx, vy) {
    this.modo = "mesa";
    this.cooldown = 0.4;
    this.ball.setActive(true);
    this.ball.setTransform(V(x, y), 0);
    this.ball.setLinearVelocity(V(vx, vy));
  }

  // the ball crosses a spinner: turns by its speed, points per turn, and it keeps spinnerFreno of its speed
  girarSpinner(sp) {
    if (sp.hit > 0) return;
    sp.hit = 0.25;
    const v = this.ball.getLinearVelocity();
    const vueltas = Math.max(1, Math.min(12, Math.round((Math.hypot(v.x, v.y) * PX) / TUNING.spinnerVuelta)));
    let puntos = 0;
    for (let i = 0; i < vueltas; i++) puntos += this.sumar("spinner");
    if (sp.freno < 1) this.ball.setLinearVelocity(new Vec2(v.x * sp.freno, v.y * sp.freno));
    this.stats.spinners = (this.stats.spinners ?? 0) + 1;
    const p = this.ball.getPosition();
    this.events.push({ kind: "spinner", nombre: sp.nombre, vueltas, puntos, x: p.x * PX, y: p.y * PX, z: 12 * K_MESA });
  }

  subirRiel(nombre, rapidez) {
    this.riel = this.rieles[nombre];
    this.riel.ride.start(rapidez);
    // a lift (Gemini balcony): a fast enough ball rides at a fixed speed up to hastaZ
    const lift = this.riel.def.ascensor;
    if (lift) {
      this.riel.ride.motor = rapidez >= lift.min ? lift.v : 0;
      this.riel.ride.motorHastaZ = lift.hastaZ;
    }
    this.modo = "riel";
    this.ball.setActive(false);
  }

  entrarBoca(nombre) {
    const r = this.rieles[nombre];
    const v = this.ball.getLinearVelocity();
    const { t } = r.path.at(0);
    const txy = Math.hypot(t[0], t[1]) || 1;
    const along = (v.x * PX * t[0] + v.y * PX * t[1]) / txy;
    this.stats[nombre + "Intentos"]++;
    // toda bola que entra a la boca sube la rampa: si va lenta, sube un poco y se regresa sola. Solo se
    // ignora la que va de salida (al regresar de la rampa) o de lado
    if (along < 40) return;
    // the spinner at this mouth turns as the ball goes in; it waits out the ride so a ball that rolls back
    // down past it does not score it again
    for (const sp of this.spinners) {
      if (sp.riel !== nombre) continue;
      this.girarSpinner(sp);
      sp.hit = TUNING.spinnerEspera;
    }
    this.subirRiel(nombre, along);
    this.events.push({ kind: "rail_in", riel: nombre, x: r.def.boca.x, y: r.def.boca.y, z: 14 * K_MESA });
  }

  finDeRiel(out) {
    const r = this.riel;
    if (out.where === "mouth" && r.def.boca === undefined && !r.def.regreso) {
      // un riel sin boca que se quedo sin fuerza (no deberia pasar): la empuja a seguir
      this.subirRiel(r.nombre, 150);
      return;
    }
    if (out.where === "mouth" && r.def.regreso === "lock") {
      // un riel que sale del lock (3 o 4) y no tuvo fuerza: regresa al lock y vuelve a salir
      this.stats.lockReintentos = (this.stats.lockReintentos ?? 0) + 1;
      this.detener("lock", out.x, out.y, TUNING.lockTime * 0.5);
      this.parada.z = r.path.at(0).p[2];
      return;
    }
    if (out.where === "mouth") {
      this.stats.regresos++;
      this.events.push({ kind: "rail_back", riel: r.nombre });
      this.soltar(out.x, out.y, out.vx, out.vy);
      return;
    }
    this.stats[r.nombre]++;
    const endZ = r.path.at(r.path.length).p[2];
    if (r.def.fin === "desviador") {
      // manifold: alterna la bajada en cada pasada y la bola sigue sin pararse
      const sig = r.def.siguiente[this.desviador++ % r.def.siguiente.length];
      this.events.push({ kind: "rail_out", riel: r.nombre, puntos: this.sumar(r.def.premio ?? "rampa"), siguiente: sig, x: out.x, y: out.y, z: endZ });
      this.subirRiel(sig, Math.max(150, Math.hypot(out.vx, out.vy)));
      return;
    }
    if (r.def.fin === "kickout") {
      this.events.push({ kind: "rail_out", riel: r.nombre, puntos: this.sumar("balcon"), x: out.x, y: out.y, z: endZ });
      this.entrarKickout();
    } else if (r.def.fin === "lock") {
      const { premio, luces, bono } = this.lockConf;
      if (luces) this.lucesLock++;
      this.events.push({ kind: "lock", riel: r.nombre, puntos: this.sumar(premio), luces: this.lucesLock, x: out.x, y: out.y, z: endZ });
      if (luces && this.lucesLock >= luces) {
        this.lucesLock = 0;
        this.stats.sinfonias++;
        this.events.push({ kind: "sinfonia", puntos: this.sumar(bono), x: out.x, y: out.y, z: endZ });
      }
      this.detener("lock", out.x, out.y, TUNING.lockTime);
      this.parada.z = endZ;
    } else {
      this.events.push({ kind: "rail_out", riel: r.nombre, puntos: this.sumar(r.def.premio ?? "rielBajada"), x: out.x, y: out.y, z: endZ });
      this.soltar(out.x, out.y, out.vx, out.vy);
    }
  }

  // un rebote cuenta como una pasada (los rebotes seguidos de la misma bajada no cuentan doble)
  golpeValla(v) {
    if (v.espera > 0 || v.golpes >= VALLA_PASADAS) return;
    v.golpes++;
    v.hit = 0.25;
    v.espera = 0.6;
    this.stats.vallas = (this.stats.vallas ?? 0) + 1;
    this.events.push({ kind: "valla", valla: v.nombre, quedan: VALLA_PASADAS - v.golpes, x: (v.a[0] + v.b[0]) / 2, y: (v.a[1] + v.b[1]) / 2, z: 12 * K_MESA });
    if (v.golpes >= VALLA_PASADAS) v.fixture.setSensor(true); // se baja: ya no choca
  }

  entrarPortal(p) {
    this.stats[p.nombre]++;
    this.events.push({ kind: "portal", portal: p.nombre, x: p.x, y: p.y, z: 16 * K_MESA });
    this.portal = p;
    this.detener("portal", p.x, p.y, p.espera);
  }

  entrarKickout() {
    this.stats.kickouts++;
    this.events.push({ kind: "kickout", puntos: this.sumar("kickout"), x: this.mesa.kickout.x, y: this.mesa.kickout.y, z: 16 * K_MESA });
    this.detener("kickout", this.mesa.kickout.x, this.mesa.kickout.y, TUNING.kickoutTime);
  }

  step(dt) {
    this.cooldown = Math.max(0, this.cooldown - dt);
    this.flipperCooldown = Math.max(0, this.flipperCooldown - dt);
    for (const b of this.bumpers) b.hit = Math.max(0, b.hit - dt);
    for (const b of this.blancos) b.hit = Math.max(0, b.hit - dt);
    for (const sp of this.spinners) sp.hit = Math.max(0, sp.hit - dt);
    for (const v of this.vallas) {
      v.hit = Math.max(0, v.hit - dt);
      v.espera = Math.max(0, v.espera - dt);
    }

    if (this.modo === "riel") {
      const out = this.riel.ride.step(dt);
      if (out) this.finDeRiel(out);
    } else if (this.modo === "lock" || this.modo === "kickout" || this.modo === "portal") {
      this.timer -= dt;
      if (this.timer <= 0) {
        if (this.modo === "portal") {
          this.subirRiel(this.portal.riel, this.rieles[this.portal.riel].def.motor ?? 300);
        } else if (this.modo === "lock") {
          // the lock alternates its exit rails (Gemini: r3 to the left inlane, then r4)
          const salidas = this.lockConf.salidas;
          const nombre = salidas[this.lockIdx++ % salidas.length];
          this.events.push({ kind: "lock_fire" });
          this.subirRiel(nombre, 120);
        } else {
          const k = TUNING.kickoutSpeed;
          this.events.push({ kind: "kickout_fire" });
          this.soltar(this.mesa.kickout.x, this.mesa.kickout.y + this.mesa.rBola, -0.25 * k, 0.97 * k);
        }
      }
    } else {
      this.world.step(dt);
    }

    for (const ev of this.pending.splice(0)) {
      if (this.modo !== "mesa") break;
      if (ev.type === "bumper") this.patear(ev.ref.x, ev.ref.y, null, TUNING.bumperKick, ev.ref, "bumper");
      else if (ev.type === "sling") this.patearSling(ev.ref);
      else if (ev.type === "blanco") {
        ev.ref.hit = 0.25;
        this.stats.blancos++;
        this.events.push({ kind: "blanco", ref: ev.ref, puntos: this.sumar("blanco"), x: ev.ref.cx, y: ev.ref.cy, z: 14 * K_MESA });
      } else if (ev.type === "boca" && this.cooldown <= 0) this.entrarBoca(ev.riel);
      else if (ev.type === "kickout" && this.cooldown <= 0) this.entrarKickout();
      else if (ev.type === "portal" && this.cooldown <= 0) this.entrarPortal(ev.ref);
      else if (ev.type === "valla") this.golpeValla(ev.ref);
      else if (ev.type === "spinner") this.girarSpinner(ev.ref);
      else if (ev.type === "flipper" && this.flipperCooldown <= 0) {
        const fl = this.flippers.find((f) => f.def.right === ev.right);
        if (fl && Math.abs(fl.body.getAngularVelocity()) > 5) {
          const bp = this.ball.getPosition();
          this.flipperCooldown = 0.08;
          this.events.push({ kind: "flipper", right: ev.right, x: bp.x * PX, y: bp.y * PX, z: 12 * K_MESA });
        }
      }
    }

    if (this.modo === "mesa") {
      const v = this.ball.getLinearVelocity();
      const sp = Math.hypot(v.x, v.y) * PX;
      if (sp > TUNING.maxSpeed) this.ball.setLinearVelocity(new Vec2((v.x * TUNING.maxSpeed) / sp, (v.y * TUNING.maxSpeed) / sp));
      const p = this.ball.getPosition();
      const x = p.x * PX;
      const y = p.y * PX;
      // un lanzamiento flojo que regresa al carril queda listo para tirar otra vez
      if (!this.inLane && x > this.mesa.carrilX && y > this.mesa.alto * 0.8 && sp < 20) this.inLane = true;
      const sobrePaleta = this.mesa.paletas.some((f) => Math.abs(y - f.y) < 60 && (f.right ? x < f.x + 20 && x > f.x - f.largo - 20 : x > f.x - 20 && x < f.x + f.largo + 20));
      if (sp < 15 && !this.inLane && !sobrePaleta) this.quieta += dt;
      else this.quieta = 0;
      if (this.quieta > TUNING.nudgeAfter) {
        this.quieta = 0;
        this.nudgeSeed = (this.nudgeSeed * 16807) % 2147483647;
        const lado = this.nudgeSeed % 2 ? 1 : -1;
        // en diagonal hacia arriba: saca a la bola de una cara plana de frente a la gravedad (arriba de las
        // medallas) y de la bolsa sin salida que queda entre los hazards derechos, el divisor del carril y el
        // techo del chute (23 px de ancho, abierta solo hacia arriba)
        this.ball.setLinearVelocity(V(lado * TUNING.nudgeSpeed * 0.55, -TUNING.nudgeSpeed));
        this.events.push({ kind: "nudge" });
      }
      if (y > this.mesa.alto + 20) {
        this.stats.drains++;
        if (this.bola >= this.bolasPorPartida) {
          // se acabo la partida: la bola se queda en el carril hasta que empiece otra
          this.gameOver = true;
          this.events.push({ kind: "game_over", score: this.score });
          this.resetBall();
          this.inLane = false;
        } else {
          this.bola++;
          this.events.push({ kind: "drain", bola: this.bola, x, y: this.mesa.alto, z: 8 * K_MESA });
          this.resetBall();
        }
      }
    }
  }

  patear(cx, cy, normal, fuerza, ref, kind) {
    const bp = this.ball.getPosition();
    let nx;
    let ny;
    if (normal) [nx, ny] = normal;
    else {
      nx = bp.x * PX - cx;
      ny = bp.y * PX - cy;
      const d = Math.hypot(nx, ny) || 1;
      nx /= d;
      ny /= d;
    }
    const v = this.ball.getLinearVelocity();
    const [vx, vy] = kickApply(v.x * PX, v.y * PX, nx, ny, fuerza);
    this.ball.setLinearVelocity(V(vx, vy));
    if (ref) ref.hit = 0.09;
    this.stats[kind + "s"]++;
    this.events.push({
      kind,
      puntos: this.sumar(kind),
      x: kind === "bumper" ? cx : bp.x * PX,
      y: kind === "bumper" ? cy : bp.y * PX,
      z: (kind === "bumper" ? 18 : 12) * K_MESA,
      nombre: ref?.nombre,
    });
  }

  // el slingshot solo patea si la bola le pega del lado de goma (el que mira al centro)
  patearSling(s) {
    const bp = this.ball.getPosition();
    const [a] = s.borde;
    const lado = (bp.x * PX - a[0]) * s.normal[0] + (bp.y * PX - a[1]) * s.normal[1];
    if (lado > 0) this.patear(0, 0, s.normal, TUNING.slingKick, s, "sling");
  }

  // posicion de la bola para dibujar: x, y, z (altura) en px de fisica
  ballPos() {
    if (this.modo === "riel") {
      const p = this.riel.ride.position();
      return { x: p[0], y: p[1], z: p[2] };
    }
    if (this.modo === "lock" || this.modo === "kickout" || this.modo === "portal") return { x: this.parada.x, y: this.parada.y, z: this.parada.z ?? 0 };
    const p = this.ball.getPosition();
    return { x: p.x * PX, y: p.y * PX, z: 0 };
  }

  ballSpeed() {
    if (this.modo !== "mesa") return 0;
    const v = this.ball.getLinearVelocity();
    return Math.hypot(v.x, v.y) * PX;
  }

  // progreso en el riel actual (null si la bola no esta en un riel)
  railProgress() {
    if (this.modo !== "riel" || !this.riel) return null;
    const len = this.riel.path.length || 1;
    const s = this.riel.ride.s;
    return {
      nombre: this.riel.nombre,
      s,
      length: len,
      progress: Math.max(0, Math.min(1, s / len)),
      v: this.riel.ride.v,
      subidaFrac: this.riel.def.subidaFrac ?? 0.5,
      alLock: Boolean(this.riel.def.alLock),
    };
  }
}
