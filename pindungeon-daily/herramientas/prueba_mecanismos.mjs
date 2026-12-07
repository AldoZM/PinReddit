// Spinners (all tables) and the Gemini balcony lift.
// Uso: node herramientas/prueba_mecanismos.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini, PUNTOS, PX } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

const LECTORES = { gemini: undefined, nocturna: leerMesaNocturna, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, piano: leerMesaPiano };
const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;

// shoot the ball straight up (-y) through a spinner at `rapidez` game px/s; returns its events and speed after
function cruzar(t, sp, rapidez) {
  const Vec2 = t.ball.getPosition().constructor;
  t.resetBall();
  t.inLane = false;
  t.ball.setTransform(new Vec2(sp.x / PX, (sp.y + 30) / PX), 0);
  t.ball.setLinearVelocity(new Vec2(0, -rapidez / PX));
  t.events.length = 0;
  for (let i = 0; i < 240 && t.ballPos().y > sp.y - 24; i++) t.step(DT);
  return { ev: t.events.filter((e) => e.kind === "spinner"), v: t.ballSpeed() };
}

// 1) every table reads its spinners from the JSON
for (const [m, lector] of Object.entries(LECTORES)) {
  const datos = leer(m);
  const t = new MesaGemini(datos, { bolas: 3, leer: lector });
  const n = datos.piezas.filter((p) => p.tipo === "spinner").length;
  assert.equal(t.spinners?.length, n, `${m}: spinners`);
  for (const sp of t.spinners) assert.ok(Number.isFinite(sp.x) && Number.isFinite(sp.y), `${m} ${sp.nombre}`);
}

// 2) the night city orbit spinner spins, scores per turn and takes speed from the ball (once per pass)
{
  const t = new MesaGemini(leer("nocturna"), { bolas: 3, leer: leerMesaNocturna });
  const sp = t.spinners.find((s) => s.nombre === "Spinner_LeftOrbit");
  const { ev, v } = cruzar(t, sp, 1500);
  assert.equal(ev.length, 1, "one spinner event per pass");
  assert.ok(ev[0].vueltas >= 3, `turns ${ev[0].vueltas}`);
  assert.equal(ev[0].puntos, ev[0].vueltas * PUNTOS.spinner, "points per turn");
  assert.ok(Number.isFinite(ev[0].x) && Number.isFinite(ev[0].z), "event coordinates");
  assert.ok(v < 1500 * 0.8, `speed after the spinner ${v.toFixed(0)}`);
}

// 3) a spinner at a ramp mouth scores but does not brake (the ramp behind it needs the speed): a good shot
// into the crypt mouth spins it once, and the ball that rolls back down does not score it again
{
  const t = new MesaGemini(leer("gemini"), { bolas: 3 });
  const sp = t.spinners.find((s) => s.nombre === "Spinner_CryptRamp");
  assert.equal(sp.freno, 1, "ramp-mouth spinner does not brake");
  const bc = t.rieles.cripta.def.boca;
  const [a, b] = [t.rieles.cripta.path.at(0).p, t.rieles.cripta.path.at(30).p];
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const Vec2 = t.ball.getPosition().constructor;
  for (const [rapidez, completa] of [[1500, true], [300, false]]) {
    t.resetBall();
    t.inLane = false;
    t.ball.setTransform(new Vec2((bc.x - ((b[0] - a[0]) / d) * 30) / PX, (bc.y - ((b[1] - a[1]) / d) * 30) / PX), 0);
    t.ball.setLinearVelocity(new Vec2((((b[0] - a[0]) / d) * rapidez) / PX, (((b[1] - a[1]) / d) * rapidez) / PX));
    const ev = [];
    for (let i = 0; i < 240 * 4; i++) {
      t.step(DT);
      ev.push(...t.events.splice(0));
    }
    const kinds = ev.map((e) => e.kind);
    assert.ok(kinds.includes("rail_in"), `${rapidez}: entered the crypt ramp`);
    assert.equal(kinds.filter((k) => k === "spinner").length, 1, `${rapidez}: one spinner event (${kinds.join(",")})`);
    assert.equal(kinds.includes("rail_back"), !completa, `${rapidez}: ${completa ? "completes" : "rolls back"}`);
  }
}

// 4) Gemini balcony: a good shot rides the lift to the balcony and on to the kickout; a weak one rolls back
{
  const correr = (rapidez) => {
    const t = new MesaGemini(leer("gemini"), { bolas: 3 });
    t.inLane = false;
    t.subirRiel("balcon", rapidez);
    for (let i = 0; i < 240 * 10; i++) {
      t.step(DT);
      const e = t.events.find((e) => e.kind === "rail_back" || (e.kind === "rail_out" && e.riel === "balcon") || e.kind === "kickout");
      if (e) return e.kind;
    }
    return "nada";
  };
  // the mouth sits low by the inlane: any ball that goes in climbing (150 px/s along the ramp) rides the lift
  assert.notEqual(correr(150), "rail_back", "a 150 px/s shot completes the balcony");
  assert.notEqual(correr(900), "rail_back", "a 900 px/s shot completes the balcony");
  assert.equal(correr(80), "rail_back", "a ball that barely crawls in rolls back");
  // past the balcony the lift lets go for good: on the way down to the kickout the ball speeds up by itself
  {
    const t = new MesaGemini(leer("gemini"), { bolas: 3 });
    t.inLane = false;
    t.subirRiel("balcon", 150);
    const { ride, def } = t.riel;
    let arriba = false;
    let vMax = 0;
    for (let i = 0; i < 240 * 10 && t.modo === "riel"; i++) {
      t.step(DT);
      if (ride.path.at(ride.s).p[2] >= def.ascensor.hastaZ) arriba = true;
      if (arriba) vMax = Math.max(vMax, ride.v);
    }
    assert.ok(arriba, "the lift got the ball to the balcony");
    assert.ok(vMax > def.ascensor.v * 1.1, `free descent: top speed ${vMax.toFixed(0)} vs lift ${def.ascensor.v.toFixed(0)}`);
  }
}
console.log("prueba_mecanismos: todo bien");
