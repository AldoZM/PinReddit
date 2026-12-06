// The table tells the game when the lock and the kickout fire the ball, so their sounds land on the release.
// Uso: node herramientas/prueba_sonidos.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { MesaGemini, TUNING } from "../src/client/pinball/fisicaGemini.js";

const datos = JSON.parse(readFileSync(new URL("../src/client/pinball/mesa_gemini.json", import.meta.url), "utf8"));
const kinds = (t) => t.events.map((e) => e.kind);
const correr = (t, s) => {
  for (let i = 0; i < Math.round(s * 240); i++) t.step(1 / 240);
};

// kickout: kickout as the ball drops in, kickout_fire once when it shoots out
{
  const t = new MesaGemini(datos, { bolas: 3 });
  t.entrarKickout();
  correr(t, TUNING.kickoutTime - 0.05);
  assert.deepEqual(kinds(t).filter((k) => k.startsWith("kickout")), ["kickout"]);
  correr(t, 0.1);
  assert.deepEqual(kinds(t).filter((k) => k === "kickout_fire"), ["kickout_fire"]);
}
// lock: lock_fire once when the held ball goes on to rail 3 or 4
{
  const t = new MesaGemini(datos, { bolas: 3 });
  const p = t.ballPos();
  t.detener("lock", p.x, p.y, TUNING.lockTime);
  correr(t, TUNING.lockTime - 0.05);
  assert.equal(kinds(t).filter((k) => k === "lock_fire").length, 0);
  correr(t, 0.1);
  assert.deepEqual(kinds(t).filter((k) => k === "lock_fire"), ["lock_fire"]);
  assert.equal(t.modo, "riel");
}
console.log("prueba_sonidos: todo bien");
