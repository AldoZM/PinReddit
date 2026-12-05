# Guía de Pasos e Implementación — Mockup 3D de PinReddit (`Mapa3D`)

Este documento explica paso a paso cómo se construyó el flujo de trabajo procedural en **Blender + Python (`bpy` / `bmesh`)** para generar el mapa 3D en `.fbx` y `.blend`, cómo modificarlo y cómo volver a exportarlo o visualizarlo.

---

## 1. Requisitos del entorno

Los scripts nuevos (`generar_fondo_arcade.py` y `mapas/*.py`) son compatibles tanto con **Blender 5.3.0 (Steam en Windows 10)** como con **Blender 5.2+ en macOS** y **4.5 LTS** mediante `ensure_nodes()` y detección automática de `BLENDER_EEVEE_NEXT` / `BLENDER_EEVEE`.

- **Windows 10 (recomendado — Blender de Steam `5.3.0`):**
  ```powershell
  & "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --version
  ```
  *(Evitar la instalación suelta `4.5.2` de `Program Files` para `generar_mapa_pinball.py`, que asume nodos activos por defecto desde Blender 5.)*
- **macOS:** Blender `5.2.2 LTS` en `/Applications/Blender.app/Contents/MacOS/Blender` (usar siempre el binario directo dentro del `.app`, no el symlink `~/.local/bin/blender`, para evitar errores del Python embebido):
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender --version
  ```

---

## 2. Estructura de la carpeta `Mapa3D`

Ubicación (Windows): `C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\`

| Archivo / Carpeta | Propósito |
|---|---|
| `generar_mapa_pinball.py` | Script procedural del mapa original v3 (`PinReddit_Mapa3D_v3.blend` / `.fbx`). |
| `exportar_fisica.py` | Extrae `mesa_fisica.json` / `mesa_gemini.json` interceptando las primitivas de `generar_mapa_pinball.py`. |
| `PinReddit_Mapa3D_v3.blend` / `.fbx` | Mockup 3D original (calabozo multi-nivel v3, 8 colecciones). |
| `generar_fondo_arcade.py` | Generador del cuarto arcade retro 80s/90s (alfombra, patas/monedero, máquinas CRT, pinball vecino, máquina de garra, paredes y neones). |
| `PinReddit_EscenaArcade.blend` | Escena combinada editable: mesa v3 + entorno arcade completo (`12` colecciones). |
| `fondo_arcade.glb` / `PinReddit_FondoArcade.fbx` | Solo el entorno arcade, fusionado por material (`44` draw calls, `571 KB` GLB), alineado 1:1 en `(0, 0, 0)` con cualquier mapa. |
| `mapas/pinball_base.py` | Núcleo compartido para mapas nuevos: gabinete `400 × 760`, paleta Endesga 32, tolerancias físicas anti-atorones y exportador `.blend`/`.glb`/`.fbx`/`_fisica.json`. |
| `mapas/generar_mapa_02_ciberciudad.py` | Mapa 02 — **Ciber-Ciudad Neón** (abanico 5 tiros + rampa U central + skyline neón). Genera `.blend`, `.glb`, `.fbx` y `_fisica.json`. |
| `mapas/generar_mapa_03_espacio.py` | Mapa 03 — **Estación Espacial Retro** (doble wireform exterior + esfera orbital + espiral izq + rampa der). Genera `.blend`, `.glb`, `.fbx` y `_fisica.json`. |
| `mapas/generar_mapa_04_templo.py` | Mapa 04 — **Templo Jungla** (Gólem arriba-der + puente colgante + corkscrew + riel diagonal). Genera `.blend`, `.glb`, `.fbx` y `_fisica.json`. |
| `mapas/generar_mapa_05_nocturna.py` | Mapa 05 — **Metrópolis Nocturna** (skyline Art-Deco neón, torre hotel con elevador panorámico y salida por la azotea, auto elevadizo con túnel secreto, drop targets retráctiles, caja de armas articulada, medallón cañón giratorio y poste central retráctil). Genera `.fbx` (`3.15 MB`, `1078` mallas), `.blend`, `.glb` y `_fisica.json` con `12` curvas y `10` `zonas_interactivas`. |
| `mapas/MAPA_05_NOCTURNA_MECANICAS.md` | Especificación técnica completa de física, conversión de coordenadas, diagrama de flujo y las 10 zonas interactivas de `mapa_05_nocturna`. |
| `mapas/piano_pro_kit.py` | Kit Pro compartido para las 3 variantes de Piano: plásticos en capas sobre postes cromados, domos flasher, manifold de 5 dedos, rampas con arcos marquee/costillas, wireforms apilados, hélices 3D y constelaciones de inserts. |
| `mapas/generar_mapa_06_piano.py` | Mapa 06 Opción 1 Pro — **Gran Piano / Sala Sinfónica** (`mapa_06_piano_v1_sinfonico` + `mapa_06_piano`, 100 % original: órgano 21 tubos, Puente Organ Loft `Z=66`, Balcón Conservatorio, Gran Piano abierto sup-der, **4 rampas jugables + 5 wireforms** con rampa-teclado de 2 octavas, plásticos/flashers y arco de 8 notas). Exporta `.fbx` (`2.41 MB`, `739` mallas), `.blend`, `.glb` (`1.73 MB`) y `_fisica.json` (`48` piezas, `9` curvas, `5` `zonas_interactivas`). |
| `mapas/MAPA_06_PIANO_MECANICAS.md` | Especificación técnica, 9 curvas 3D, zonas interactivas y validación `planck.js` / Endesga 32 de `mapa_06_piano`. |
| `mapas/generar_mapa_06_piano_v2_jazz.py` | Mapa 06 Opción 2 Pro — **Jazz Club Neón** (**4 rampas + 5 wireforms**: mega rampa-teclado vertical de 2.5 octavas, Jazz Sky Loop, Cymbal Arena Chute, espiral vinilo → wireform S-zig-zag; Balcón DJ Vinilo, Escenario Piano Vertical Jazz, letrero `JAZZ`, teclados en X; `618` mallas). Exporta `.fbx`, `.blend`, `.glb` y `_fisica.json`. |
| `mapas/generar_mapa_06_piano_v3_mecanico.py` | Mapa 06 Opción 3 Pro — **Interior Mecánico / Lutier** (**4 rampas + 5 wireforms**: hélice corkscrew 3D de 1.15 vueltas en latón, puente sobre 10 martillos de fieltro, Pinblock Sky Ramp `Z=66`, rampa-teclado lutier; Gran Metrónomo `Z=118`, Balcón Diapasón, Bumper Gong Resonador, 12 cuerdas, escalera Tempo 7 peldaños y arco de 11 teclas; `676` mallas). Exporta `.fbx`, `.blend`, `.glb` y `_fisica.json`. |
| `mapas/pack_3_piano_comparativa.blend` | Escena comparativa en Blender con las 3 opciones Pro de Piano (`v1_sinfonico`, `v2_jazz`, `v3_mecanico`) lado a lado. |
| `mapas/pack_3_mapas_comparativa.blend` | Escena de Blender con los mapas 02–04 lado a lado listos en `Material Preview`. |
| `BITACORA.md` | Registro cronológico de sesiones, iteraciones y hallazgos técnicos. |
| `PROXIMA_SESION_RIELES_EXTERNOS.md` | Plan de referencia sobre rieles exteriores en voladizo y relación con `fondo_arcade.glb`. |
| `GUIA_PASOS_IMPLEMENTACION.md` | Esta guía técnica paso a paso. |

---

## 3. Pasos que se siguieron para construir el mapa 3D

### Paso 1: Análisis de coordenadas de la pista 2D (`index-2.html`)
Se extrajeron todas las coordenadas exactas del prototipo jugable (`W = 400`, `H = 760`):
- `GEOM`: arco superior, carril de lanzamiento, 3 *re-entry lanes*, 3 *bumpers*, 3 cofres verticales, 6 *hazards*, banco de misión, 3 medallas, 4 *rebounds*, 2 *slingshots*, *kickout*, rampa izquierda, balcón elevado (incluyendo el hueco en `x = 185..215`), flippers y poste central.
- `walls`: segmentos de paredes principales, divisores y embudos a 24°.

### Paso 2: Conversión de sistema de coordenadas (2D Canvas → 3D Blender)
En `generar_mapa_pinball.py`, la función `p2b(x, y, z)` traduce las coordenadas 2D a metros en Blender:
- **Escala:** `S = 0.005` (`1 px = 5 mm` → mesa de `2.00 m × 3.80 m`, cómoda para navegar en el viewport sin problemas de *clipping*).
- **Ejes:**
  - `X = (x - 200) * S` (izquierda `-X`, derecha `+X`, centro en `0`).
  - `Y = (380 - y) * S` (parte trasera/arco en `+Y`, flippers/jugador en `-Y`).
  - `Z = z * S` (superficie del tablero en `Z = 0`, alturas positivas hacia arriba).

### Paso 3: Construcción modular de primitivas limpias con `bmesh`
En lugar de usar operadores de escena lentos, toda la geometría se genera con `bmesh` recalculando normales (`recalc_face_normals`) y aplicando biseles (`bmesh.ops.bevel`) directamente en la malla para que el `.fbx` exportado conserve exactamente la misma calidad sin depender de modificadores de Blender:
- `add_box`, `add_cylinder`, `add_cone_frustum`, `add_sphere`
- `add_wall_segment`, `add_polyline_wall`, `add_extruded_polygon`
- `catmull_rom_3d` + `add_tube_along_points` + `add_ribbon_track` (para curvas suaves de rampas y tubería)
- `build_wireform_habitrail` (constructor parametrizado de rieles de 4 alambres + aros en U + puntales de soporte)
- `add_arrow_insert`, `add_torch_brazier`, `add_mechanical_spinner`

### Paso 4: Organización en 8 colecciones temáticas
1. `01_Gabinete_y_Arquitectura` — tablero, losas, gabinete, *lockdown bar*, botones de flipper, almenas/respaldo gótico, arco y delantal.
2. `02_Inserts_y_Geografia` — brújula central de multiplicadores y flechas luminosas de tiro.
3. `03_Paredes_Carriles_Lanzador` — muros, divisor, lanzador con resorte, compuerta *one-way*, *re-entry lanes*, chute y embudos.
4. `04_Bumpers_y_Objetivos` — bumpers esculpidos, cofres, *hazards*, banco de misión, medallas, *rebounds*, *slingshots* y *kickout*.
5. `05_Segundos_Niveles_y_Rampas` — Balcón Elevado Norte (`Z = 66`), Cámara Elevada de la Cripta (`Z = 54`), jaula de *Multiball Lock* y rampas.
6. `06_Rieles_Wireforms_3D` — los 5 sistemas de rieles, *spinners*, desviador y guías de acero.
7. `07_Flippers_y_Bolas` — flippers cónicos, poste central y 3 bolas cromadas.
8. `08_Camara_y_Luces` — estudio de 3 luces de área y cámara 3/4.

### Paso 5: Materiales compatibles con Blender y FBX
Todos los materiales usan `Principled BSDF` con conversión aproximada sRGB → lineal (`Base Color`, `Metallic`, `Roughness`, `Emission Color`, `Emission Strength`) y `diffuse_color` sincronizado para que tanto el modo *Solid*, *Material Preview*, *EEVEE* y la exportación `.fbx` mantengan colores y brillos consistentes.

### Paso 6: Exportación FBX y validación automatizada
Al final de `generar_mapa_pinball.py` se guarda el `.blend` y se exporta el `.fbx` con:
- `axis_forward='-Z'`, `axis_up='Y'`, `bake_space_transform=True` (estándar compatible con Three.js / Unity / motores WebGL).
- `apply_scale_options='FBX_SCALE_ALL'`, `mesh_smooth_type='FACE'`.
- Validación posterior: re-importar el `.fbx` en una escena vacía de Blender para comprobar conteo exacto de mallas/materiales y renderizar vistas de control (isométrica, cenital, primer plano multi-nivel y ángulo rasante) antes de abrir Blender GUI.

---

## 3B. Qué se hizo y cómo se construyó el Fondo 3D de Sala Arcade (`generar_fondo_arcade.py`)

El objetivo fue rodear la máquina de pinball con una sala arcade retro 80s/90s completa que diera perspectiva real tanto en Blender como dentro del visor Three.js pixel art (`288 × 512`, paleta Endesga 32), **sin tocar** `generar_mapa_pinball.py` ni alterar `exportar_fisica.py`.

### Paso 1: Análisis de escala, origen y frustum de cámara
- Se midieron los límites reales de `PinReddit_Mapa3D_v3.blend` (`X: -1.067..+1.158 m`, `Y: -2.287..+2.080 m`, `Z: -0.20..+0.54 m`, con `playfield` en `Z = 0` y base inferior del gabinete en `Z = -0.20 m`).
- Se proyectó la conversión exacta de Blender a Three.js (`export_yup=True` + `scale.setScalar(200)` en `juegoGemini.js`): `X_three = X_b * 200`, `Y_three = Z_b * 200`, `Z_three = -Y_b * 200`.
- Se fijó el piso de la sala en `FLOOR_Z = -1.58 m` y se prolongó el gabinete hero hacia abajo (`Z = -0.68..-0.20 m`) con puerta de monedas frontal (despejada del plunger en `X = +0.89 m`) y 4 patas metálicas con regatones apoyados sobre la alfombra.
- Se verificó la altura de la cámara de juego (`Z = +4.90 m` en Blender) y se colocaron las vigas de techo únicamente sobre el pasillo trasero (`Y > +3.0 m`) para no obstruir nunca cámaras superiores ni cenitales.

### Paso 2: Generación procedural de texturas pixel art (sin librerías externas)
Como `GLTFLoader` en Three.js no lee nodos procedurales de Blender (Noise/Checker), se escribieron generadores de píxeles en Python puro usando `bpy.data.images.new()` sobre el arreglo RGBA `img.pixels` con colores exactos de la paleta **Endesga 32**:
- `Tex_ArcadeCarpet` (`128 × 128` tileable): base `#181425` con trama `#262b44`, rombos cian, zigzags magenta y estrellas ámbar.
- 4 pantallas CRT únicas (`64 × 64`): `Tex_CRT_Space` (shooter espacial), `Tex_CRT_Maze` (laberinto neón), `Tex_CRT_Synth` (carrera synthwave) y `Tex_CRT_Dungeon` (beat'em up).
- `Tex_NeighborBackglass` (`64 × 48`), 4 marquees luminosos (`64 × 24`) y 2 pósters retro (`48 × 64`).
- **Truco crítico de Blender 4.5:** para evitar que `img.pack()` empaquete imágenes generadas en negro, cada imagen se escribe primero a un PNG real en un `TemporaryDirectory`, se ejecuta `img.reload()`, se asigna `sRGB` y luego `img.pack()`. Todos los nodos `ShaderNodeTexImage` usan interpolación `Closest` (*nearest-neighbor*).

### Paso 3: Modelado modular con siluetas auténticas de los 80s y normales seguras
- **Gabinetes CRT verticales (`build_upright_arcade_cabinet`):** en lugar de cubos planos, cada pared lateral se extruye con `add_extruded_yz_profile()` a partir de una polilínea de 10 puntos en YZ que forma la silueta real de gabinete 80s (base angosta, repisa de controles con 2 joysticks y 6 botones, nicho inclinado de monitor CRT y visera superior para el marquee), bordeada con *T-molding* luminoso.
- **Pinball vecino izquierdo (`build_neighbor_pinball`):** gabinete completo con patas, rieles, puerta de monedas, bumpers, slingshots, flippers inclinados `±24°`, backbox con arte retro y DMD ámbar.
- **Máquina de garra central (`build_claw_machine`):** vitrina abierta con postes neón cian, peluches mate low-poly (para no competir en brillo con el tablero jugable), riel superior y garra de 3 pinzas.
- **Letreros 3D sin dependencia de fuentes (`build_neon_text_block` y `build_pixel_neon_icon`):** matriz bitmap `5 × 7` que fusiona bloques horizontales contiguos en un solo `bmesh` para construir `ARCADE`, `1UP` y el marcianito verde con lectura limpia incluso a `288 × 512`.
- **Planos UV sin backface culling (`add_quad_uv`):** todos los planos abiertos (alfombra, pantallas CRT, marquees, backglass y pósters) se construyen con orden CCW hacia la cámara y `recalc_normals=False`, evitando que `bmesh.ops.recalc_face_normals()` voltee la cara y Three.js la oculte con `THREE.FrontSide`.

### Paso 4: Doble exportación limpia (`.blend` editable + `.glb` fusionado para móvil)
1. Se importa `PinReddit_Mapa3D_v3.blend` con `bpy.data.libraries.load(..., link=False)` y se guarda `PinReddit_EscenaArcade.blend` conservando las `467` piezas separadas en las colecciones `09..12` y la emisión completa en las texturas para renders EEVEE.
2. Antes de exportar `fondo_arcade.glb`, el script desconecta `Emission Color` únicamente en materiales con `TEX_IMAGE` (porque `juegoGemini.js` copia `m.emissive` sin `emissiveMap` en `MeshToonMaterial` y blanquearía las pantallas) y ejecuta `export_arcade_merged()`, que agrupa y fusiona en `bmesh` todas las mallas del entorno por material aplicando su `matrix_world` y conservando las coordenadas UV.
3. Resultado: el `.glb` del entorno baja de `467` objetos a **`44` draw calls** (`10,666` triángulos, `571 KB`) y se validó renderizándolo junto a `mapa3d_v3.glb` en Chromium/Playwright con el shader real `PALETTE_SHADER` Endesga 32 de `prueba/src/render.js`.

---

## 3C. Qué se hizo y cómo se construyeron los Mapas Temáticos (`Mapa3D/mapas/`)

A partir de arquetipos de mesas modernas (abanico radial con rieles apilados, doble riel perimetral simétrico y monumento de esquina + riel diagonal), se creó una arquitectura modular para construir y rotar mesas sin repetir código ni introducir atorones de física.

### Paso 1: Núcleo compartido y grabador de física (`mapas/pinball_base.py`)
- Se encapsuló la clase `MapBuilder` que unifica construcción 3D en `bmesh` + registro automático de física: cada primitiva (`add_box`, `add_wall_segment`, `add_polyline_wall`, `add_extruded_polygon`, `add_cylinder`, `add_cone_frustum`, `build_elevated_ramp`, `build_wireform_habitrail`, `build_pop_bumper`, `build_target_box`, `add_mechanical_spinner`) crea la malla en Blender y, cuando `physics=True`, registra su geometría exacta en `self.piezas` o `self.curvas` en el mismo esquema JSON que produce `exportar_fisica.py`.
- `build_standard_cabinet_shell()` y `build_standard_walls_and_lower_playfield()` reutilizan el perímetro exacto `400 × 760` (encaje 1:1 en `fondo_arcade.glb`) e integran de fábrica todas las correcciones `"Para Gemini"` detectadas en `pindungeon-daily/src/client/pinball/mesaGemini.js`:
  - Embudos tangentes exactos a la cara superior del flipper en reposo (`(62, 655) → (131.0, 680.3)` y `(338, 655) → (269.0, 680.3)`).
  - *Slingshots* compactos con holgura `>= 26 px` respecto a divisores y embudos, sin postes esquineros que estrangulen el *inlane*.
  - Compuerta *one-way* del carril de lanzamiento iniciando `3 px` dentro del carril (`x = 365..396`) para evitar atascos por fuera.
  - Flippers cónicos, poste central, *drain grate*, *apron wings*, *plunger* con resorte y bola inicial (`Pinball_LaunchLane`) nombrados exactamente como espera `mesaGemini.js` y `juegoGemini.js`.
- `export_map_bundle()` guarda en un solo paso `<slug>.blend` (comprimido), `<slug>.glb` (solo mallas, `export_yup=True`), `<slug>.fbx` y `<slug>_fisica.json`.

### Paso 2: Diseño espacial de cada mapa (temática original Endesga 32)
1. **Mapa 02 — Ciber-Ciudad Neón (`generar_mapa_02_ciberciudad.py`):**
   - *Respaldo:* skyline 3D de 8 rascacielos escalonados con ventanas neón y antenas.
   - *Geografía:* medallón holo-neón central despejado (`(200, 486)`) con abanico radial de 5 tiros (`ShotFan_*`), bolsillo de 3 bumpers ciber arriba-izq (`>= 68 px` entre centros), banco inclinado de 3 blancos (`Chest_Center_1..3`), torre *lock* arriba-der, domo ciber superior izq, rampa metálica en U central (`R2_CenterUTurnRamp`) y dos *wireforms* apilados abrazando el muro derecho para mantener libre el centro.
2. **Mapa 03 — Estación Espacial Retro (`generar_mapa_03_espacio.py`):**
   - *Respaldo:* puente orbital con 3 ventanales panorámicos, plato de radar izquierdo y torre propulsora derecha.
   - *Geografía:* máxima apertura central con anillo de hiperespacio y haces láser cruzados en X; esfera orbital acorazada arriba-izq con trinchera cian y plato deflector; espiral helicoidal 3D (`1.25` vueltas sobre `(78, 224)`) bajando por el flanco izquierdo; crucero estelar flotante en `Z = 62` sobre 4 blancos de escudo y spinner central; 3 bumpers reactor despejados arriba-der y rampa metálica larga derecha enlazada al *wireform* exterior derecho.
3. **Mapa 04 — Templo Jungla (`generar_mapa_04_templo.py`):**
   - *Respaldo:* pirámide escalonada con portal esmeralda, musgo colgante y 2 braseros con flama.
   - *Geografía:* escultura 3D del Gólem Guardián arriba-der (`(302, 108)`) con corona dorada, ojos ardientes y puños flanqueando 3 blancos de altar; 3 bumpers tiki (`>= 68 px` entre centros); rampa de puente colgante con traviesas de madera arriba-izq conectada a espiral *corkscrew* alrededor de un tótem luminoso (`(88, 286)`); rampa del altar conectada a un *wireform* diagonal largo hacia el *inlane* derecho; rueda solar y arco de 7 gemas arriba de los flippers.

### Paso 3: Validación visual doble (EEVEE + Three.js Endesga 32 dentro de la sala arcade) y pulido
- Cada mapa se renderizó automáticamente en 3/4 y planta ortográfica (`Camera_TopDown`) en Blender 4.5, y después se cargó su `.glb` junto a `fondo_arcade.glb` en un servidor local + Playwright Chromium usando el shader real `PALETTE_SHADER` (`288 × 512`).
- La revisión cenital detectó y corrigió antes de cerrar:
  1. Los retornos *wireform* izquierdos descargaban en `x = 42` (*outlane*); se agregó una curva en S suave aterrizando en `x = 78` (dentro del *inlane* izquierdo, directo al flipper) y se reubicaron las flechas de *inlane*/*outlane* en `pinball_base.py`.
  2. En `mapa_03_espacio` se despejaron los 3 bumpers superiores derechos de `R2_RightHyperRamp`, se suavizó la horquilla superior y se oscureció el mosaico del piso a `#262b44` para resaltar los rieles.
  3. En `mapa_04_templo` se desvió la salida del puente hacia el *corkscrew* por delante de la rampa para eliminar cruces y se redondeó la curva superior del riel diagonal del altar.
- Finalmente se ensambló `Mapa3D/mapas/pack_3_mapas_comparativa.blend` colocando los 3 mapas lado a lado (`X = -2.75`, `0.0`, `+2.75 m`) con luces de estudio y viewport preconfigurado en `Material Preview`.

---

## 3D. Mapa 05 — Metrópolis Nocturna (`generar_mapa_05_nocturna.py`) y Contrato de Interacción

Construido en Blender `5.3.0` con **`.fbx` como formato prioritario** (`mapa_05_nocturna.fbx`, `3.15 MB`, `1078` mallas, `49` materiales, reimportación limpia verificada) manteniendo el mismo gabinete `400 × 760 px` (`S = 0.005 m`) y exportación simultánea a `.blend`, `.glb` y `mapa_05_nocturna_fisica.json`.

- **Contrato `zonas_interactivas` (`mapa_05_nocturna_fisica.json`):** extiende el esquema JSON sin romper compatibilidad con `exportar_fisica.py`, declarando `12` curvas 3D y `10` zonas interactivas (triggers, estados, desplazamientos y prefijos exactos de mallas animables en el `.fbx`).
- **Mecanismos 3D integrados:** entrada abierta al edificio Hotel → elevador panorámico de cristal → salida por la azotea al riel aéreo dorado (`R5_HotelElevator_ToRoofExit`); túnel subterráneo carmesí VUK → erupción por aro rojo superior (`R6_SubwayVUK_ToRedChute`); auto deportivo elevadizo sobre 4 columnas hidráulicas revelando rampa subterránea secreta (`R7_CarUnderground_ToGarage`); drop targets retráctiles en `Hazard_L1..4` y `Hazard_R1..3` con tapa articulada de bóveda (`R8_CrateVault_LockKickout`); medallón izquierdo como cañón giratorio con mira láser (`R9_LeftMedallion_CannonFeed`); poste central retráctil en `SHOOT AGAIN`; disco espiral giratorio; brazo desviador en manifold y kickback izquierdo.
- **Validación:** sonda `planck.js` de `200` lanzamientos (`9,794 s` simulados) con **`0` atorones**, `199/200` llegadas, `HotelRoof` `36/36`, `SubwayVUK` `61/61` y las 3 rampas pasivas activas; además de validación visual en `PALETTE_SHADER` Endesga 32 (Three.js).
- **Documentación dedicada:** todo el detalle de física, coordenadas, estados y animaciones está en [`mapas/MAPA_05_NOCTURNA_MECANICAS.md`](./mapas/MAPA_05_NOCTURNA_MECANICAS.md).

---

## 4. Cómo editar y regenerar mapas y fondo arcade

### A. Regenerar el mapa v3 original
```powershell
& "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --background `
  --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\generar_mapa_pinball.py"
```

### B. Regenerar el fondo 3D de la sala arcade (`PinReddit_EscenaArcade.blend` + `fondo_arcade.glb`)
```powershell
& "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --background --factory-startup `
  --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\generar_fondo_arcade.py"
```
- **Reglas clave del fondo arcade:** las texturas pixel art se guardan a PNG temporal antes de `img.pack()` para evitar buffers negros; los quads abiertos (`add_quad_uv`) preservan normales CCW (`recalc_normals=False`) para no ser descartados por `THREE.FrontSide`; al exportar el `.glb` se fusionan las piezas por material (`44` draw calls) y se limpia `Emission Color` en materiales con textura para compatibilidad directa con `juegoGemini.js`.

### C. Regenerar o crear nuevos mapas temáticos (`Mapa3D/mapas/`)
Cada script en `Mapa3D/mapas/` importa [pinball_base.py](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/pinball_base.py) y exporta de golpe `.fbx`, `.blend`, `.glb` y `_fisica.json`:
```powershell
$blender = "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
& $blender --background --factory-startup --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\mapas\generar_mapa_02_ciberciudad.py"
& $blender --background --factory-startup --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\mapas\generar_mapa_03_espacio.py"
& $blender --background --factory-startup --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\mapas\generar_mapa_04_templo.py"
& $blender --background --factory-startup --python "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\mapas\generar_mapa_05_nocturna.py"
```
- **Tolerancias físicas obligatorias en mapas nuevos** (diámetro de bola `20 px`):
  - Nunca dejar huecos entre `18` y `25 px` entre muros, postes o pilares; paso libre mínimo `>= 28 px`.
  - Mantener separación centro-a-centro `>= 66 px` entre *pop bumpers* (`r ≈ 17–18 px`).
  - Los retornos *wireform* deben terminar dentro de los *inlanes* (`x ≈ 78` izquierdo, `x ≈ 322` derecho, siempre por dentro de los divisores en `x = 62` y `x = 338`).
  - Conservar los nombres de nodos esperados por `mesaGemini.js` y `juegoGemini.js` (`Flipper_Left_*`, `Flipper_Right_*`, `Bumper_*_Skirt/GlowRing/CapBase`, `Chest_Center_*`, `Hazard_*`, `LaunchLane_Divider`, `Launch_OneWay_Axle`, `Pinball_LaunchLane`, `Kickout_OuterRing`).

---

## 5. Integración con Three.js / PinReddit (`pindungeon-daily`)

`mapa_05_nocturna` ya está integrado como mesa por defecto en `pindungeon-daily` (`mesaNocturna.js`, `mesa_nocturna.json`, `public/assets/mapa_05_nocturna.glb`), manteniendo compatibilidad 1:1 de origen `(0, 0, 0)` y escala (`1 px = 0.005 m` → `root.scale.setScalar(200)`) con `fondo_arcade.glb`:

1. **Actualizar el mapa 05 en la app tras editar `generar_mapa_05_nocturna.py`:** copiar `Mapa3D/mapas/mapa_05_nocturna_fisica.json` → `pindungeon-daily/src/client/pinball/mesa_nocturna.json` y `Mapa3D/mapas/mapa_05_nocturna.glb` → `pindungeon-daily/public/assets/mapa_05_nocturna.glb`.
2. **Rendimiento automático:** `juegoGemini.js` ejecuta `juntarFijas()` al cargar, fusionando mallas estáticas por material (`985 → 44` en `mapa_05_nocturna`) y dejando separadas paletas, blancos que destellan y `mallas_animables` de `zonas_interactivas` (`75 fps` en PC).
3. **Validar cambios de geometría antes de subir:** correr desde `pindungeon-daily/`:
   - `node herramientas/sim_gemini.mjs 200 nocturna` (atorones, empujones y alcance de rampas/portales);
   - `node herramientas/sonda_lanzador.mjs nocturna` (trayectoria según fuerza del lanzador);
   - `npm run build`, `npm run test:types`, `npm run lint` y `npm run build:itch` (paquete web independiente).
4. **Cámara para mostrar la sala arcade (`fondo_arcade.glb`):** la cámara actual de juego (`fov 29.5`, `(0, 980, 860)` → `(0, 0, 30)`) encuadra pegada a la mesa; si se integra el cuarto arcade usar `fov = 41`, `cam.position.set(9, 610, 1110)`, `cam.lookAt(9, 124, -310)`, `castShadow = false`, `receiveShadow = true` y `NearestFilter` en `m.map`.
