// Sonda del lanzador: para cada fuerza, a donde va la bola sin tocar las paletas en los primeros segundos.
// Uso: node herramientas/sonda_lanzador.mjs [gemini|nocturna|ciberciudad|espacio|templo|piano]
import { readFileSync } from "fs";
import { MesaGemini, TUNING } from "../src/client/pinball/fisicaGemini.js";
import { leerMesaNocturna } from "../src/client/pinball/mesaNocturna.js";
import { leerMesaAGY } from "../src/client/pinball/mesaAGY.js";
import { leerMesaPiano } from "../src/client/pinball/mesaPiano.js";

// reader of each table (gemini uses the default one)
const LECTORES = { nocturna: leerMesaNocturna, ciberciudad: leerMesaAGY, espacio: leerMesaAGY, templo: leerMesaAGY, piano: leerMesaPiano };

const MAPA = process.argv[2] || "nocturna";
const datos = JSON.parse(readFileSync(new URL(`../src/client/pinball/mesa_${MAPA}.json`, import.meta.url), "utf8"));
const DT = 1 / 240;
for (let f = 0; f <= 1.0001; f += 0.1) {
  const res = { izq: 0, der: 0, centro: 0, sigue: 0 };
  const v0 = [];
  for (let k = 0; k < 20; k++) {
    const t = new MesaGemini(datos, { bolas: Infinity, leer: LECTORES[MAPA] });
    // un poco de variacion: la fuerza +-2 %
    t.launch(Math.min(1, Math.max(0, f + (k - 10) * 0.002)));
    let ultimo = null;
    let perdida = null;
    for (let i = 0; i < 240 * 6 && !perdida; i++) {
      const p = t.ballPos();
      if (p.y / 1.28 < 760 && t.modo === "mesa") ultimo = p;
      t.step(DT);
      for (const e of t.events.splice(0)) if (e.kind === "drain") perdida = ultimo;
    }
    if (!perdida) res.sigue++;
    else {
      const x = perdida.x / 1.28;
      res[x < 62 ? "izq" : x > 320 ? "der" : "centro"]++;
    }
  }
  console.log(`fuerza ${f.toFixed(1)} (${Math.round(TUNING.launchMin + (TUNING.launchMax - TUNING.launchMin) * f)} px/s): sigue en juego ${res.sigue}/20, perdida por outlane izq ${res.izq}, der ${res.der}, centro ${res.centro}`);
}
