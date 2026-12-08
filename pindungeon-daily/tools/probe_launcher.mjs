// Launcher probe: for each power, where the ball goes without touching the flippers in the first seconds.
// Uso: node tools/probe_launcher.mjs [gemini|nocturna|ciberciudad|espacio|templo|piano]
import { readFileSync } from "fs";
import { GeminiTable, TUNING } from "../src/client/pinball/tablePhysics.js";
import { readNightCityTable } from "../src/client/pinball/nightCityTable.js";
import { readAgyTable } from "../src/client/pinball/agyTable.js";
import { readPianoTable } from "../src/client/pinball/pianoTable.js";

// reader of each table (gemini uses the default one)
const READERS = { nocturna: readNightCityTable, ciberciudad: readAgyTable, espacio: readAgyTable, templo: readAgyTable, piano: readPianoTable };

const MAP = process.argv[2] || "nocturna";
const payload = JSON.parse(readFileSync(new URL(`../src/client/pinball/table_${MAP}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;
for (let f = 0; f <= 1.0001; f += 0.1) {
  const res = { leftSide: 0, rightSide: 0, center: 0, follows: 0 };
  const v0 = [];
  for (let k = 0; k < 20; k++) {
    const t = new GeminiTable(payload, { balls: Infinity, read: READERS[MAP] });
    // a little variation: power +-2 %
    t.launch(Math.min(1, Math.max(0, f + (k - 10) * 0.002)));
    let last = null;
    let lost = null;
    for (let i = 0; i < 240 * 6 && !lost; i++) {
      const p = t.ballPos();
      if (p.y / 1.28 < 760 && t.modo === "mesa") last = p;
      t.step(DT);
      for (const e of t.events.splice(0)) if (e.kind === "drain") lost = last;
    }
    if (!lost) res.follows++;
    else {
      const x = lost.x / 1.28;
      res[x < 62 ? "leftSide" : x > 320 ? "rightSide" : "center"]++;
    }
  }
  console.log(`fuerza ${f.toFixed(1)} (${Math.round(TUNING.launchMin + (TUNING.launchMax - TUNING.launchMin) * f)} px/s): sigue en juego ${res.follows}/20, lost through the left outlane ${res.leftSide}, der ${res.rightSide}, center ${res.center}`);
}
