// Pieces removed from a table: they must not reach the physics (and game.js doesn't draw them).
// Uso: node tools/check_pieces.mjs
import assert from "node:assert/strict";
import { readFileSync } from "fs";
import { REMOVED, readTable } from "../src/client/pinball/geminiTable.js";

const payload = JSON.parse(readFileSync(new URL("../src/client/pinball/table_gemini.json", import.meta.url), "utf8"));
const mesa = readTable(payload);
const names = [...mesa.targets, ...mesa.solids].map((p) => p.nombre);

// the three gold medals above the left flipper are gone from the crypt table
for (const n of ["Medal_1_Base", "Medal_1_Crest", "Medal_2_Base", "Medal_3_Crest"]) assert.ok(REMOVED.test(n), n);
assert.equal(names.filter((n) => /^Medal_/.test(n)).length, 0, "medals still in the physics");
// nothing solid is left where they stood (x 116..204, y 551..569 in Gemini px; physics px = x 1.28)
const inGap = (x, y) => x > 116 * 1.28 && x < 204 * 1.28 && y > 551 * 1.28 && y < 569 * 1.28;
for (const p of mesa.pegs) assert.ok(!inGap(p.x, p.y), `post at (${p.x}, ${p.y})`);
// the other targets stay
assert.ok(names.includes("Hazard_L1"), "hazard targets should stay");
console.log("check_pieces: all good");
