# Mapa 05: Metrópolis Nocturna — Guía de Mecánicas, Física e Interacción

Documentación técnica del mapa **`mapa_05_nocturna`** para integrar física (`planck.js` / Box2D / Unity / Godot) e interacciones 3D a partir del modelo **`mapa_05_nocturna.fbx`** y su contrato de datos **`mapa_05_nocturna_fisica.json`**.

---

## 1. Archivos del bundle y sistema de coordenadas

Todos los archivos se generan desde una sola fuente: [`generar_mapa_05_nocturna.py`](./generar_mapa_05_nocturna.py) (Blender 5.3.0).

| Archivo | Propósito |
|---|---|
| `mapa_05_nocturna.fbx` | Modelo 3D principal (`3.15 MB`, `1078` mallas, `49` materiales, ejes `Y-up`, `-Z forward`, escala real en metros). |
| `mapa_05_nocturna_fisica.json` | Contrato de geometría física (`47` piezas), `12` curvas 3D (`curvas`), niveles de altura y `10` `zonas_interactivas`. |
| `mapa_05_nocturna.glb` | Mismo modelo optimizado para carga directa en Three.js (`GLTFLoader`). |
| `mapa_05_nocturna.blend` | Escena fuente editable en Blender con colecciones separadas (`01` a `09`). |

### Conversión de coordenadas (crítico para alinear física y 3D)

El generador trabaja en un **tablero lógico de `400 × 760 px`** (`x` hacia la derecha, `y` hacia el jugador/abajo, `z` hacia arriba) con escala `1 px = 0.005 m` (`2.00 m × 3.80 m` exactos, compatible 1:1 con `fondo_arcade.glb` y `PinReddit_Mapa3D_v3`).

- **Tablero lógico `(x, y, z)` → Blender `(X, Y, Z)`:**
  `X = (x - 200) * 0.005`, `Y = (380 - y) * 0.005`, `Z = z * 0.005`
- **Tablero lógico `(x, y, z)` → `.fbx` / `.glb` / Three.js (`Y-up`):**
  `X = (x - 200) * 0.005`, `Y = z * 0.005`, `Z = (y - 380) * 0.005`
  *(En `juegoGemini.js` el modelo se escala `×200`, quedando en px directos: `X = x - 200`, `Y = z`, `Z = y - 380`.)*
- **Tablero lógico `(x, y)` → Física `planck.js` (`PinDungeon`):**
  Se multiplica por `K = 1.28` (`x_fis = x * 1.28`, `y_fis = y * 1.28`, `z_fis = z * 1.28`) y se convierte a metros de Box2D con `PX = 32` (`m = px_fis / 32`). Así la bola (`r = 10 → 12.8 px`) y las paletas (`L = 60 → 76.8 px`) usan exactamente los valores calibrados de `TUNING` en `fisicaGemini.js`.

### Convención de nombres en el `.fbx`

- `Pinball_*`: **bolas de muestra** colocadas en rampas/elevador/cañón/bóveda para inspección visual. **Ocultar o eliminar** al iniciar el juego en motor (`/^Pinball_/`), excepto leer `Pinball_LaunchLane` del JSON para saber la posición inicial `(380, 688)` y radio `10.0`.
- `Flipper_Left_*` / `Flipper_Right_*`: mover sus vértices a un pivote en el eje `(119, 666)` y `(263, 666)` para rotarlas con el ángulo de `planck.js`.
- `Bumper_*_Skirt`: define centro/radio de pop bumpers activos; `Bumper_*_GlowRing` y `Bumper_*_CapBase` destellan al impacto.
- `Hazard_L1..4_*`, `Hazard_R1..3_*`, `Chest_Center_1..2_*`, `Medal_1..3_*`: blancos con destello y estado lógico propio.

---

## 2. Arquitectura de física híbrida (plana 2D + rieles/portales 3D)

Para mantener `120 fps` en móvil y física predecible sin túneles 3D inestables, el mapa usa el modelo híbrido de PinReddit:

1. **Modo `"mesa"` (Box2D / `planck.js` 2D):**
   - Solo chocan las piezas de `datos.piezas` apoyadas en el piso con altura suficiente: `p.z0 < 5 && p.z1 >= 8` (filtrando `NO_SOLIDOS` como `Cabinet_*`, `Pinball_*`, `Flipper_*`, `Kickout_*`, `Apron_Wing_*_Trim`).
   - **Paredes bajas de rampas:** para `R1_LeftDomeRamp`, `R2_CenterUTurnRamp` y `R3_RightTowerRamp`, se generan paredes laterales físicas a `±half_width` desde la boca hasta donde la cubierta supera `Z = 26 px` (altura libre de la bola de `20 px` + grosor), cerrando ese punto con una **tapa en "V"**. Así la bola solo entra por la boca y pasa limpia por debajo cuando la rampa ya está alta.
   - **Compuerta one-way del carril (`Launch_OneWay_Axle`):** edge sensor con `pre-solve`; desactiva colisión si `vy < 0` (sube al lanzar) y bloquea si `vy >= 0` (no vuelve al carril).
   - **Tolerancias anti-atorón integradas:** embudos tangentes a la cara superior de los flippers en reposo (`(59, 628) → (121.75, 661.24)` y simétrico), inlanes `>= 27 px`, outlanes `>= 32 px`, slingshots a `>= 34 px` de los embudos y techos inclinados en islas (`Car_IslandPhysics`, `Hotel_BackPhysics`, `WeaponsCrate_PhysicsBox`).

2. **Modo `"riel"` (`RailPath` Catmull-Rom 3D + `RailRide`):**
   - Al tocar la boca (sensor circular) con componente de velocidad a favor (`along >= 40 px/s`), la bola desactiva su cuerpo dinámico 2D (`ball.setActive(false)`) y recorre la curva 3D con gravedad real proyectada a la tangente.
   - **Rampas pasivas (`R1`, `R2`, `R3`):** usan `zCost ≈ 0.3`; si la bola lleva poca fuerza, frena y se regresa por la boca a `"mesa"`.
   - **Rieles motorizados / lanzadores (`R5`, `R6`, `R7`, `R8`, `R9`):** usan `zCost = 0` y rapidez fija (elevador, VUK subterráneo, bóveda, cañón), garantizando completar el recorrido sin quedarse a medias.

3. **Modos de pausa interactiva (`"lock"`, `"elevator"`, `"canon"`, `"kickout"`):**
   - Mantienen `ball.setActive(false)` en una posición `(x, y, z)` mientras corre una animación (puertas, elevador, mira del cañón) y luego sueltan a `"riel"` o `"mesa"` con `cooldown = 0.4 s` para no re-disparar el mismo sensor al salir.

---

## 3. Mapa de flujo de la bola

```mermaid
flowchart TD
    L["Carril Lanzador (380,688)"] --> ARCH["Arco Superior y Orbitas"]
    ARCH --> PLAY["Tablero Principal / Flippers (119,666) & (263,666)"]

    PLAY -->|"Tiro Izq (108,304)"| R1["R1 Rampa Izq -> Domo Plateado (Z=56)"]
    R1 -->|"Normal"| W1["R1_LeftDome_ToInlane -> Inlane Izq"]
    R1 -->|"Modo Canon Activo"| CAN["Medallon Canon Giratorio (48,434)"]
    CAN -->|"Disparo Espacio (-58° a -12°)"| PLAY

    PLAY -->|"Tiro Centro (178,296)"| R2["R2 Rampa Central en U (Z=72)"]
    PLAY -->|"Tiro Der (288,308)"| R3["R3 Rampa Derecha (Z=54)"]
    PLAY -->|"Entrar Lobby Hotel (257,194)"| HOT["R5 Elevador Cristal -> Azotea (Z=81)"]

    R2 --> MAN["Manifold Desviador (327,166)"]
    R3 --> MAN
    HOT -->|"Riel Aereo Dorado"| MAN

    MAN -->|"Ruta Izq"| W2["R2_CrossDiagonal -> Inlane Izq"]
    MAN -->|"Ruta Der"| W3["R3_RightStackTop -> Inlane Der"]

    PLAY -->|"Callejon Carmesi (148,226)"| VUK["R6 Tunel Subterraneo VUK"]
    PLAY -->|"3 golpes al Auto -> Eleva +16px"| CAR["R7 Rampa Secreta Bajo Auto"]
    VUK --> CHUTE["Aro Rojo Superior (106,34, Z=46) -> Chute -> Disco Espiral"]
    CAR --> CHUTE

    PLAY -->|"Tumbar 3 Drop Targets Hazard_R1..3"| CRATE["R8 Boveda Caja Armas (Multiball Lock)"]
    CRATE -->|"Expulsion Diagonal"| PLAY

    W1 --> PLAY
    W2 --> PLAY
    W3 --> PLAY
```

---

## 4. Detalle de las 10 Zonas Interactivas (`zonas_interactivas`)

Todas están declaradas en `mapa_05_nocturna_fisica.json` bajo `datos.zonas_interactivas`.

### 1) `hotel_lobby_elevador` — Entrada al edificio → Elevador panorámico → Salida por la azotea
- **Sensor de entrada:** círculo en `(257, 194)`, `r = 13.5` (corredor abierto de `28 px` entre `Car_IslandPhysics` y la derecha del lobby, alcanzable desde ambos flippers).
- **Flujo físico:**
  1. Al entrar al sensor, detener bola `0.25 s` en `(257, 194, 4)` y abrir `Hotel_Door_Left` / `Hotel_Door_Right` (`±55°` alrededor de sus bisagras `(243, 194)` y `(271, 194)`).
  2. Cambiar a modo `"riel"` motorizado (`zCost = 0`, velocidad `~520–600 px/s`) sobre **`R5_HotelElevator_ToRoofExit`**: sube verticalmente por el cubo frontal transparente (`Z = 4 → 79`), sincronizando la altura `Z` de `Hotel_ElevatorCar_Disk` y `Hotel_ElevatorCar_Glow` con la `z` de la bola.
  3. Al llegar a `Z >= 76`, abrir `Hotel_RoofHatch_N` / `Hotel_RoofHatch_S` en la azotea; la bola sale por el techo del edificio siguiendo el riel aéreo dorado (`(257, 114, 79) → (328, 168, 60)`).
  4. Al terminar en `(328, 168, 60)`, encadenar directo al **Manifold Desviador** (`R2_CrossDiagonal_ToLeftInlane` o `R3_RightStackTop_ToInlane`).
- **Mallas animables:** `Hotel_Door_Left`, `Hotel_Door_Right`, `Hotel_ElevatorCar_Disk`, `Hotel_ElevatorCar_Glow`, `Hotel_RoofHatch_N`, `Hotel_RoofHatch_S`.

### 2) `car_hydraulic_lift_tunnel` — Auto deportivo elevadizo + túnel secreto subterráneo
- **Blancos de activación:** `Chest_Center_1` `(201.5, 222)` y `Chest_Center_2` `(222.5, 222)`.
- **Estados:**
  - `BAJO` (`0..2` golpes): `Car_IslandPhysics` y `Chest_Center_1/2` activos como sólidos; cada impacto sacude brevemente `Car_BashBody_*` (`±2 px` en `Y`) y flashea `Car_BashBody_HeadlightL/R`.
  - `ELEVADO` (al `3.º` golpe): animar `Car_BashBody_*` `+16 px` en `Z` (y extender `Car_LiftPillar_Rod_1..4`), **desactivar** las fixtures de `Chest_Center_1/2` y el borde frontal de `Car_IslandPhysics` (o activar sensor en `(212, 222, r = 14)`).
  - Cuando la bola entra por debajo del auto elevado, cambia a modo `"riel"` motorizado en **`R7_CarUnderground_ToGarage`**: desciende bajo el chasis (`Z = -4 → -12`), cruza el túnel de garaje y **erupciona por el aro rojo central superior (`(106, 34, 46)`)** bajando por el chute metálico hacia el disco espiral. Tras completarse, el auto vuelve a bajar (o permanece arriba durante un modo cronometrado de 15 s).
- **Mallas animables:** `Car_BashBody_*`, `Car_LiftPillar_Rod_1..4`.

### 3) `armory_crate_vault` — Drop targets retráctiles + Bóveda de Caja de Armas (Multiball Lock)
- **Drop targets:** `Hazard_R1` `(280, 420)`, `Hazard_R2` `(280, 444)`, `Hazard_R3` `(280, 468)`.
- **Estados:**
  - Al golpear un blanco `Hazard_Ri`, marcarlo como tumbado: **desactivar su fixture de Box2D**, animar `Hazard_Ri_Body` y `Hazard_Ri_TopGem` hacia abajo (`ΔZ = -18 px`, hundiéndose en `Crate_DropSlot_i`) y encender `Crate_VaultLockLED_i` en verde.
  - Al tumbar los **3 blancos**, animar la rotación de la tapa articulada `Crate_HingedLid_*` sobre el eje de bisagra `x = 346, z = 28` (de `0°` cerrada a `38°` abierta) y activar el sensor de lock en `(280, 444, r = 14)`.
  - Cuando la bola toca `(280, 444)`, recorre **`R8_CrateVault_LockKickout`**: entra a la cuna magnética `(314, 444, 16)`, pausa `0.8 s` (o queda bloqueada mientras sale nueva bola si es Multiball) y se expulsa en diagonal hacia el centro `(244, 398, 2)`. Luego suben los 3 drop targets de nuevo.

### 4) `bank4_retractable_shortcut` — Banco de 4 drop targets retráctiles + Atajo oculto
- **Drop targets:** `Hazard_L1..4` en diagonal `(106, 164) → (125, 204)`.
- **Mecánica física:** cada impacto retrae el blanco (`ΔZ = -18 px` dentro de `Bank4_DropSlot_1..4`) y desactiva su fixture. Al tumbar los 4, se apaga temporalmente `Bank4_BackWall` o se habilita un sensor de bonificación en `Bank4_HiddenPass_Floor` `(106, 186, r = 16)` que otorga multiplicador `×2` y acelera la bola hacia el disco espiral rojo.

### 5) `left_medallion_cannon` — Medallón izquierdo como Cañón Giratorio con mira láser
- **Pivote:** `(48, 434, 25)` sobre el rodamiento `LeftMedallion_Cannon_Bearing`.
- **Carga:** cuando el modo Cañón está habilitado (p. ej. al completar el banco de 4 blancos o 2 subidas a `R1_LeftDomeRamp`), al llegar la bola al punto `(48, 400, 32)` de `R1_LeftDome_ToInlane`, se desvía a **`R9_LeftMedallion_CannonFeed`** y se detiene en la recámara `(48, 434, 31)` en modo `"canon"`.
- **Apuntado y disparo:** la torreta (`LeftMedallion_Cannon_*`) oscila suavemente alrededor del pivote `(48, 434)` entre **`-58°` y `-12°`** (apuntando desde el callejón carmesí / rampa U hasta el Hotel y la caja de armas) con `LeftMedallion_Cannon_AimBeam` visible. Al presionar **Espacio / Toque** (o tras `4 s` de timeout), se anima el émbolo `LeftMedallion_Cannon_Plunger`, se reactiva la bola en la boca del cañón (`(48 + 30*cos θ, 434 + 30*sin θ)`) con velocidad **`1350 px/s`** a lo largo del ángulo `θ` actual.

### 6) `center_popup_save_post` — Poste central retráctil entre flippers (*Ball Save*)
- **Ubicación:** `(191, 686)`, radio `r = 5.6 px` (centrado dentro del medallón `SHOOT AGAIN`).
- **Mecánica física:** al arrancar cada bola (o al activar *Ball Save*), crear/habilitar un fixture circular estático `Circle((191, 686), r=5.6)` con rebote `0.55` y elevar `CenterPost_PopUp_*` a `Z = 0` (sobresaliendo hasta `Z = 19.2`). Como el espacio entre puntas de flippers es `30.4 px`, el poste impide físicamente el drenaje central. Al expirar el temporizador (`10 s`, parpadeando los últimos `2 s`), desactivar el fixture y hundir `CenterPost_PopUp_*` a `ΔZ = -19 px` dentro de `CenterPost_RecessSleeve`.

### 7) `subway_vuk_galeria_roja` — Túnel subterráneo VUK → Erupción por galería de 3 aros rojos
- **Sensor:** `(148, 226, r = 13.0)` en `Kickout_OuterRing` (callejón carmesí).
- **Mecánica:** pausa `0.45 s` bajo `Subway_VUK_HoodTop`, destella `UpperGallery_RedRing_2` y lanza la bola por **`R6_SubwayVUK_ToRedChute`** saliendo por el aro rojo central `(106, 34, 46)` a través del chute metálico hasta `(94, 108, 12)` justo encima de `Bumper_UpperLeft` y el disco espiral.

### 8) `red_disc_turntable` — Disco espiral magnético giratorio
- **Centro:** `(148, 136)`, radio `r = 22.0` (`Bumper_RedDisc_Skirt`).
- **Mecánica:** rotar continuamente `RedDisc_Rotor_*` alrededor de `(148, 136)` en el eje vertical (`~4–6 rad/s`). Además de la patada radial de pop bumper, sumar un impulso tangencial (`±220 px/s` en la dirección de giro) al contacto para lanzar la bola hacia `Hazard_L1..4` o hacia la órbita superior.

### 9) `manifold_diverter_gate` — Brazo desviador articulado en Manifold Derecho
- **Centro:** `(327, 166, 60)`.
- **Mecánica:** toda bola que llega al manifold (desde `R2_CenterUTurnRamp`, `R3_RightTowerRamp` o `R5_HotelElevator_ToRoofExit`) se enruta según el estado del brazo `Manifold_DiverterArm`:
  - **Estado `LEFT`:** brazo girado hacia la derecha, `Manifold_RouteLED_Left` encendido → bola baja por **`R2_CrossDiagonal_ToLeftInlane`** cruzando todo el tablero hasta el inlane izquierdo `(74, 536)`.
  - **Estado `RIGHT`:** brazo girado hacia la izquierda, `Manifold_RouteLED_Right` encendido → bola baja por **`R3_RightStackTop_ToInlane`** hasta el inlane derecho `(308, 536)`.
  - Recomendación: alternar automáticamente en cada pasada (o controlar con la paleta izquierda/derecha para elegir a qué flipper mandar la bola).

### 10) `left_outlane_kickback` — Kickback láser en outlane izquierdo
- **Sensor:** `(41, 588, r = 12.0)` dentro del outlane izquierdo (`x = 23.5..56.2`).
- **Mecánica:** cuando está armado (se enciende al completar los rollovers `Roll_OutL` / `Roll_InL` o el banco de 4 targets), al detectar la bola bajando (`vy > 0`), dispara un impulso vertical `vy = -1250 px/s`, anima el golpe de `LeftOutlane_KickbackPlunger` (`ΔY = -16 px`) y apaga `LeftOutlane_KickbackArrow` hasta volver a armarlo.

---

## 5. Catálogo de las 12 Curvas 3D (`datos.curvas`)

| Nombre de curva | Tipo | Inicio `(x, y, z)` | Fin `(x, y, z)` | Uso |
|---|---|---|---|---|
| `R1_LeftDomeRamp` | Rampa pasiva | `(108, 304, 2)` | `(78, 166, 56)` | Sube al domo plateado izquierdo |
| `R1_LeftDome_ToInlane` | Wireform caída | `(54, 174, 54)` | `(72, 536, 12)` | Retorna del domo al inlane izq (desvía a cañón si activo) |
| `R2_CenterUTurnRamp` | Rampa pasiva | `(178, 296, 2)` | `(328, 160, 58)` | Gran rampa metálica central en U hasta el manifold |
| `R2_CrossDiagonal_ToLeftInlane` | Wireform caída | `(322, 194, 56)` | `(74, 536, 12)` | Cruza diagonalmente todo el tablero al inlane izq |
| `R3_RightTowerRamp` | Rampa pasiva | `(288, 308, 2)` | `(326, 174, 54)` | Rampa derecha rápida hacia el manifold |
| `R3_RightStackTop_ToInlane` | Wireform caída | `(332, 178, 56)` | `(308, 536, 12)` | Pila superior derecha → inlane der |
| `R4_RightStackLow_ToInlane` | Wireform aux | `(328, 240, 36)` | `(308, 534, 11.5)` | Riel secundario derecho apilado → inlane der |
| `R5_HotelElevator_ToRoofExit` | Motorizado | `(257, 194, 4)` | `(328, 168, 60)` | Lobby del hotel → elevador cristal → azotea → manifold |
| `R6_SubwayVUK_ToRedChute` | Motorizado | `(148, 226, 2)` | `(94, 108, 12)` | Túnel subterráneo carmesí → aro rojo superior → chute |
| `R7_CarUnderground_ToGarage` | Motorizado | `(212, 222, 2)` | `(94, 108, 12)` | Rampa secreta bajo auto elevado → garaje → aro rojo |
| `R8_CrateVault_LockKickout` | Motorizado | `(280, 444, 2)` | `(244, 398, 2)` | Entrada a bóveda de caja de armas y expulsión diagonal |
| `R9_LeftMedallion_CannonFeed` | Motorizado | `(48, 400, 32)` | `(110, 392, 6)` | Carga del medallón cañón y vector base de lanzamiento |

---

## 6. Checklist rápido de integración en código (`pindungeon-daily` u otro motor)

1. **Cargar geometría 3D:** importar `mapa_05_nocturna.fbx` (o `.glb` escalado `×200` en Three.js), ocultar todas las mallas `^Pinball_`, agrupar `Flipper_Left_*` / `Flipper_Right_*` en sus pivotes `(119, 666)` y `(263, 666)` y guardar referencias de mallas animables por prefijo (`Hotel_Door_`, `Hotel_ElevatorCar_`, `Car_BashBody_`, `Crate_HingedLid_`, `LeftMedallion_Cannon_`, `CenterPost_PopUp_`, `RedDisc_Rotor_`, `Manifold_DiverterArm`).
2. **Cargar física:** leer `mapa_05_nocturna_fisica.json` con un cargador genérico que:
   - construya sólidos/postes/bumpers/slingshots/blancos desde `piezas`;
   - genere paredes bajas + tapa en V para las 3 rampas pasivas (`R1_LeftDomeRamp`, `R2_CenterUTurnRamp`, `R3_RightTowerRamp`);
   - cree sensores circulares desde `zonas_interactivas` en lugar de nombres fijos de v3;
   - mantenga fixtures dinámicas togglables para `Hazard_L1..4`, `Hazard_R1..3`, `Chest_Center_1..2` y `center_popup_save_post`.
3. **Verificación de sonda (`200` lanzamientos en `planck.js`):**
   - `199/200` lanzamientos llegan al tablero, **`0` atorones** en `9,794 s` simulados (`22` empujones automáticos).
   - Todas las rutas principales y portales son alcanzables desde los ángulos reales de los flippers (`R1_Dome` `98/210`, `R2_CenterU` `113/191`, `R3_Right` `45/116`, `HotelRoof` `36/36`, `SubwayVUK` `61/61`, `364` bumpers, `2987` slingshots, `1319` blancos).

### Estado actual en `pindungeon-daily` (2026-11-22)

- **Ya integrado (`mesaNocturna.js` + `fisicaGemini.js` + `juegoGemini.js`):** mesa por defecto de la app y del build de itch.io; muros, 3 bumpers, slingshots, 12 blancos, las 3 rampas con paredes/tapa en V, **desviador del manifold** (zona 9), **portal del hotel** (zona 1), **portal del metro** (zona 7), vallas de 2 pasadas en ambos outlanes, luces dinámicas y fusión de mallas fijas (`juntarFijas()`, `985 → 44` mallas, `75 fps`).
- **Pendiente de codificar (8 mecánicas):** auto elevadizo con túnel secreto (zona 2), drop targets + bóveda de armas (zona 3), banco de 4 drop targets + atajo (zona 4), cañón giratorio del medallón (zona 5), poste central retráctil *Ball Save* (zona 6), giro/impulso tangencial del disco espiral (zona 8), kickback del outlane izquierdo (zona 10) y spinner.
- **Notas de playtest detectadas (`sim_gemini.mjs` / `sonda_lanzador.mjs`):**
  - `LeftMedallion_WallGuard` desvía bolas rápidas recién lanzadas directo al drenaje central (solución: reangular el protector o activar `center_popup_save_post` al iniciar cada bola).
  - Empujones automáticos concentrados en `(270, 280)` (cara plana en zona de `Medal_2`).
  - Si se regenera el mapa en Blender, volver a copiar `mapa_05_nocturna_fisica.json` → `pindungeon-daily/src/client/pinball/mesa_nocturna.json` y `mapa_05_nocturna.glb` → `pindungeon-daily/public/assets/mapa_05_nocturna.glb`.
