// Skill Shot tests on the physics: releasing the launcher inside the band scores once per ball.
// Uso: node tools/check_skill.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { GeminiTable, POINTS, TUNING } from "../src/client/pinball/tablePhysics.js";
import { readNightCityTable } from "../src/client/pinball/nightCityTable.js";
import { readAgyTable } from "../src/client/pinball/agyTable.js";
import { G_PLANE } from "../src/client/pinball/rail.js";
import { readPianoTable } from "../src/client/pinball/pianoTable.js";

const READERS = { nocturna: readNightCityTable, gemini: undefined, ciberciudad: readAgyTable, espacio: readAgyTable, templo: readAgyTable, piano: readPianoTable };
const read = (m) => JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${m}.json`, import.meta.url), "utf8"));
const fresh = (m = "nocturna") => new GeminiTable(read(m), { balls: 3, read: READERS[m] });
const skills = (t) => t.events.filter((e) => e.kind === "skill");

assert.equal(TUNING.skillMin, 0.72);
assert.equal(TUNING.skillMax, 0.84);
assert.equal(POINTS.skill, 1500);

// inside the band (edges included): +1500 and one event
for (const f of [0.72, 0.78, 0.84]) {
  const t = fresh();
  t.launch(f);
  assert.equal(skills(t).length, 1, `fuerza ${f}`);
  assert.equal(skills(t)[0].puntos, 1500);
  assert.equal(t.score, 1500);
}
// outside the band: nothing
for (const f of [0, 0.5, 0.71, 0.85, 1]) {
  const t = fresh();
  t.launch(f);
  assert.equal(skills(t).length, 0, `fuerza ${f}`);
  assert.equal(t.score, 0);
}
// one try per ball: if the ball comes back to the lane (still at its start spot), launching again does not count
{
  const t = fresh();
  t.launch(0.5);
  t.inLane = true; // like tablePhysics.js when a weak serve comes back
  t.launch(0.78);
  assert.equal(t.score, 0);
  assert.equal(t.skillReady, false);
  // new ball: the try comes back
  t.resetBall();
  assert.equal(t.skillReady, true);
  t.launch(0.78);
  assert.equal(t.score, 1500);
}
// a new game brings it ready too
{
  const t = fresh();
  t.launch(0.5);
  t.newRun();
  assert.equal(t.skillReady, true);
}
// with the band's power the ball leaves the lane and does not come back, on the 5 tables
for (const m of Object.keys(READERS)) {
  for (const f of [0.72, 0.84]) {
    const t = fresh(m);
    t.launch(f);
    let exited = false;
    for (let i = 0; i < 240 * 3; i++) {
      t.step(1 / 240);
      // a ball lost at the idle flippers comes back as the next ball, not by rolling down the lane
      const lost = t.events.some((e) => e.kind === "drain");
      t.events.length = 0;
      if (lost) break;
      if (t.ballPos().x < t.mesa.laneX) exited = true;
      assert.equal(t.inLane, false, `${m} ${f}: the ball came back to the lane`);
    }
    assert.ok(exited, `${m} ${f}: the ball did not leave the lane`);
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
for (const m of Object.keys(READERS)) {
  for (const f of [0.05, 0.3, 0.5]) {
    const t = fresh(m);
    t.launch(f);
    let returned = false;
    for (let i = 0; i < 240 * 4 && !returned; i++) {
      t.step(1 / 240);
      t.events.length = 0;
      assert.ok(t.ballPos().x >= t.mesa.laneX, `${m} ${f}: the ball left the lane`);
      returned = t.inLane;
    }
    assert.ok(returned, `${m} ${f}: the ball did not come back to the lane`);
  }
}
console.log("check_skill: all good");
