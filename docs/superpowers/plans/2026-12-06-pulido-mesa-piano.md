# Pulido de la mesa GRAND PIANO — plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** que la mesa del piano se lea en el juego (un alambre por lado, bumpers visibles, piano reconocible, menos confeti, rampas con color propio) sin cambiar cómo se juega.

**Architecture:** todo el cambio visual y de rieles se hace en el generador de Blender `Mapa3D/mapas/generar_mapa_06_piano.py`, que exporta `.blend/.glb/.fbx/_fisica.json`. Un script de revisión nuevo comprueba, desde la cámara del juego, que nada tape bumpers, arpa y teclas y que haya un solo alambre por lado. El juego lee la mesa por datos (`mesaPiano.js`, `interaccionPiano.js`): basta copiar el `.glb` y el `.json` y volver a medir con las sondas.

**Tech Stack:** Blender 5.3.0 de Steam (bpy, sin ventana), Node 24 (sondas de física), Python + Playwright (capturas).

**Spec:** `docs/superpowers/specs/2026-12-06-pulido-mesa-piano-design.md`

## Global Constraints

- Blender: `"/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" --background --factory-startup --python <script>` (desde `Mapa3D/mapas`). El 4.5 de Program Files no sirve.
- **Regenerar y copiar al juego** (lo llaman varias tareas): correr `generar_mapa_06_piano.py`; luego `cp Mapa3D/mapas/mapa_06_piano.glb pindungeon-daily/public/assets/mapa_06_piano.glb` y `cp Mapa3D/mapas/mapa_06_piano_fisica.json pindungeon-daily/src/client/pinball/mesa_piano.json`. Borrar `mapa_06_piano.blend1` (no se sube).
- Coordenadas del tablero en px: `x` a la derecha (0..400), `y` hacia el jugador (0..760), `z` hacia arriba; `CX_PLAY = 191`. Blender: `p2b(x, y, z)`. Cámara del juego en px: `(200, 1240, z 980)` = Blender `(0, -4.3, 4.9)` (`CAM_BASE (0, 980, 860)` de `juegoGemini.js`, escala 200).
- No cambian: las curvas de subida `R1_TrebleSpiralRamp`, `R2_GrandHarpCenterRamp`, `R3_OrganLoftArchRamp` y `R4_KeyboardFlankRamp`; los nombres de curvas y de las zonas de `main()`; ni los nombres de malla animados: `R4_KeyboardFlankRamp_WhiteKey_0..12`, `CenterArt_InlaidKeys_W*/B*`, `GrandPiano_Lid_Panel`, `GrandPiano_Lid_GoldTrim`, `OrganLoft_Lamp_{176,215,254}_Dome`, `OctaveArc_Note_*_Glow`, `TrebleDome_BaseRing` y `ResonanceScoop_GlowRing`.
- Base de física (medida el 2026-12-06 con el JSON actual):
  - `sim_gemini.mjs 150 piano`: 0 atorones, r1 81, r2 46, r3 48, r4 85, vuk 62, bumpers 210 y 35 empujones en (330, 270), que ya estaban.
  - `sonda_lanzador.mjs piano`: 78 de 80 siguen en juego.
- Criterios de aceptación de física:
  - 0 atorones;
  - cada rampa y el VUK con al menos la mitad de la base;
  - bumpers ≥ 105;
  - sonda ≥ 76 de 80;
  - los empujones no pasan de 35 en un punto nuevo.
- Código en inglés y comentarios breves; textos para Aldo en español. Commits sin firma de IA.
- **Commits:** los pasos "commit" de cada tarea son puntos de control **sin commit**. El spec pide que Aldo apruebe las capturas antes, así que todo va en un solo commit al final, solo con los archivos de este plan (en el árbol hay archivos de Rubi sin subir que no se tocan).

## Review Focus

1. **Un riel unido que lleva la bola por una curva distinta de la que se ve.** Las curvas unidas (R2 con R1, y R3 y R5 con R4) deben compartir los **mismos puntos** en el tramo común, o la bola flota al lado del alambre. Prueba: la revisión compara los puntos compartidos (Task 1, chequeo `shared`).
2. **R2 por arriba choca con el puente del órgano, la rampa R3 o el domo del balcón.** Prueba: la revisión exige Z de R2 ≥ 74 mientras `y < 140` (Task 1, chequeo `r2_alto`).
3. **Los bumpers movidos dejan de recibir bola o quedan pegados a una pared y la atoran.** Prueba: la sonda (bumpers ≥ 105 y 0 atorones) en Task 3.
4. **La tapa del piano más chica deja la rampa R2 entrando a la vista sin techo, o la animación de la tapa sale rara.** Prueba: captura con la bola en R2 y la tapa animada (`__pianoSynth` y efecto de tapa) en Task 6.
5. **Se quitan mallas que `interaccionPiano.js` espera.** Prueba: la revisión lista los nombres animados y falla si falta uno (Task 1, chequeo `nombres`).

---

### Task 1: script de revisión de la vista del juego

**Files:**
- Create: `Mapa3D/mapas/revisar_vista_piano.py`

**Interfaces:**
- Produces: `blender --background mapa_06_piano.blend --python revisar_vista_piano.py`. Imprime una línea `CHECK <nombre> OK|FAIL <detalle>` por chequeo y `RESUMEN n_ok/n_total`; termina con código 1 si falla alguno. Chequeos:
  - `vista_<obj>`: fracción visible desde la cámara del juego, con un umbral para cada objeto.
  - `alambres_izq`, `alambres_der` y `alambres_centro`: prefijos de wireform visibles por zona.
  - `shared`: tramos comunes idénticos.
  - `r2_alto`.
  - `nombres`.
  - `sin_sidebonus`.

- [ ] **Step 1: escribir el script.**
  - **Visibilidad:** para cada objeto se toman puntos de muestra en la cara superior (el centro y 8 puntos al 60 % del radio en XY, más el borde superior del bbox). Desde cada punto, desplazado 1e-4 hacia la cámara, se lanza `scene.ray_cast(depsgraph, origen, dirección a la cámara)`. Es visible si no choca o si choca con el mismo objeto. Umbrales:
    - `Bumper_{Treble,Alto,Bass}_CapBase` ≥ 0.9;
    - `GrandPiano_GoldenHarp` ≥ 0.6;
    - `GrandPiano_Keys*` (todas juntas) ≥ 0.6.
  - **Alambres por zona:** para cada objeto cuyo nombre empiece con `R1_LeftStaffWireform`, `R2_CrossSymphonyWireform`, `R3_OrganLoftToRightWire`, `R4_RightKeyboardWireform` o `R5_`, se pasan sus vértices a px (inverso de `p2b`) y se reúnen los prefijos por zona:
    - izquierda: `x < 70` y `200 < y < 450`, debe haber exactamente 1 prefijo;
    - derecha: `x > 320` y `230 < y < 450`, exactamente 1 prefijo;
    - centro: `90 < x < 300` y `140 < y < 520`, 0 prefijos.
  - **`shared`:** lee `mapa_06_piano_fisica.json` junto al `.blend`. Los últimos `k` puntos de `R2_CrossSymphonyWireform` deben ser iguales a los últimos `k` de `R1_LeftStaffWireform`, con `k ≥ 3`, y lo mismo para `R3_OrganLoftToRightWire` y `R5_ResonanceVUK_ToRightInlane` contra `R4_RightKeyboardWireform`.
  - **`r2_alto`:** todo punto de `R2_CrossSymphonyWireform` con `y < 140` tiene `z ≥ 74`, salvo el primero (la salida de la tapa, z 60).
  - **`nombres`:** existen todas las mallas animadas de Global Constraints.
  - **`sin_sidebonus`:** no hay objetos `SideBonus_*`.

- [ ] **Step 2: correrlo sobre el `.blend` actual.** Debe fallar, porque eso es lo que se va a arreglar:
  - `vista_Bumper_Alto` o `vista_Bumper_Bass` en FAIL;
  - `alambres_centro` en FAIL (aparece R2);
  - `alambres_der` en FAIL (3 prefijos);
  - `shared`, `r2_alto` y `sin_sidebonus` en FAIL;
  - `nombres` en OK.

  Anotar las cifras en la bitácora de la tarea. Si un bumper ya pasa, bajar el umbral no vale: revisar que el muestreo apunte a la cara superior.

- [ ] **Step 3: commit** `Mapa06: script que revisa la vista del juego del piano`.

### Task 2: un alambre por lado

**Files:**
- Modify: `Mapa3D/mapas/generar_mapa_06_piano.py:438-482` (`build_4_ramps_and_5_wireforms`)

**Interfaces:**
- Consumes: `build_pro_wireform(b, name, ctrl_pts, rail_mat, guard_mat, hoop_mat, col, samples=8, hoop_step=7, stanchion_indices=None, record=True)` y `b.record_curve(name, pts)` de `piano_pro_kit.py` y `pinball_base.py`.
- Produces: las 9 curvas con sus mismos nombres; tramos comunes con puntos idénticos.

- [ ] **Step 1: R2.** Nueva ruta de `r2_wire`:
  - sale en (282, 104, 60), sube a Z ≥ 74 antes de `y < 140`, va a la izquierda junto al arco superior (y ≈ 90–100) pasando por encima de R3 y del domo (72, 110, tope z 62), y baja por la pared izquierda;
  - termina con los últimos puntos de `r1_wire` desde (36, 184, 43): `(36,184,43), (34,294,33), (34,412,24), (42,480,17.5), (66,512,13.5), (75,536,11)`;
  - antes de la unión, la Z de R2 baja con pendiente suave (sin escalones de más de 12 por punto de control);
  - el tramo propio de R2 se dibuja con `build_pro_wireform(..., record=False)` y la curva completa se guarda con `b.record_curve("R2_CrossSymphonyWireform", ...)`;
  - se quita el `r2_wire` diagonal.
- [ ] **Step 2: R3 y R5.**
  - `r3_wire` va del puente del órgano al colector `(336,134,60)` y desde `(346,152,54)` sigue con los puntos de `r4_wire`.
  - En `vuk_pts`, después de `(294,116,48)`, el VUK va a `(346,152,54)` y sigue con los puntos de `r4_wire`.
  - Solo `R4_RightKeyboardWireform` se dibuja completo. R3 dibuja su tramo propio hasta el colector con `record=False` y se graba completo con `record_curve`.
  - Se quita `R5_RightSubStackVisual`.
- [ ] **Step 3: regenerar** y correr `revisar_vista_piano.py`. Esperado: OK en `alambres_izq`, `alambres_der`, `alambres_centro`, `shared`, `r2_alto` y `nombres`.
- [ ] **Step 4: copiar al juego y medir.** Correr `node herramientas/sim_gemini.mjs 150 piano` y `node herramientas/sonda_lanzador.mjs piano`, y comparar con los criterios de Global Constraints. Si R2 o R3 se atoran en la unión, suavizar la Z o mover la unión un punto más abajo.
- [ ] **Step 5: commit** `Mapa06: un alambre por lado (R2 por arriba con R1, R3 y VUK con R4)`, incluyendo el generador, los artefactos `mapa_06_piano*` y las dos copias del juego.

### Task 3: bumpers a la vista

**Files:**
- Modify: `Mapa3D/mapas/generar_mapa_06_piano.py:376-383`

- [ ] **Step 1: mover el trío** `Bumper_Treble`, `Bumper_Alto` y `Bumper_Bass` a la zona libre de arriba al centro e izquierda. Reglas:
  - ≥ 68 px entre centros;
  - ≥ 34 px en planta de cualquier eje de rampa;
  - debajo de los carriles DO-MI-SOL (x 155–227, salida en y ≈ 72);
  - lejos del kickout (124, 214) y de los spinners (124, 246) y (198, 246), al menos radio + 14 px.

  Punto de partida: los mismos tres vértices de hoy desplazados hacia la izquierda y hacia arriba hasta pasar la revisión. Iterar con la revisión.
- [ ] **Step 2: regenerar y revisar.** Esperado: `vista_Bumper_*` ≥ 0.9 en los tres.
- [ ] **Step 3: copiar y medir con la sonda.** Bumpers ≥ 105 y 0 atorones, más los criterios de Global Constraints.
- [ ] **Step 4: commit** `Mapa06: bumpers fuera de la sombra de las rampas`.

### Task 4: Gran Piano reconocible

**Files:**
- Modify: `Mapa3D/mapas/generar_mapa_06_piano.py:303-339`

- [ ] **Step 1: tapa.**
  - `GrandPiano_Lid_Panel` y `GrandPiano_Lid_GoldTrim` cubren solo la parte curva trasera: los puntos de `body_pts` con `y ≤ 70`, como mucho el 40 % del área.
  - Va en material claro (`mahogany` o latón; nada de `cabinet_plum`), a Z ≥ 74 donde pasa sobre R2, inclinada como tapa abierta.
  - El poste (`GrandPiano_Lid_PropStick`) se mueve al borde de la tapa nueva y la nota flotante va encima.
  - Los nombres no cambian.
- [ ] **Step 2: regenerar y revisar.** Esperado: OK en `vista_GrandPiano_GoldenHarp` ≥ 0.6 y en `vista_GrandPiano_Keys` ≥ 0.6, y los demás chequeos siguen en OK.
- [ ] **Step 3: commit** `Mapa06: tapa del Gran Piano abierta y clara`.

### Task 5: luces, flecha y colores de rampas

**Files:**
- Modify: `Mapa3D/mapas/generar_mapa_06_piano.py:284-297` y `438-477`

- [ ] **Step 1: luces de abajo.** Quitar el bucle de `SideBonus_L/R`. Los rombos `Crescendo_Mult_*` y el arco `OctaveArc_*` se quedan.
- [ ] **Step 2: flecha derecha.** `ShotArrow_RightBank` va en `(2*CX_PLAY - 86, 456)` = `(296, 456)`, con tamaño `22.0, 8.0`, ángulo espejo de la izquierda (`180° - (-165°)` = `-15°`) y `glow_pink`.
- [ ] **Step 3: colores.** Las flechas `Trail_R1..R4` van de un solo color por rampa:
  - R1 `glow_cyan`;
  - R2 `glow_red`;
  - R3 `glow_pink`;
  - R4 `glow_gold`.

  Si la rampa R3 (`royal_purple`) se ve gris en la captura de la Task 6, aclarar su material o su riel de brillo.
- [ ] **Step 4: R4 como rampa principal.**
  - Las teclas blancas van en marfil brillante: si `ivory_key` ya es el más claro, se queda y se sube su brillo emisivo un poco.
  - Las paredes de R4 van en `brass_gold`.
  - En la boca, un arco de latón `R4_EntranceArch` con 3 focos (`add_flasher_dome`, `glow_gold`) que no invada la boca: altura ≥ 24 sobre el piso en el punto (294, 348).
- [ ] **Step 5: regenerar y revisar.** Esperado: `sin_sidebonus` en OK y los demás también.
- [ ] **Step 6: commit** `Mapa06: menos luces, flecha espejo y un color por rampa`.

### Task 6: integración, capturas y entrega a Aldo

**Files:**
- Modify: `pindungeon-daily/public/assets/mapa_06_piano.glb`, `pindungeon-daily/src/client/pinball/mesa_piano.json`, `pindungeon-daily/public/assets/mesas/piano.png`, `Mapa3D/BITACORA.md`, `Mapa3D/mapas/MAPA_06_PIANO_MECANICAS.md` y `BITACORA.md`.

- [ ] **Step 1: verificación completa.** Regenerar y copiar al juego. Esperado: todo en verde.
  - `npm run test:unit`, `npm run test:types`, `npm run lint`, `npm run test:fisica` y `npm run build`;
  - las dos sondas, contra los criterios de aceptación.
- [ ] **Step 2: capturas sin ventana.**
  - Vista de celular (390×844) y de computadora (1600×900), con 0 errores de página.
  - Una toma con la bola dentro de R2 y la tapa animada: se dispara con la física o con el efecto de tapa de `interaccionPiano.js`.
  - Comparar contra los puntos 1 a 8 del spec: imagen antes y después lado a lado, a x3.
- [ ] **Step 3: miniatura.**
  - Toma limpia con `game.html?mesa=piano&foto=1`;
  - `python herramientas/miniaturas.py` (revisar si pide las 6 tomas o acepta una);
  - reemplaza `public/assets/mesas/piano.png`.
- [ ] **Step 4: bitácoras.**
  - Sección "Sesión del 6 de diciembre: pulido de GRAND PIANO" en `BITACORA.md` y en `Mapa3D/BITACORA.md`.
  - Actualizar coordenadas y rieles en `MAPA_06_PIANO_MECANICAS.md`.
- [ ] **Step 5: enseñarle a Aldo** el antes y después (rutas de imágenes grandes, sin abrir ventanas) y las cifras de las sondas. El commit final y el push se hacen solo cuando él lo apruebe.
