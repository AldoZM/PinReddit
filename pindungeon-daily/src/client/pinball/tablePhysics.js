// Physics of the Gemini table: planck.js (Box2D, PinDungeon's engine) with PinDungeon's numbers.
// The geometry comes from geminiTable.js (which reads the JSON exported by the Blender generator). Nothing from the
// browser: it runs in Node to measure (tools/sim_table.mjs).
//
// The ball is in one of four modes:
//   "mesa"    flat planck physics;
//   "riel"    on a curve with height (rail.js): balcony ramp, crypt ramp, rails 3 and 4;
//   "lock"    held in the lock of the raised crypt chamber, before going down rail 3 or 4;
//   "kickout" held in the right kickout, before it spits it out;
//   "portal"  held at the entrance of a motorized rail (map 05: hotel elevator, subway tunnel).
//
// The same class runs other tables: opciones.leer is the function that converts their JSON (nightCityTable.js).
import { World, Vec2, Circle, Polygon, Edge, RevoluteJoint } from "planck";
import { K as TABLE_K, readTable } from "./geminiTable.js";
import { G_PLANE, G_SCALE as K, RailPath, RailRide } from "./rail.js";

export const PX = 32; // px per meter, like PinDungeon (love.physics.setMeter(32))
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
  // how hard it is to climb each rail (see rail.js); tuned with the probe
  zCost: { balcon: 0.3, cripta: 0.3, r3: 1, r4: 1 },
  lockTime: 0.8,
  kickoutTime: 0.9,
  kickoutSpeed: 520 * K,
  // automatic nudge if the ball stays still on the table (on top of something flat), like the nudge of
  // video pinballs; it does not count if it is on a flipper (there the player decides when to shoot)
  nudgeAfter: 1.5,
  nudgeSpeed: 420 * K,
  // skill shot: releasing the plunger inside this band (whole percent, as shown) scores PUNTOS.skill
  // spinner: share of the ball speed it keeps after spinning the flap (a real spinner takes energy); one
  // turn per spinnerVuelta px/s, up to 12
  spinnerBrake: 0.8,
  spinnerTurn: 250 * K,
  spinnerWait: 4, // s a ramp-mouth spinner waits after the ball goes up its ramp
  skillMin: 0.72,
  skillMax: 0.84,
};
// Points for each thing (first version; tuned when the daily game is designed)
export const POINTS = {
  bumper: 100,
  sling: 10,
  target: 250,
  kickout: 1000,
  lock: 2500, // the full crypt ramp
  balcon: 10000, // the full balcony ramp
  wireDescent: 500, // the ball comes down from the lock by rail 3 or 4
  // mapa 05
  domo: 1500, // the full dome ramp
  ramp: 2000, // the U ramp or the tower one up to the manifold
  hotel: 5000, // the hotel elevator
  subway: 3000, // the subway tunnel
  skill: 1500, // releasing the launcher inside the band, once per ball
  // mapa 06 (Grand Piano)
  pianoR1: 1500, // Treble Clef spiral ramp
  pianoR2: 2500, // Crimson Harp ramp under the Grand Piano lid
  pianoR3: 2000, // bridge of the 21-pipe organ
  pianoR4: 2000, // 2-octave keyboard ramp
  resonance: 3000, // scoop acustico VUK
  octave: 2500, // bonus for completing the arc of 8 notes
  booth: 3000, // the ball reaches the lock of the Grand Piano's box
  symphony: 15000, // all 3 lamps of the box lit
  spinner: 100, // for each turn of the spinner
};
export const GATE_PASSES = 2; // passes each outlane gate takes per ball
const WALL_BIT = 0x0002; // the flippers do not collide with the walls (the funnels touch their base)

// active kick from kick.lua: keeps almost all of the sideways speed and adds the kick along the normal
function kickApply(vx, vy, nx, ny, strength) {
  const vn = vx * nx + vy * ny;
  const tx = vx - vn * nx;
  const ty = vy - vn * ny;
  const out = Math.max(vn, 0) * 0.5 + strength;
  return [tx * 0.9 + nx * out, ty * 0.9 + ny * out];
}

export class GeminiTable {
  // opciones.bolas: balls per game (3 in the game; Infinity for the probe)
  constructor(payload, options = {}) {
    this.ballsPerRun = options.balls ?? 3;
    this.score = 0;
    this.curBall = 1;
    this.gameOver = false;
    const mesa = (this.mesa = (options.read ?? readTable)(payload));
    this.world = new World({ gravity: new Vec2(0, m(TUNING.gravity)) });
    this.events = [];
    this.pending = [];
    this.modo = "mesa";
    this.timer = 0;
    this.timerTotal = 0;
    this.cooldown = 0;
    this.flipperCooldown = 0;
    // lock: exit rails (alternating), prize per arrival, and optional lamps with a bonus on the last one
    this.lockConf = { exits: ["r3", "r4"], prize: "lock", ...mesa.lock };
    this.lockIdx = 0;
    this.lockLights = 0;
    this.still = 0;
    this.nudgeSeed = 11;
    this.plunger = 0;
    this.inLane = true;
    this.skillReady = true; // the first launch of each ball can be a skill shot
    this.stats = {
      balcon: 0, balconyAttempts: 0, cripta: 0, cryptAttempts: 0, comebacks: 0,
      bumpers: 0, slings: 0, targets: 0, kickouts: 0, drains: 0, symphonies: 0,
    };
    for (const [nombre, r] of Object.entries(mesa.rails)) {
      this.stats[nombre] ??= 0;
      if (r.mouth) this.stats[nombre + "Attempts"] ??= 0;
    }
    this.diverter = 0; // which way down the diverter sends the next ball

    const fixed = this.world.createBody({ type: "static" });
    const solid = (shape, rest, data) =>
      fixed.createFixture({ shape, restitution: rest, friction: 0.1, filterCategoryBits: WALL_BIT, userData: data });
    for (const s of mesa.solids) solid(new Polygon(s.puntos.map(([x, y]) => V(x, y))), 0.3, { type: "muro", ref: s });
    for (const p of mesa.pegs) solid(new Circle(V(p.x, p.y), m(p.r)), 0.4, { type: "poste" });
    for (const r of mesa.bounces) solid(new Polygon(r.map(([x, y]) => V(x, y))), 0.75, { type: "bounce" });
    for (const s of mesa.slings) solid(new Polygon(s.puntos.map(([x, y]) => V(x, y))), 0.5, { type: "sling", ref: s });
    this.targets = mesa.targets.map((b) => {
      b.hit = 0;
      solid(new Polygon(b.puntos.map(([x, y]) => V(x, y))), 0.3, { type: "target", ref: b });
      return b;
    });
    this.bumpers = mesa.bumpers.map((b) => {
      b.hit = 0;
      fixed.createFixture({ shape: new Circle(V(b.x, b.y), m(b.r)), restitution: 0.6, userData: { type: "bumper", ref: b } });
      return b;
    });
    // lane gate: only lets the ball go up
    fixed.createFixture({
      shape: new Edge(V(...mesa.door.a), V(...mesa.door.b)),
      restitution: 0.2,
      filterCategoryBits: WALL_BIT,
      userData: { type: "door" },
    });
    if (mesa.kickout) {
      fixed.createFixture({
        shape: new Circle(V(mesa.kickout.x, mesa.kickout.y), m(mesa.kickout.r * 0.45)),
        isSensor: true,
        userData: { type: "kickout" },
      });
    }
    // outlane gates: solid until the ball passes VALLA_PASADAS times; they come back up with each new ball
    this.gates = (mesa.gates ?? []).map((v) => {
      v.fixture = solid(new Polygon(v.puntos.map(([x, y]) => V(x, y))), 0.5, { type: "gate", ref: v });
      v.hitCount = 0;
      v.hit = 0;
      v.wait = 0;
      return v;
    });
    // spinners: a sensor across the flap. One at a ramp mouth scores but does not brake (the ramp needs the speed)
    this.spinners = (mesa.spinners ?? []).map((sp) => {
      sp.hit = 0;
      // the ramp whose mouth it guards: the mouth takes the ball first, so entrarBoca spins it
      sp.wire = Object.entries(mesa.rails).find(([, r]) => r.mouth && Math.hypot(r.mouth.x - sp.x, r.mouth.y - sp.y) < 36 * TABLE_K)?.[0];
      sp.brake = sp.wire ? 1 : (sp.brake ?? TUNING.spinnerBrake);
      const [ca, sa] = [Math.cos(sp.angulo), Math.sin(sp.angulo)];
      const [hx, hy] = [(ca * sp.ancho) / 2, (sa * sp.ancho) / 2];
      const [nx, ny] = [-sa * 2, ca * 2];
      const pts = [[-hx - nx, -hy - ny], [hx - nx, hy - ny], [hx + nx, hy + ny], [-hx + nx, -hy + ny]];
      fixed.createFixture({ shape: new Polygon(pts.map(([x, y]) => V(sp.x + x, sp.y + y))), isSensor: true, userData: { type: "spinner", ref: sp } });
      return sp;
    });
    // portals: the ball enters the sensor, stops and leaves along a motorized rail
    for (const p of mesa.portals ?? []) {
      this.stats[p.nombre] = 0;
      fixed.createFixture({ shape: new Circle(V(p.x, p.y), m(p.r * 0.6)), isSensor: true, userData: { type: "portal", ref: p } });
    }

    this.rails = {};
    for (const [nombre, r] of Object.entries(mesa.rails)) {
      const path = new RailPath(r.puntos);
      this.rails[nombre] = { nombre, def: r, path, ride: new RailRide(path, r.zCost ?? TUNING.zCost[nombre] ?? 1, r.motor) };
      if (r.mouth) {
        fixed.createFixture({ shape: new Circle(V(r.mouth.x, r.mouth.y), m(r.mouth.r)), isSensor: true, userData: { type: "mouth", wire: nombre } });
      }
    }

    this.flippers = mesa.flipperDefs.map((f) => this.makeFlipper(f));

    this.ball = this.world.createBody({ type: "dynamic", bullet: true, position: V(mesa.inicio.x, mesa.inicio.y), linearDamping: TUNING.ballDamping });
    this.ball.createFixture({
      shape: new Circle(m(mesa.rBall)),
      density: 1.2,
      restitution: TUNING.ballRestitution,
      friction: TUNING.ballFriction,
      userData: { type: "ball" },
    });

    const other = (c) => {
      const a = c.getFixtureA().getUserData();
      const b = c.getFixtureB().getUserData();
      return a && a.type === "ball" ? b : b && b.type === "ball" ? a : null;
    };
    this.world.on("pre-solve", (c) => {
      const o = other(c);
      if (o && o.type === "door" && this.ball.getLinearVelocity().y < 0) c.setEnabled(false);
    });
    this.world.on("begin-contact", (c) => {
      const o = other(c);
      if (o) this.pending.push(o);
    });
  }

  addPoints(kind) {
    const p = POINTS[kind] ?? 0;
    if (p && !this.gameOver) this.score += p;
    return p;
  }

  newRun() {
    this.score = 0;
    this.lockLights = 0;
    this.curBall = 1;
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
        new Vec2(0, -m(f.rAxis)),
        new Vec2(dir * m(f.span), -m(f.rTip)),
        new Vec2(dir * m(f.span), m(f.rTip)),
        new Vec2(0, m(f.rAxis)),
      ]),
      ...opts,
    });
    body.createFixture({ shape: new Circle(m(f.rAxis)), ...opts });
    body.createFixture({ shape: new Circle(new Vec2(dir * m(f.span), 0), m(f.rTip)), ...opts });
    const lim = f.atRest;
    const joint = this.world.createJoint(
      new RevoluteJoint(
        { enableLimit: true, lowerAngle: -lim, upperAngle: lim, enableMotor: true, maxMotorTorque: TUNING.flipperTorque, motorSpeed: f.right ? -TUNING.flipperDown : TUNING.flipperDown },
        anchor,
        body,
        V(f.x, f.y)
      )
    );
    body.setAngle(f.right ? -lim : lim);
    return { def: f, body, joint, pressed: false, atRest: f.right ? -lim : lim };
  }

  setFlipper(i, pressed) {
    const fl = this.flippers[i];
    fl.pressed = pressed;
    if (fl.def.right) fl.joint.setMotorSpeed(pressed ? TUNING.flipperUp : -TUNING.flipperDown);
    else fl.joint.setMotorSpeed(pressed ? -TUNING.flipperUp : TUNING.flipperDown);
  }

  // power 0..1 when the launcher is released
  launch(power) {
    if (!this.inLane || this.modo !== "mesa" || this.gameOver) return;
    const p = this.ball.getPosition();
    if (p.x * PX < this.mesa.laneX || p.y * PX < this.mesa.alto * 0.8) return;
    const v = TUNING.launchMin + (TUNING.launchMax - TUNING.launchMin) * Math.max(0, Math.min(1, power));
    this.ball.setLinearVelocity(new Vec2(0, -m(v)));
    this.inLane = false;
    if (this.skillReady) {
      this.skillReady = false;
      const pct = Math.round(Math.max(0, Math.min(1, power)) * 100);
      if (pct >= Math.round(TUNING.skillMin * 100) && pct <= Math.round(TUNING.skillMax * 100)) {
        this.events.push({ kind: "skill", puntos: this.addPoints("skill"), x: p.x * PX, y: p.y * PX, z: 16 * TABLE_K });
      }
    }
  }

  resetBall() {
    for (const v of this.gates ?? []) {
      v.hitCount = 0;
      v.fixture.setSensor(false);
    }
    this.modo = "mesa";
    this.ball.setActive(true);
    this.ball.setTransform(V(this.mesa.inicio.x, this.mesa.inicio.y), 0);
    this.ball.setLinearVelocity(new Vec2(0, 0));
    this.ball.setAngularVelocity(0);
    this.inLane = true;
    this.skillReady = true;
  }

  halt(modo, x, y, t) {
    this.modo = modo;
    this.timer = t;
    this.timerTotal = t;
    this.hold = { x, y };
    this.ball.setActive(false);
    this.ball.setTransform(V(x, y), 0);
  }

  letGo(x, y, vx, vy) {
    this.modo = "mesa";
    this.cooldown = 0.4;
    this.ball.setActive(true);
    this.ball.setTransform(V(x, y), 0);
    this.ball.setLinearVelocity(V(vx, vy));
  }

  // the ball crosses a spinner: turns by its speed, points per turn, and it keeps spinnerFreno of its speed
  rotateSpinner(sp) {
    if (sp.hit > 0) return;
    sp.hit = 0.25;
    const v = this.ball.getLinearVelocity();
    const turns = Math.max(1, Math.min(12, Math.round((Math.hypot(v.x, v.y) * PX) / TUNING.spinnerTurn)));
    let puntos = 0;
    for (let i = 0; i < turns; i++) puntos += this.addPoints("spinner");
    if (sp.brake < 1) this.ball.setLinearVelocity(new Vec2(v.x * sp.brake, v.y * sp.brake));
    this.stats.spinners = (this.stats.spinners ?? 0) + 1;
    const p = this.ball.getPosition();
    this.events.push({ kind: "spinner", nombre: sp.nombre, turns, puntos, x: p.x * PX, y: p.y * PX, z: 12 * TABLE_K });
  }

  climbWire(nombre, speed) {
    this.wire = this.rails[nombre];
    this.wire.ride.start(speed);
    // a lift (Gemini balcony): a fast enough ball rides at a fixed speed up to hastaZ
    const lift = this.wire.def.elevator;
    if (lift) {
      this.wire.ride.motor = speed >= lift.min ? lift.v : 0;
      this.wire.ride.motorUntilZ = lift.untilZ;
    }
    this.modo = "wire";
    this.ball.setActive(false);
  }

  enterMouth(nombre) {
    const r = this.rails[nombre];
    const v = this.ball.getLinearVelocity();
    const { t } = r.path.at(0);
    const txy = Math.hypot(t[0], t[1]) || 1;
    const along = (v.x * PX * t[0] + v.y * PX * t[1]) / txy;
    this.stats[nombre + "Attempts"]++;
    // every ball that enters the mouth goes up the ramp: if it is slow, it climbs a bit and comes back on its own. Only
    // the one on its way out (coming back from the ramp) or going sideways is ignored
    if (along < 40) return;
    // the spinner at this mouth turns as the ball goes in; it waits out the ride so a ball that rolls back
    // down past it does not score it again
    for (const sp of this.spinners) {
      if (sp.wire !== nombre) continue;
      this.rotateSpinner(sp);
      sp.hit = TUNING.spinnerWait;
    }
    this.climbWire(nombre, along);
    this.events.push({ kind: "rail_in", wire: nombre, x: r.def.mouth.x, y: r.def.mouth.y, z: 14 * TABLE_K });
  }

  wireEnd(out) {
    const r = this.wire;
    if (out.where === "mouth" && r.def.mouth === undefined && !r.def.comeback) {
      // a rail without a mouth that ran out of speed (should not happen): pushes it on
      this.climbWire(r.nombre, 150);
      return;
    }
    if (out.where === "mouth" && r.def.comeback === "lock") {
      // a rail leaving the lock (3 or 4) that had no speed: back to the lock and out again
      this.stats.lockRetries = (this.stats.lockRetries ?? 0) + 1;
      this.halt("lock", out.x, out.y, TUNING.lockTime * 0.5);
      this.hold.z = r.path.at(0).p[2];
      return;
    }
    if (out.where === "mouth") {
      this.stats.comebacks++;
      this.events.push({ kind: "rail_back", wire: r.nombre });
      this.letGo(out.x, out.y, out.vx, out.vy);
      return;
    }
    this.stats[r.nombre]++;
    const endZ = r.path.at(r.path.length).p[2];
    if (r.def.fin === "diverter") {
      // manifold: switches the way down on each pass and the ball goes on without stopping
      const sig = r.def.next[this.diverter++ % r.def.next.length];
      this.events.push({ kind: "rail_out", wire: r.nombre, puntos: this.addPoints(r.def.prize ?? "ramp"), next: sig, x: out.x, y: out.y, z: endZ });
      this.climbWire(sig, Math.max(150, Math.hypot(out.vx, out.vy)));
      return;
    }
    if (r.def.fin === "kickout") {
      this.events.push({ kind: "rail_out", wire: r.nombre, puntos: this.addPoints("balcon"), x: out.x, y: out.y, z: endZ });
      this.enterKickout();
    } else if (r.def.fin === "lock") {
      const { prize, lights, bonus } = this.lockConf;
      if (lights) this.lockLights++;
      this.events.push({ kind: "lock", wire: r.nombre, puntos: this.addPoints(prize), lights: this.lockLights, x: out.x, y: out.y, z: endZ });
      if (lights && this.lockLights >= lights) {
        this.lockLights = 0;
        this.stats.symphonies++;
        this.events.push({ kind: "symphony", puntos: this.addPoints(bonus), x: out.x, y: out.y, z: endZ });
      }
      this.halt("lock", out.x, out.y, TUNING.lockTime);
      this.hold.z = endZ;
    } else {
      this.events.push({ kind: "rail_out", wire: r.nombre, puntos: this.addPoints(r.def.prize ?? "wireDescent"), x: out.x, y: out.y, z: endZ });
      this.letGo(out.x, out.y, out.vx, out.vy);
    }
  }

  // a bounce counts as a pass (bounces in a row of the same way down do not count twice)
  hitGate(v) {
    if (v.wait > 0 || v.hitCount >= GATE_PASSES) return;
    v.hitCount++;
    v.hit = 0.25;
    v.wait = 0.6;
    this.stats.gates = (this.stats.gates ?? 0) + 1;
    this.events.push({ kind: "gate", gate: v.nombre, remaining: GATE_PASSES - v.hitCount, x: (v.a[0] + v.b[0]) / 2, y: (v.a[1] + v.b[1]) / 2, z: 12 * TABLE_K });
    if (v.hitCount >= GATE_PASSES) v.fixture.setSensor(true); // it goes down: no longer collides
  }

  enterPortal(p) {
    this.stats[p.nombre]++;
    this.events.push({ kind: "portal", portal: p.nombre, x: p.x, y: p.y, z: 16 * TABLE_K });
    this.portal = p;
    this.halt("portal", p.x, p.y, p.wait);
  }

  enterKickout() {
    this.stats.kickouts++;
    this.events.push({ kind: "kickout", puntos: this.addPoints("kickout"), x: this.mesa.kickout.x, y: this.mesa.kickout.y, z: 16 * TABLE_K });
    this.halt("kickout", this.mesa.kickout.x, this.mesa.kickout.y, TUNING.kickoutTime);
  }

  step(dt) {
    this.cooldown = Math.max(0, this.cooldown - dt);
    this.flipperCooldown = Math.max(0, this.flipperCooldown - dt);
    for (const b of this.bumpers) b.hit = Math.max(0, b.hit - dt);
    for (const b of this.targets) b.hit = Math.max(0, b.hit - dt);
    for (const sp of this.spinners) sp.hit = Math.max(0, sp.hit - dt);
    for (const v of this.gates) {
      v.hit = Math.max(0, v.hit - dt);
      v.wait = Math.max(0, v.wait - dt);
    }

    if (this.modo === "wire") {
      const out = this.wire.ride.step(dt);
      if (out) this.wireEnd(out);
    } else if (this.modo === "lock" || this.modo === "kickout" || this.modo === "portal") {
      this.timer -= dt;
      if (this.timer <= 0) {
        if (this.modo === "portal") {
          this.climbWire(this.portal.wire, this.rails[this.portal.wire].def.motor ?? 300);
        } else if (this.modo === "lock") {
          // the lock alternates its exit rails (Gemini: r3 to the left inlane, then r4)
          const exits = this.lockConf.exits;
          const nombre = exits[this.lockIdx++ % exits.length];
          this.events.push({ kind: "lock_fire" });
          this.climbWire(nombre, 120);
        } else {
          const k = TUNING.kickoutSpeed;
          this.events.push({ kind: "kickout_fire" });
          this.letGo(this.mesa.kickout.x, this.mesa.kickout.y + this.mesa.rBall, -0.25 * k, 0.97 * k);
        }
      }
    } else {
      this.world.step(dt);
    }

    for (const ev of this.pending.splice(0)) {
      if (this.modo !== "mesa") break;
      if (ev.type === "bumper") this.kick(ev.ref.x, ev.ref.y, null, TUNING.bumperKick, ev.ref, "bumper");
      else if (ev.type === "sling") this.kickSling(ev.ref);
      else if (ev.type === "target") {
        ev.ref.hit = 0.25;
        this.stats.targets++;
        this.events.push({ kind: "target", ref: ev.ref, puntos: this.addPoints("target"), x: ev.ref.cx, y: ev.ref.cy, z: 14 * TABLE_K });
      } else if (ev.type === "mouth" && this.cooldown <= 0) this.enterMouth(ev.wire);
      else if (ev.type === "kickout" && this.cooldown <= 0) this.enterKickout();
      else if (ev.type === "portal" && this.cooldown <= 0) this.enterPortal(ev.ref);
      else if (ev.type === "gate") this.hitGate(ev.ref);
      else if (ev.type === "spinner") this.rotateSpinner(ev.ref);
      else if (ev.type === "flipper" && this.flipperCooldown <= 0) {
        const fl = this.flippers.find((f) => f.def.right === ev.right);
        if (fl && Math.abs(fl.body.getAngularVelocity()) > 5) {
          const bp = this.ball.getPosition();
          this.flipperCooldown = 0.08;
          this.events.push({ kind: "flipper", right: ev.right, x: bp.x * PX, y: bp.y * PX, z: 12 * TABLE_K });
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
      // a weak launch that comes back to the lane is ready to shoot again
      if (!this.inLane && x > this.mesa.laneX && y > this.mesa.alto * 0.8 && sp < 20) this.inLane = true;
      const overFlipper = this.mesa.flipperDefs.some((f) => Math.abs(y - f.y) < 60 && (f.right ? x < f.x + 20 && x > f.x - f.span - 20 : x > f.x - 20 && x < f.x + f.span + 20));
      if (sp < 15 && !this.inLane && !overFlipper) this.still += dt;
      else this.still = 0;
      if (this.still > TUNING.nudgeAfter) {
        this.still = 0;
        this.nudgeSeed = (this.nudgeSeed * 16807) % 2147483647;
        const whichSide = this.nudgeSeed % 2 ? 1 : -1;
        // diagonally up: gets the ball off a flat face facing gravity (above the
        // medals) and out of the dead-end pocket between the right hazards, the lane divider and the
        // chute roof (23 px wide, open only upward)
        this.ball.setLinearVelocity(V(whichSide * TUNING.nudgeSpeed * 0.55, -TUNING.nudgeSpeed));
        this.events.push({ kind: "nudge" });
      }
      if (y > this.mesa.alto + 20) {
        this.stats.drains++;
        if (this.curBall >= this.ballsPerRun) {
          // the game is over: the ball stays in the lane until another one starts
          this.gameOver = true;
          this.events.push({ kind: "game_over", score: this.score });
          this.resetBall();
          this.inLane = false;
        } else {
          this.curBall++;
          this.events.push({ kind: "drain", curBall: this.curBall, x, y: this.mesa.alto, z: 8 * TABLE_K });
          this.resetBall();
        }
      }
    }
  }

  kick(cx, cy, normal, force, ref, kind) {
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
    const [vx, vy] = kickApply(v.x * PX, v.y * PX, nx, ny, force);
    this.ball.setLinearVelocity(V(vx, vy));
    if (ref) ref.hit = 0.09;
    this.stats[kind + "s"]++;
    this.events.push({
      kind,
      puntos: this.addPoints(kind),
      x: kind === "bumper" ? cx : bp.x * PX,
      y: kind === "bumper" ? cy : bp.y * PX,
      z: (kind === "bumper" ? 18 : 12) * TABLE_K,
      nombre: ref?.nombre,
    });
  }

  // the slingshot only kicks if the ball hits its rubber side (the one facing the center)
  kickSling(s) {
    const bp = this.ball.getPosition();
    const [a] = s.edge;
    const whichSide = (bp.x * PX - a[0]) * s.normal[0] + (bp.y * PX - a[1]) * s.normal[1];
    if (whichSide > 0) this.kick(0, 0, s.normal, TUNING.slingKick, s, "sling");
  }

  // ball position for drawing: x, y, z (height) in physics px
  ballPos() {
    if (this.modo === "wire") {
      const p = this.wire.ride.position();
      return { x: p[0], y: p[1], z: p[2] };
    }
    if (this.modo === "lock" || this.modo === "kickout" || this.modo === "portal") return { x: this.hold.x, y: this.hold.y, z: this.hold.z ?? 0 };
    const p = this.ball.getPosition();
    return { x: p.x * PX, y: p.y * PX, z: 0 };
  }

  ballSpeed() {
    if (this.modo !== "mesa") return 0;
    const v = this.ball.getLinearVelocity();
    return Math.hypot(v.x, v.y) * PX;
  }

  // progress on the current rail (null if the ball is not on a rail)
  railProgress() {
    if (this.modo !== "wire" || !this.wire) return null;
    const len = this.wire.path.length || 1;
    const s = this.wire.ride.s;
    return {
      nombre: this.wire.nombre,
      s,
      length: len,
      progress: Math.max(0, Math.min(1, s / len)),
      v: this.wire.ride.v,
      climbFrac: this.wire.def.climbFrac ?? 0.5,
      alLock: Boolean(this.wire.def.alLock),
    };
  }
}
