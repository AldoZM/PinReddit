// TECH TEST (to be thrown away): flat physics with planck.js (Box2D, the same engine as PinDungeon) and the numbers
// of PinDungeon (src/tuning.lua, flipper.lua, bumper.lua, kick.lua). Nothing from the browser: it can run
// in Node to measure.
import { World, Vec2, Circle, Chain, Polygon, RevoluteJoint } from "planck";
import { WALLS, BUMPERS, FLIPPERS, BALL_START, RAIL, LANE_X } from "./table.js";
import { RailPath, RailRide } from "./rail.js";

export const PX = 32; // px per meter, like PinDungeon (love.physics.setMeter(32))
const m = (px) => px / PX;

export const TUNING = {
  gravity: 720,
  flipperTorque: 4200000 / (PX * PX),
  flipperUp: 22,
  flipperDown: 20,
  flipperDensity: 4.0,
  ballRestitution: 0.42,
  ballFriction: 0.04,
  ballDamping: 0.08,
  maxSpeed: 1800,
  bumperKick: 620,
  ballRadius: 12,
  bumperRadius: 26,
};
const LIMIT = (28 * Math.PI) / 180;
const WALL_BIT = 0x0002; // the flippers do not collide with the walls (the funnels touch their base)

// active kick from kick.lua: keeps almost all of the sideways speed and adds the kick along the normal
function kickApply(vx, vy, nx, ny, strength) {
  const vn = vx * nx + vy * ny;
  const tx = vx - vn * nx;
  const ty = vy - vn * ny;
  const out = Math.max(vn, 0) * 0.5 + strength;
  return [tx * 0.9 + nx * out, ty * 0.9 + ny * out];
}

export class Table {
  constructor() {
    this.world = new World({ gravity: new Vec2(0, m(TUNING.gravity)) });
    this.events = [];
    this.pending = [];
    this.rail = new RailPath(RAIL.points);
    this.ride = new RailRide(this.rail);
    this.onRail = false;
    this.railCooldown = 0;
    this.plunger = 0;
    this.inLane = true;
    this.stats = { railTries: 0, railRides: 0, railBacks: 0, bumperHits: 0, drains: 0 };

    const walls = this.world.createBody({ type: "static" });
    for (const line of WALLS) {
      walls.createFixture({
        shape: new Chain(line.map(([x, y]) => new Vec2(m(x), m(y))), false),
        restitution: 0.3,
        friction: 0.1,
        filterCategoryBits: WALL_BIT,
      });
    }

    this.bumpers = BUMPERS.map((b) => {
      const body = this.world.createBody({ type: "static", position: new Vec2(m(b.x), m(b.y)) });
      body.createFixture({ shape: new Circle(m(TUNING.bumperRadius)), restitution: 0.6, userData: { type: "bumper", ref: b } });
      b.hit = 0;
      return { def: b, body };
    });

    const mouth = this.world.createBody({ type: "static", position: new Vec2(m(RAIL.mouth.x), m(RAIL.mouth.y)) });
    mouth.createFixture({ shape: new Circle(m(RAIL.mouth.r)), isSensor: true, userData: { type: "rail_mouth" } });

    this.flippers = FLIPPERS.map((f) => this.makeFlipper(f));

    this.ball = this.world.createBody({
      type: "dynamic",
      bullet: true,
      position: new Vec2(m(BALL_START.x), m(BALL_START.y)),
      linearDamping: TUNING.ballDamping,
    });
    this.ball.createFixture({
      shape: new Circle(m(TUNING.ballRadius)),
      density: 1.2,
      restitution: TUNING.ballRestitution,
      friction: TUNING.ballFriction,
      userData: { type: "ball" },
    });

    this.world.on("begin-contact", (c) => {
      const a = c.getFixtureA().getUserData();
      const b = c.getFixtureB().getUserData();
      const other = a && a.type === "ball" ? b : b && b.type === "ball" ? a : null;
      if (!other) return;
      if (other.type === "bumper") this.pending.push({ kind: "bumper", ref: other.ref });
      if (other.type === "rail_mouth") this.pending.push({ kind: "mouth" });
    });
  }

  makeFlipper(f) {
    const dir = f.right ? -1 : 1;
    const anchor = this.world.createBody({ type: "static", position: new Vec2(m(f.x), m(f.y)) });
    const body = this.world.createBody({
      type: "dynamic",
      bullet: true,
      position: new Vec2(m(f.x), m(f.y)),
      gravityScale: 0,
      angularDamping: 26,
    });
    const len = m(76);
    const rb = m(11);
    const rt = m(6);
    body.createFixture({
      shape: new Polygon([new Vec2(0, -rb), new Vec2(dir * len, -rt), new Vec2(dir * len, rt), new Vec2(0, rb)]),
      density: TUNING.flipperDensity,
      restitution: 0.25,
      friction: 0.2,
      filterMaskBits: 0xffff & ~WALL_BIT,
    });
    body.createFixture({
      shape: new Circle(rb),
      density: TUNING.flipperDensity,
      restitution: 0.25,
      friction: 0.2,
      filterMaskBits: 0xffff & ~WALL_BIT,
    });
    const joint = this.world.createJoint(
      new RevoluteJoint(
        {
          enableLimit: true,
          lowerAngle: -LIMIT,
          upperAngle: LIMIT,
          enableMotor: true,
          maxMotorTorque: TUNING.flipperTorque,
          motorSpeed: f.right ? -TUNING.flipperDown : TUNING.flipperDown,
        },
        anchor,
        body,
        new Vec2(m(f.x), m(f.y))
      )
    );
    body.setAngle(f.right ? -LIMIT : LIMIT);
    return { def: f, body, joint, pressed: false };
  }

  setFlipper(i, pressed) {
    const fl = this.flippers[i];
    fl.pressed = pressed;
    const up = TUNING.flipperUp;
    const down = TUNING.flipperDown;
    if (fl.def.right) fl.joint.setMotorSpeed(pressed ? up : -down);
    else fl.joint.setMotorSpeed(pressed ? -up : down);
  }

  // power 0..1 when the launcher is released
  launch(power) {
    if (!this.inLane) return;
    const p = this.ball.getPosition();
    if (p.x * PX < LANE_X || p.y * PX < 780) return;
    const v = 1050 + 450 * Math.max(0, Math.min(1, power));
    this.ball.setLinearVelocity(new Vec2(0, -m(v)));
    this.inLane = false;
  }

  resetBall() {
    this.ball.setActive(true);
    this.onRail = false;
    this.ball.setTransform(new Vec2(m(BALL_START.x), m(BALL_START.y)), 0);
    this.ball.setLinearVelocity(new Vec2(0, 0));
    this.ball.setAngularVelocity(0);
    this.inLane = true;
  }

  enterRail() {
    const v = this.ball.getLinearVelocity();
    const { t } = this.rail.at(0);
    const txy = Math.hypot(t[0], t[1]) || 1;
    const along = (v.x * PX * t[0] + v.y * PX * t[1]) / txy;
    this.stats.railTries++;
    if (along < 300) return; // enters sideways or very slowly: goes past
    this.onRail = true;
    this.railCooldown = 0.4;
    this.ball.setActive(false);
    this.ride.start(along);
    this.events.push({ kind: "rail_in" });
  }

  leaveRail(out) {
    this.onRail = false;
    this.railCooldown = 0.4;
    this.ball.setActive(true);
    this.ball.setTransform(new Vec2(m(out.x), m(out.y)), 0);
    this.ball.setLinearVelocity(new Vec2(m(out.vx), m(out.vy)));
    if (out.where === "end") this.stats.railRides++;
    else this.stats.railBacks++;
    this.events.push({ kind: out.where === "end" ? "rail_out" : "rail_back" });
  }

  step(dt) {
    this.railCooldown = Math.max(0, this.railCooldown - dt);
    for (const b of this.bumpers) b.def.hit = Math.max(0, b.def.hit - dt);

    if (this.onRail) {
      const out = this.ride.step(dt);
      if (out) this.leaveRail(out);
    } else {
      this.world.step(dt);
    }

    for (const ev of this.pending.splice(0)) {
      if (ev.kind === "bumper" && !this.onRail) {
        const bp = this.ball.getPosition();
        const c = new Vec2(m(ev.ref.x), m(ev.ref.y));
        let nx = bp.x - c.x;
        let ny = bp.y - c.y;
        const d = Math.hypot(nx, ny) || 1;
        nx /= d;
        ny /= d;
        const v = this.ball.getLinearVelocity();
        const [vx, vy] = kickApply(v.x * PX, v.y * PX, nx, ny, TUNING.bumperKick);
        this.ball.setLinearVelocity(new Vec2(m(vx), m(vy)));
        ev.ref.hit = 0.09;
        this.stats.bumperHits++;
        this.events.push({ kind: "bumper" });
      }
      if (ev.kind === "mouth" && !this.onRail && this.railCooldown <= 0) this.enterRail();
    }

    if (!this.onRail) {
      const v = this.ball.getLinearVelocity();
      const sp = Math.hypot(v.x, v.y) * PX;
      if (sp > TUNING.maxSpeed) this.ball.setLinearVelocity(new Vec2((v.x * TUNING.maxSpeed) / sp, (v.y * TUNING.maxSpeed) / sp));
      const p = this.ball.getPosition();
      // a weak launch that comes back to the lane is ready to shoot again
      if (!this.inLane && p.x * PX > LANE_X && p.y * PX > 800 && sp < 20) this.inLane = true;
      if (p.y * PX > 920) {
        this.stats.drains++;
        this.events.push({ kind: "drain" });
        this.resetBall();
      }
    }
  }

  // ball position for drawing: x, y, z (height) in px
  ballPos() {
    if (this.onRail) {
      const p = this.ride.position();
      return { x: p[0], y: p[1], z: p[2] };
    }
    const p = this.ball.getPosition();
    return { x: p.x * PX, y: p.y * PX, z: 0 };
  }
}
