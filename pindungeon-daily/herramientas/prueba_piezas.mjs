// Pieces removed from a table: they must not reach the physics (and juegoGemini.js doesn't draw them).
// Uso: node herramientas/prueba_piezas.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { QUITADAS, leerMesa } from "../src/client/pinball/mesaGemini.js";

const datos = JSON.parse(readFileSync(new URL("../src/client/pinball/mesa_gemini.json", import.meta.url), "utf8"));
const mesa = leerMesa(datos);
const nombres = [...mesa.blancos, ...mesa.solidos].map((p) => p.nombre);

// the three gold medals above the left flipper are gone from the crypt table
for (const n of ["Medal_1_Base", "Medal_1_Crest", "Medal_2_Base", "Medal_3_Crest"]) assert.ok(QUITADAS.test(n), n);
assert.equal(nombres.filter((n) => /^Medal_/.test(n)).length, 0, "medals still in the physics");
// nothing solid is left where they stood (x 116..204, y 551..569 in Gemini px; physics px = x 1.28)
const enHueco = (x, y) => x > 116 * 1.28 && x < 204 * 1.28 && y > 551 * 1.28 && y < 569 * 1.28;
for (const p of mesa.postes) assert.ok(!enHueco(p.x, p.y), `post at (${p.x}, ${p.y})`);
// the other targets stay
assert.ok(nombres.includes("Hazard_L1"), "hazard targets should stay");
console.log("prueba_piezas: todo bien");
