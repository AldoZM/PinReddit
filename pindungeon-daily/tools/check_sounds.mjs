// The table tells the game when the lock and the kickout fire the ball, so their sounds land on the release.
// Uso: node tools/check_sounds.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { GeminiTable, TUNING } from "../src/client/pinball/tablePhysics.js";

const payload = JSON.parse(readFileSync(new URL("../src/client/pinball/table_gemini.json", import.meta.url), "utf8"));
const kinds = (t) => t.events.map((e) => e.kind);
const run = (t, s) => {
  for (let i = 0; i < Math.round(s * 240); i++) t.step(1 / 240);
};

// kickout: kickout as the ball drops in, kickout_fire once when it shoots out
{
  const t = new GeminiTable(payload, { balls: 3 });
  t.enterKickout();
  run(t, TUNING.kickoutTime - 0.05);
  assert.deepEqual(kinds(t).filter((k) => k.startsWith("kickout")), ["kickout"]);
  run(t, 0.1);
  assert.deepEqual(kinds(t).filter((k) => k === "kickout_fire"), ["kickout_fire"]);
}
// lock: lock_fire once when the held ball goes on to rail 3 or 4
{
  const t = new GeminiTable(payload, { balls: 3 });
  const p = t.ballPos();
  t.halt("lock", p.x, p.y, TUNING.lockTime);
  run(t, TUNING.lockTime - 0.05);
  assert.equal(kinds(t).filter((k) => k === "lock_fire").length, 0);
  run(t, 0.1);
  assert.deepEqual(kinds(t).filter((k) => k === "lock_fire"), ["lock_fire"]);
  assert.equal(t.modo, "wire");
}
console.log("check_sounds: all good");
