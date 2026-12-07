// Pruebas del Skill Shot en la fisica: soltar el lanzador dentro de la franja da puntos una vez por bola.
// Uso: node herramientas/prueba_skill.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini, PUNTOS, TUNING } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { G_PLANE } from "../src/client/pinball/rail.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

const LECTORES = { nocturna: leerMesaNocturna, gemini: undefined, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, piano: leerMesaPiano };
const leer = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${m}.json`, import.meta.url), "utf8"));
const nueva = (m = "nocturna") => new MesaGemini(leer(m), { bolas: 3, leer: LECTORES[m] });
const skills = (t) => t.events.filter((e) => e.kind === "skill");

assert.equal(TUNING.skillMin, 0.72);
assert.equal(TUNING.skillMax, 0.84);
assert.equal(PUNTOS.skill, 1500);

// dentro de la franja (bordes incluidos): +1500 y un evento
for (const f of [0.72, 0.78, 0.84]) {
  const t = nueva();
  t.launch(f);
  assert.equal(skills(t).length, 1, `fuerza ${f}`);
  assert.equal(skills(t)[0].puntos, 1500);
  assert.equal(t.score, 1500);
}
// fuera de la franja: nada
for (const f of [0, 0.5, 0.71, 0.85, 1]) {
  const t = nueva();
  t.launch(f);
  assert.equal(skills(t).length, 0, `fuerza ${f}`);
  assert.equal(t.score, 0);
}
// un solo intento por bola: si la bola regresa al carril (sigue en su lugar de salida), relanzar no cuenta
{
  const t = nueva();
  t.launch(0.5);
  t.inLane = true; // como fisicaGemini.js cuando un saque flojo regresa
  t.launch(0.78);
  assert.equal(t.score, 0);
  assert.equal(t.skillListo, false);
  // bola nueva: vuelve el intento
  t.resetBall();
  assert.equal(t.skillListo, true);
  t.launch(0.78);
  assert.equal(t.score, 1500);
}
// partida nueva tambien lo trae listo
{
  const t = nueva();
  t.launch(0.5);
  t.nuevaPartida();
  assert.equal(t.skillListo, true);
}
// con la fuerza de la franja la bola sale del carril y no regresa, en las 5 mesas
for (const m of Object.keys(LECTORES)) {
  for (const f of [0.72, 0.84]) {
    const t = nueva(m);
    t.launch(f);
    let salio = false;
    for (let i = 0; i < 240 * 3; i++) {
      t.step(1 / 240);
      // a ball lost at the idle flippers comes back as the next ball, not by rolling down the lane
      const perdida = t.events.some((e) => e.kind === "drain");
      t.events.length = 0;
      if (perdida) break;
      if (t.ballPos().x < t.mesa.carrilX) salio = true;
      assert.equal(t.inLane, false, `${m} ${f}: la bola regreso al carril`);
    }
    assert.ok(salio, `${m} ${f}: la bola no salio del carril`);
  }
}
// realistic plunger: speed grows with the pull (spring energy ~ pull^2, so speed ~ pull)
assert.equal(TUNING.launchMin, 0);
// heavier ball: real 6.5 degree slope (980 px/s^2); speeds scale with sqrt(g) so every path stays the same
const K = Math.sqrt(980 / 720);
assert.equal(TUNING.gravity, 980);
assert.equal(G_PLANE, 980);
assert.ok(Math.abs(TUNING.launchMax - 1800 * K) < 1e-9 && Math.abs(TUNING.maxSpeed - 1800 * K) < 1e-9);
assert.equal(TUNING.ballRestitution, 0.36);
// weak pulls don't make it out: the ball climbs part of the lane and rolls back, in the 5 tables
for (const m of Object.keys(LECTORES)) {
  for (const f of [0.05, 0.3, 0.5]) {
    const t = nueva(m);
    t.launch(f);
    let volvio = false;
    for (let i = 0; i < 240 * 4 && !volvio; i++) {
      t.step(1 / 240);
      t.events.length = 0;
      assert.ok(t.ballPos().x >= t.mesa.carrilX, `${m} ${f}: la bola salio del carril`);
      volvio = t.inLane;
    }
    assert.ok(volvio, `${m} ${f}: la bola no regreso al carril`);
  }
}
console.log("prueba_skill: todo bien");
