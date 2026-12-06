# Palco del Gran Piano Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the GRAND PIANO table a second floor: an elevated balcony ("palco") over the Grand Piano where R2 and R3 end in a lock, three lamps light one per visit, the third gives a SYMPHONY bonus, and the ball leaves by a left or right wire, alternating.

**Architecture:** The engine's crypt lock (`fisicaGemini.js`) becomes configurable per table through `mesa.lock` (exit rails, prize, lamp count, bonus); Gemini keeps its defaults. The Blender generator draws the balcony and records the new curves; `mesaPiano.js` builds the lock rails from them. Music (`pianoReglas.ts`), on-screen notices (`juegoGemini.js`), sound cues (`sfx.ts`) and lamp animation (`interaccionPiano.js`) react to the new `lock` / `sinfonia` events.

**Tech Stack:** Blender 5 bpy (generator), planck.js + custom rail physics, three.js, TypeScript rules tested with `node --test`, Node `.mjs` physics probes.

**Spec:** `docs/superpowers/specs/2026-12-06-palco-piano-design.md`

## Global Constraints

- Points: `PUNTOS.palco = 3000` per arrival, `PUNTOS.sinfonia = 15000` on the third lamp; lock exits give `rielBajada` (500).
- Lamps persist across balls; only `nuevaPartida()` resets them.
- On-screen text in English: `BALCONY 1/3`, `BALCONY 2/3`, `SYMPHONY!` (the dot-matrix font has `/`).
- Gemini crypt unchanged: exits `r3` first then `r4`, prize `lock` (2500), no lamps, title `CRYPT LOCK`.
- Lock point ≈ end of R2 (290, 96, z 60) area, on the balcony; R2 must not climb higher than today's z 60 + 2.
- Every lock exit rail descends monotonically (z never rises) and carries `regreso: "lock"`.
- Fallback if the left exit cannot be routed clean: `mesa.lock.salidas = ["palcoDer"]` only; record a ruling and tell Aldo.
- Regenerate: `cd Mapa3D/mapas && blender --background --factory-startup --python generar_mapa_06_piano.py`, then copy `mapa_06_piano.glb` → `pindungeon-daily/public/assets/` and `mapa_06_piano_fisica.json` → `pindungeon-daily/src/client/pinball/mesa_piano.json` (scratchpad `regen.sh` does this and runs the review).
- Acceptance (from the spec): `sim_gemini.mjs 150 piano` 0 atorones, ≥ 60 lock arrivals, ≥ 1 SYMPHONY, both exits used, r1/r4/vuk ≥ half of base (117/124/53); `sonda_lanzador.mjs piano` ≥ 214/220; review script all green; `npm run test:unit`, `test:types`, `lint`, `test:fisica`, `build` green.
- Commits: no commits during execution (the morning's polish is also uncommitted). Aldo sees the captures and picks A or B; the commit happens only with his approval, without AI attribution lines.
- Code in English with brief comments; docs and bitácoras in Spanish.

## Review Focus

1. A lock exit with too little slope makes the ball bounce lock → exit → lock forever: the sim must report finite lock exits per arrival and no stuck time in `lock` mode.
2. Gemini's crypt must behave exactly as before (exit order r3, r4; 2500; no `sinfonia` events, no `luces` field effects).
3. A ball drained or a game restarted while lamps are lit: `nuevaPartida()` clears lamps and the 3D lamps go dark; `resetBall()` keeps them.
4. Music: a balcony arrival plays one chord and advances the octave arc once (no double chord from an R2 `lidPeak` plus the `lock` event).
5. The new balcony and left exit must not bring back the clutter removed this morning: bumpers ≥ 0.9 visible, keys ≥ 0.6, no wire in the center zone.

---

### Task 1: Configurable lock with lamps in the engine

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/fisicaGemini.js` (PUNTOS; constructor near `this.siguienteRiel`; `finDeRiel` lock branch; `step` lock branch; `nuevaPartida`)
- Create: `pindungeon-daily/herramientas/prueba_palco.mjs`
- Modify: `pindungeon-daily/package.json` (`test:fisica` runs `prueba_palco.mjs`)

**Interfaces:**
- Produces: `mesa.lock = { salidas: string[], premio?: string, luces?: number, bono?: string }` read by the engine (default `{ salidas: ["r3", "r4"], premio: "lock" }`); event `{ kind: "lock", riel, puntos, luces, x, y, z }` (`luces` = lamps lit after this arrival, 0 when the table has none); event `{ kind: "sinfonia", puntos, x, y, z }`; `table.lucesLock` (number); `table.stats.sinfonias`.

- [ ] **Step 1: Write the failing test** `herramientas/prueba_palco.mjs`, part A (engine only, uses the Gemini table):
  - Gemini default: drive `t.riel = t.rieles.cripta; t.finDeRiel({ where: "end", x, y, vx: 0, vy: 0 })` → event `lock` with `puntos === 2500`; run `t.step(1/240)` until `modo === "riel"` → `t.riel.nombre === "r3"`; second arrival → `"r4"`; no `sinfonia` event after 3 arrivals.
  - Configured: a reader wrapper adds `mesa.lock = { salidas: ["r4", "r3"], premio: "palco", luces: 3, bono: "sinfonia" }` to Gemini's mesa → arrivals give `puntos === 3000` with `luces` 1, 2; the 3rd emits `sinfonia` with `puntos === 15000` and `lucesLock` back to 0; first exit `r4`.
  - `resetBall()` keeps `lucesLock`; `nuevaPartida()` sets it to 0.
- [ ] **Step 2: Run it** — `node herramientas/prueba_palco.mjs` → Expected: FAIL (`puntos` 2500 instead of 3000 / first exit r3).
- [ ] **Step 3: Implement** in `fisicaGemini.js`: add `palco: 3000, sinfonia: 15000` to `PUNTOS`; `this.lockConf = { salidas: ["r3","r4"], premio: "lock", ...mesa.lock }`, `this.lockIdx = 0`, `this.lucesLock = 0`, `stats.sinfonias = 0`; lock branch sums `lockConf.premio`, counts lamps when `lockConf.luces`, emits `sinfonia` and resets on the last; `step` fires `lockConf.salidas[this.lockIdx++ % n]`; `nuevaPartida` zeroes `lucesLock`. Remove `siguienteRiel`.
- [ ] **Step 4: Run** `node herramientas/prueba_palco.mjs && npm run test:fisica` → Expected: `prueba_palco: todo bien` and all four existing probes pass.
- [ ] **Step 5: Checkpoint** (no commit): add `prueba_palco.mjs` to `test:fisica`.

### Task 2: Balcony geometry and curves in the generator

**Files:**
- Modify: `Mapa3D/mapas/generar_mapa_06_piano.py` (R2/R3 wires ~455-480, piano body ~300-340, `zonas_interactivas` ~537)
- Modify: `Mapa3D/mapas/revisar_vista_piano.py`

**Interfaces:**
- Produces in `mapa_06_piano_fisica.json`: curves `R3_OrganLoftToPalcoWire` (R3 ramp end → lock), `Palco_ToRightInlane` (lock → shares R4's tail), `Palco_ToLeftInlane` (lock → shares R1's tail); zone `{"id": "grand_piano_palco", "tipo": "palco_lock", "entrada": {"x","y","z","r"}}` (the lock point); curves `R2_CrossSymphonyWireform` and `R3_OrganLoftToRightWire` removed. Meshes `Palco_Deck`, `Palco_Balustrade*`, `Palco_Lamp_1..3_Dome` (animated, keep names).

- [ ] **Step 1: Write the failing checks** in `revisar_vista_piano.py`:
  - `vista_Palco_Deck` ≥ 0.6 and each `Palco_Lamp_{1,2,3}_Dome` ≥ 0.8 (framing prefix `Palco_`);
  - `palco_salidas`: every point of `Palco_ToRightInlane` / `Palco_ToLeftInlane` has z ≤ the previous one + 0.01;
  - `palco_holgura`: sampled every 4 px, no exit or `R3_OrganLoftToPalcoWire` point is within 16 px (3D) of an R1–R4 ramp-climb curve point, except within 20 px of the lock and of each curve's own start;
  - `shared` pairs become `Palco_ToRightInlane~R4_RightKeyboardWireform`, `Palco_ToLeftInlane~R1_LeftStaffWireform`, `R5~R4` (≥ 3);
  - replace the harp check and `r2_derecha`; add `Palco_Lamp_*` to `ANIMATED`.
- [ ] **Step 2: Run** the review on the current `.blend` → Expected: FAIL on the new checks (objects/curves missing).
- [ ] **Step 3: Implement** in the generator: balcony platform over the piano (covers harp and strings, reaches under the lid; top below the lock z), gold balustrade, 3 lamp domes on its front edge, lock point; R3 wire from (222, 66, 66) descending to the lock; right exit reusing this morning's R2 own route into R4's tail; left exit descending behind the organ bridge (y < 52) and joining R1's wire. Draw shared tails once (`record=False` pattern from the polish). Update the zone and its `descripcion`.
- [ ] **Step 4: Run** `regen.sh` → Expected: `SUCCESS`, `RESUMEN n/n` all OK. If the left exit cannot pass `palco_holgura` or the center-zone check, apply the fallback (Global Constraints) and ledger it.
- [ ] **Step 5: Checkpoint** (no commit).

### Task 3: Piano table reads the balcony

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/mesaPiano.js` (`RAMPAS_PIANO`, rail loop, after the VUK)
- Modify: `pindungeon-daily/herramientas/prueba_palco.mjs` (part B)
- Modify: `pindungeon-daily/herramientas/sim_gemini.mjs` (print `lock: <stats of lock-feeding rails>, salidas: <palcoDer palcoIzq>, sinfonias: <n>`)

**Interfaces:**
- Consumes: Task 1 `mesa.lock`; Task 2 curves and zone.
- Produces: rails `r2` (R2 ramp + lock point, `fin: "lock"`), `r3` (R3 ramp + `R3_OrganLoftToPalcoWire`, `fin: "lock"`), `palcoDer` / `palcoIzq` (`fin: "mesa"`, `regreso: "lock"`, `zCost: 0.3`, no `boca`), `mesa.lock = { salidas: ["palcoDer","palcoIzq"], premio: "palco", luces: 3, bono: "sinfonia" }`; lock rails carry `alLock: true` in their def.

- [ ] **Step 1: Write the failing test** (part B of `prueba_palco.mjs`, real `mesa_piano.json`): `rieles.r2.def.fin === "lock"`, `rieles.r3.def.fin === "lock"`, `palcoDer`/`palcoIzq` exist with `regreso === "lock"`; ride r2 from its mouth with speed 1300 for up to 6 s of `step` → a `lock` event with `riel: "r2"`, `puntos: 3000`; keep stepping → the ball leaves on `palcoDer` and ends in `modo === "mesa"`.
- [ ] **Step 2: Run** → Expected: FAIL (`fin` is `"mesa"`).
- [ ] **Step 3: Implement** in `mesaPiano.js`: R2/R3 get `fin: "lock"`, `alLock: true` and no `bajada`; build the exits and `mesa.lock` from the curves and zone; R1/R4 unchanged.
- [ ] **Step 4: Run** `node herramientas/prueba_palco.mjs && npm run test:fisica && node herramientas/sim_gemini.mjs 150 piano && node herramientas/sonda_lanzador.mjs piano` → Expected: tests pass; sim meets the acceptance numbers in Global Constraints; sonda ≥ 214/220.
- [ ] **Step 5: Checkpoint** (no commit).

### Task 4: Music follows the balcony

**Files:**
- Modify: `pindungeon-daily/src/client/audio/pianoReglas.ts` (`RailProgressInput`, `stepPianoRail`, `pianoForEvent`, `PianoState`)
- Modify: `pindungeon-daily/src/client/audio/pianoReglas.test.ts`
- Modify: `pindungeon-daily/src/client/pinball/fisicaGemini.js` (`railProgress()` returns `alLock: Boolean(def.alLock)`)

**Interfaces:**
- Consumes: event `lock` with `riel`; rails `palcoDer`/`palcoIzq`; `alLock` flag.
- Produces: `RailProgressInput.alLock?: boolean`; `PianoState.lockFrom: string | null`.

- [ ] **Step 1: Write the failing tests:**
  - `lock event plays one chord and advances the octave` — `pianoForEvent(s, { kind: "lock", riel: "r2" })` → `triggers.length === 1`, `octaveStep === previous + 1`.
  - `r2 into the lock is climb only` — `stepPianoRail` on `{ nombre: "r2", progress: 0.95, v: 300, subidaFrac: 0.85, alLock: true }` → `lidPeak === false` and the trigger style is `harp`.
  - `balcony exit plays the descent of the rail that came in` — after a `lock` from `r3`, `stepPianoRail({ nombre: "palcoIzq", progress: 0.05, ... })` → `melodyTitle` is one of R3's rotation titles; after a `lock` from `r2` → one of R2's.
- [ ] **Step 2: Run** `npm run test:unit` → Expected: the 3 new tests FAIL.
- [ ] **Step 3: Implement:** `lock` case = chord + `advanceOctave` + `state.lockFrom = ev.riel`; `alLock` rails use split 1; `palco*` rails run the descent branch of `state.lockFrom` with split 0.
- [ ] **Step 4: Run** `npm run test:unit && npm run test:types` → Expected: all pass.
- [ ] **Step 5: Checkpoint** (no commit).

### Task 5: Notices, sound and lamps in the game

**Files:**
- Modify: `pindungeon-daily/src/client/pinball/juegoGemini.js` (`case "lock"`, new `case "sinfonia"`, restart path that calls `nuevaPartida`)
- Modify: `pindungeon-daily/src/client/pinball/sfx.ts`, `sfx.test.ts`
- Modify: `pindungeon-daily/src/client/pinball/interaccionPiano.js` (`setLamparasPalco(n)`)

**Interfaces:**
- Consumes: Task 1 events; Task 2 meshes `Palco_Lamp_1..3_Dome`.
- Produces: `pianoVisual.setLamparasPalco(n: number)`.

- [ ] **Step 1: Write the failing test** in `sfx.test.ts`: `eventCues({ kind: "sinfonia" })` contains `lock_in` and `knocker`.
- [ ] **Step 2: Run** `npm run test:unit` → Expected: FAIL (no cue).
- [ ] **Step 3: Implement:** `sinfonia` cue; `case "lock"` shows `CRYPT LOCK` only off the piano, and on the piano `nivel("mediano", { titulo: "BALCONY " + luces + "/3", sub: mas(puntos) })`, `pianoVisual.pulsarTapa()`, `setLamparasPalco(luces)`; `case "sinfonia"`: `nivel("grande", { titulo: "SYMPHONY!", puntos, dibujo: "estrella" })`, sparks and ring, then `setLamparasPalco(0)`; restart path calls `setLamparasPalco(0)`. Lamps glow gold when lit (same emissive approach as the organ lamps).
- [ ] **Step 4: Run** `npm run test:unit && npm run test:types && npm run lint && npm run test:fisica && npm run build` → Expected: all pass.
- [ ] **Step 5: Checkpoint** (no commit).

### Task 6: Integration and delivery

**Files:**
- Modify: `Mapa3D/mapas/MAPA_06_PIANO_MECANICAS.md`, `BITACORA.md`, `Mapa3D/BITACORA.md`
- Modify: `pindungeon-daily/public/assets/mesas/piano.png` (thumbnail)

- [ ] **Step 1:** Full suite + sim + sonda + review (commands in Global Constraints) → Expected: all acceptance numbers met; ledger the numbers.
- [ ] **Step 2:** Captures (scratchpad `captura_piano.py`): mobile and wide, 0 page errors; plus one forced capture with the ball in the lock and 2 lamps lit (drive the table through `window.__mesa` or a query flag); thumbnail via `foto_piano.py`.
- [ ] **Step 3:** Docs: mechanics diagram and curve table in `MAPA_06_PIANO_MECANICAS.md`; a "Palco del Gran Piano" section in both bitácoras.
- [ ] **Step 4:** Final whole-branch review by a fresh reviewer (most capable model) with the spec, this plan, the Review Focus and the ledger rulings; fix Critical/Important with a failing test first.
- [ ] **Step 5:** Show Aldo the before/after and the balcony capture (send files, open no windows) with the numbers and rulings; he picks A or B. Commit only with his approval.

---

## Revision: side balcony (spec section "Revisión: palco lateral izquierdo")

Tasks 1, 4 and 5 stand (engine, music, notices). These replace Tasks 2–3 and re-run Task 6.

### Task 7: Move the balcony to the left wall

**Files:** `Mapa3D/mapas/generar_mapa_06_piano.py`, `Mapa3D/mapas/revisar_vista_piano.py`, `pindungeon-daily/src/client/pinball/mesaPiano.js`, `pindungeon-daily/herramientas/prueba_palco.mjs`.

**Interfaces:**
- Curves: `R1_LeftStaffWireform` (dome → lock `(36, 318, 42)`), `R2_ToPalcoWire` (piano `(290, 96, 60)` → under the organ bridge → dome → R1's wire → lock), `Palco_ToLeftInlane` (lock → left inlane), `R3_OrganLoftToRightWire` (R3 → manifold → R4's tail). Removed: `R3_OrganLoftToPalcoWire`, `Palco_ToRightInlane`.
- Rails: `r1` and `r2` `fin: "lock"`, `alLock`; `r3` back to `fin: "mesa"`, `premio: "pianoR3"`; `palcoIzq` the only exit; `mesa.lock.salidas = ["palcoIzq"]`.
- Meshes: `Palco_Deck`, `Palco_Parapet`, `Palco_Lamp_1..3_Dome`, `Palco_Curtain*`, `Palco_Post*` on the left wall; the piano-top balcony meshes are gone.

- [ ] **Step 1: Failing checks/tests.** Review: `alambres_*` zones as before; `shared` pairs `R2_ToPalcoWire~R1_LeftStaffWireform`, `R3_OrganLoftToRightWire~R4_RightKeyboardWireform`, `R5~R4`; `palco_salidas` over `R1_LeftStaffWireform`, `R2_ToPalcoWire`, `Palco_ToLeftInlane`; harp ≥ 0.45 back; Palco_Deck ≥ 0.6, lamps ≥ 0.8. `prueba_palco.mjs` part C: `r1`/`r2` end in the lock, `r3` ends on the table, exits `["palcoIzq"]`, three rides r1, r2, r1 each leave by `palcoIzq` and give one SYMPHONY. Run both → FAIL.
- [ ] **Step 2: Implement** generator (side box, wires, zones; remove the piano-top palco) and `mesaPiano.js`.
- [ ] **Step 3: Run** `regen.sh`, `prueba_palco.mjs`, `test:fisica`, sim 150 piano, sonda → acceptance in the spec revision.
- [ ] **Step 4:** Re-run Task 6 steps 1–5 (captures, thumbnail, docs, final review, show Aldo).
