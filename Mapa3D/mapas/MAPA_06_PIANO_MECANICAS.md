# Mapa 06: Gran Piano / Sala Sinfónica — Guía de Mecánicas, Física e Interacción

Documentación técnica de **`mapa_06_piano`** (100 % original, sin IP de terceros) para integrar física (`planck.js` / `mesaAGY.js` / cargador dedicado) e interacciones 3D a partir de **`mapa_06_piano.fbx`**, **`mapa_06_piano.glb`** y **`mapa_06_piano_fisica.json`**.

---

## 1. Archivos del bundle y compatibilidad

Generado desde [`generar_mapa_06_piano.py`](./generar_mapa_06_piano.py) + kit compartido [`piano_pro_kit.py`](./piano_pro_kit.py) (Blender `5.3.0`).

| Archivo | Propósito |
|---|---|
| `mapa_06_piano.fbx` | Modelo 3D principal (`739` mallas, `35` materiales Endesga 32, `2.41 MB`, `Y-up`, `-Z forward`, escala `1 px = 0.005 m`). Reimportación limpia verificada. |
| `mapa_06_piano.glb` | Mismo modelo optimizado (`1.73 MB`) para carga directa en Three.js (`GLTFLoader` + `scale.setScalar(200)` + `juntarFijas()`). |
| `mapa_06_piano_fisica.json` | Contrato de física (`48` piezas sólidas/blancos/bumpers), `9` curvas 3D (`4` rampas jugables + `4` wireforms de retorno + `1` VUK) y `5` `zonas_interactivas`. |
| `mapa_06_piano.blend` | Escena fuente editable en Blender organizada en 9 colecciones (`01` a `09`). Sincronizado con `mapa_06_piano_v1_sinfonico.*`. |

### Compatibilidad directa con `pindungeon-daily`

- **Encaje 1:1 con `fondo_arcade.glb`:** bounds exactos `(-1.067, -2.287, -0.200)` → `(1.158, 2.080, 0.613) m`.
- **Émbolo 3D (`plunger3d.js`):** incluye `Plunger_Plate`, `Plunger_Rod`, `Plunger_HandleKnob` y `Plunger_Spring` abiertos y visibles en `x = 380`.
- **20 LEDs de potencia (`ledsRiel.js`):** incluye `Cabinet_SideRail_R` oscuro en `x = 403..421, z = 48..52`.
- **Lectura automática (`mesaAGY.js`):** las **4 rampas pasivas** (`R1`..`R4`) tienen salidas separadas `>= 69 px` entre sí y se emparejan automáticamente sin ambigüedad con sus 4 *wireforms* de bajada sin requerir cargador nuevo.
- **Bolas de muestra:** ocultar `/^Pinball_/` al iniciar; leer inicio `(380, 688)` y radio `10.0` de `Pinball_LaunchLane`.
- **Destellos (`juegoGemini.js`):** conserva prefijos `Bumper_Treble/Alto/Bass_*`, `Hazard_L1..4_*`, `Hazard_R1..3_*`, `Chest_Center_1..2_*` y `Flipper_Left/Right_*` (ejes en `(119, 666)` y `(263, 666)`).

---

## 2. Arquitectura y flujo de la pista (Nivel Pinball Pro)

```mermaid
flowchart TD
    L["Carril Lanzador (380,688)"] --> ARCH["Arco Superior + Deflector Sup-Izq (UpperArch_BumperFeed)"]
    ARCH --> LANES["3 Carriles Musicales DO-MI-SOL (155, 191, 227)"]
    LANES --> BUMP["3 Pop Bumpers Martillo (156,120 / 226,114 / 190,180)"]
    BUMP --> PLAY["Tablero Principal / Flippers Marfil (119,666) & (263,666)"]

    PLAY -->|"Tiro Izq (86,304)"| R1["R1 Rampa Espiral Clave de Sol -> Balcon Conservatorio (Z=52)"]
    R1 --> W1["R1_LeftStaffWireform (por el muro izquierdo)"] --> PALCO

    PLAY -->|"Tiro Centro-Izq (160,286)"| R2["R2 Rampa Arpa Carmesi -> Palco del Gran Piano (Z=60)"]
    R2 --> W2["R2_ToPalcoWire (bajo el puente del organo, entra al domo y comparte el alambre de R1)"] --> PALCO["Palco lateral izquierdo, lock (36,318): 3,000 + 1 lampara; 3 lamparas = SYMPHONY 15,000"]

    PLAY -->|"Tiro Centro-Der (234,288)"| R3["R3 Rampa Puente Organ Loft (Z=66)"]
    R3 --> W3["R3_OrganLoftToRightWire (se une a R4) -> Inlane Der (307,536)"]
    PALCO --> WI["Palco_ToLeftInlane -> Inlane Izq (75,536)"]

    PLAY -->|"Tiro Der (294,348)"| R4["R4 Rampa Teclado Piano 3D 2 Octavas (Z=54)"]
    R4 --> W4["R4_RightKeyboardWireform -> Inlane Der (307,536)"]

    PLAY -->|"Spinner + Scoop (124,214)"| VUK["R5_ResonanceVUK_ToRightInlane (se une a R4 en el colector) -> Inlane Der (307,536)"]

    W3 --> PLAY
    WI --> PLAY
    W4 --> PLAY
    VUK --> PLAY
```

---

## 3. Curvas 3D (`curvas`) — 4 Rampas Jugables + 5 retornos (2 alambres visibles: R1 a la izquierda, R4 a la derecha)

| Curva | Tipo | Inicio → Fin `(x, y, z)` | Destino |
|---|---|---|---|
| `R1_TrebleSpiralRamp` | Rampa pasiva | `(86, 304, 2)` → `(72, 110, 52)` | Balcón Conservatorio + Domo Gramófono → `R1_LeftStaffWireform` |
| `R1_LeftStaffWireform` | Wireform retorno | `(60, 118, 51)` → `(75, 536, 11)` | Flanco izquierdo exterior → Inlane izquierdo |
| `R2_GrandHarpCenterRamp` | Rampa pasiva | `(160, 286, 2)` → `(290, 96, 60)` | Cruza bajo la tapa del Gran Piano → `R2_ToPalcoWire` |
| `R2_ToPalcoWire` | Wireform al palco | `(290, 96, 60)` → `(36, 318, 42)` | Baja bajo el puente del órgano (`z 42–52`, por detrás de R3 y de los bumpers), entra al domo y comparte el alambre de R1 hasta el lock |
| `R3_OrganLoftArchRamp` | Rampa aérea (Puente) | `(234, 288, 2)` → `(212, 66, 66)` | Puente elevado frente al órgano de 21 tubos (`Z = 66`) → `R3_OrganLoftToRightWire` |
| `R3_OrganLoftToRightWire` | Wireform retorno | `(222, 66, 66)` → `(307, 536, 11)` | Detrás de las teclas hasta el colector `(346, 152, 54)`; desde ahí comparte el trazo de `R4_RightKeyboardWireform` |
| `Palco_ToLeftInlane` | Salida del lock | `(36, 318, 42)` → `(75, 536, 11)` | El resto del alambre de R1, del palco al carril izquierdo |
| `R4_KeyboardFlankRamp` | Rampa-teclado 3D | `(294, 348, 2)` → `(338, 146, 54)` | Rampa emblemática de 2 octavas con teclas blancas/negras 3D → `R4_RightKeyboardWireform` |
| `R4_RightKeyboardWireform` | Wireform retorno | `(346, 152, 54)` → `(307, 536, 11)` | Flanco derecho exterior → Inlane derecho |
| `R5_ResonanceVUK_ToRightInlane` | Portal VUK | `(124, 214, 2)` → `(307, 536, 11)` | Cavidad de resonancia → Gran Piano → colector `(346, 152, 54)` → trazo de `R4` (sin alambre propio) |

---

## 4. Zonas interactivas (`zonas_interactivas`)

1. **`palco_lateral`** (`palco_lock`): el segundo piso, un palco de teatro en el muro izquierdo. R1 y R2 terminan en su lock `(36, 318, 42)`; cada llegada da 3,000 y prende una de las lámparas `Palco_Lamp_1..3_Dome`; la tercera da **SYMPHONY** (15,000). La bola baja al carril izquierdo por `Palco_ToLeftInlane` (500). Las lámparas se conservan entre bolas y se apagan al empezar otra partida.
2. **`grand_piano_symphony_lock`** (`piano_lid_lock`): R2 cruza bajo la tapa abierta del Gran Piano, que pulsa con acorde, y sigue por `R2_ToPalcoWire`.
3. **`organ_loft_skybridge`** (`skybridge_bonus`): cruzar `R3_OrganLoftArchRamp` frente al órgano de 21 tubos enciende las lámparas `OrganLoft_Lamp_176/215/254_Dome` y baja por `R3_OrganLoftToRightWire`.
3. **`keyboard_ramp_glissando`** (`glissando_ramp`): subir `R4_KeyboardFlankRamp` dispara glissando ascendente iluminando `R4_KeyboardFlankRamp_WhiteKey_0..12` y sumando multiplicador de octava.
4. **`conservatory_balcony_loop`** (`balcony_dome`): completar `R1_TrebleSpiralRamp` hacia el balcón elevado izquierdo (`TrebleDome_BaseRing`) activa modo Soloist.
5. **`resonance_scoop_vuk`** (`subway_vuk`): cavidad acústica detrás del spinner (`(124, 214)`, `r = 12.5`, `ResonanceScoop_GlowRing`) conectada a `R5_ResonanceVUK_ToRightInlane`.

---

## 5. Validación medida (`planck.js` + Three.js Endesga 32)

- **Sonda `planck.js` (`MesaGemini` + `leerMesaAGY`, `12,000 s` simulados):**
  - `131/131` lanzamientos llegan a la mesa (`100 %`).
  - **`0` atorones**, `130` drenajes naturales.
  - 4 Rampas activas: **`R1` `197/295`**, **`R2` `114/181`**, **`R3` `126/184`**, **`R4` `212/285`**.
  - Actividad: `595` bumpers, `2,090` slingshots, `1,299` blancos.
- **Sonda de lanzador (`0.0..1.0`, sin paletas `6 s`):** **`220/220` (`100 %`)** siguen en juego (`0` drenajes en todo el rango de fuerza).
- **Renderizado Endesga 32 (`PALETTE_SHADER`, `288×512` + `fondo_arcade.glb`):** `0` errores WebGL, las 4 rampas, 5 wireforms, balcones, plásticos en capas, domos flasher y arco de 8 notas se leen nítidos a resolución de juego.
- **Nota para integrar en `pindungeon-daily`:** copiar `mapa_06_piano_fisica.json` → `src/client/pinball/mesa_piano.json` y `mapa_06_piano.glb` → `public/assets/mapa_06_piano.glb`. Funciona de inmediato con `leerMesaAGY` (si se escribe un `mesaPiano.js` dedicado, omitir `Relleno_OutlaneDerecho` porque el outlane derecho ya mide `33.25 px` libres).

---

## Pulido del 6 de diciembre de 2026 (Claude)

- **Un alambre por lado:** `R2`, `R3` y el VUK regresan por el alambre de `R4` (los tramos comunes tienen los mismos puntos en el JSON); se quitó `R5_RightSubStackVisual`. Los rieles avanzan por gravedad (`rail.js`), por eso `R2` baja a la derecha y no da la vuelta por arriba.
- **Bumpers:** `Bumper_Treble (128, 121)`, `Bumper_Alto (198, 114)`, `Bumper_Bass (166, 182)`, fuera de la sombra de la rampa `R2` desde la cámara del juego.
- **Gran Piano:** la tapa (`GrandPiano_Lid_Panel` y `_GoldTrim`, mismos nombres) cubre solo la parte curva trasera (`y ≤ 70`), en caoba con borde dorado; se ven el arpa, las cuerdas y las teclas.
- **Blanco `Chest_Center_1`:** pasó de `y = 274` a `y = 250`; antes formaba con la tapa de la boca de `R4` una V de 17.5 px donde la bola (20 px) se quedaba quieta.
- **Decoración:** sin las columnas `SideBonus_L/R`; `ShotArrow_RightBank` es espejo de la izquierda en rosa; un color por rampa (R1 cian, R2 rojo, R3 magenta y rosa, R4 dorado con paredes de latón).
- **Revisión desde la cámara del juego:** `blender --background --factory-startup mapa_06_piano.blend --python revisar_vista_piano.py` (12 chequeos).

## Palco lateral (6 de diciembre de 2026, Claude)

Diseño: `docs/superpowers/specs/2026-12-06-palco-piano-design.md` (sección "Revisión: palco lateral izquierdo"); plan: `docs/superpowers/plans/2026-12-06-palco-piano.md`.

- **Primero se probó arriba**, sobre el Gran Piano; Aldo lo pidió en el costado para que la parte de arriba no quedara saturada.
- **Segundo piso:** palco de teatro en el muro izquierdo (`x 20–54`, `y 286–404`, piso a `z 37–40`): piso carmesí con borde dorado, parapeto con las 3 lámparas mirando a la mesa, postes dorados y telón carmesí con remate dorado atrás. Sin techo, para que se vea la bola en el lock.
- **Motor:** el lock de `fisicaGemini.js` es configurable por mesa con `mesa.lock` (`salidas`, `premio`, `luces`, `bono`); la cripta de Gemini usa los valores de siempre (`r3`, `r4`, `lock`).
- **Por qué el alambre de R2 va bajo el puente:** en `rail.js` cada px hacia el fondo de la mesa cuesta 980 y cada px de altura `0.3 × 8601`. Para rodear los bumpers por detrás, el alambre primero baja de `z 60` a `z 42.5` y luego sube un poco hacia el domo mientras gana `y`. `revisar_vista_piano.py` revisa que ningún punto quede por encima de su inicio en esa energía.
- **Revisión:** `revisar_vista_piano.py` da 17 de 17 (palco 0.80, lámparas 1.00, arpa 0.49, bumpers ≥ 0.94, teclas 0.71, alambres por zona, holgura con las rampas ≥ 16 px).
