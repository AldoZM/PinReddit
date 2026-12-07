# Bitácora de Trabajo — PinReddit / Mapa3D

Registro cronológico de decisiones, iteraciones, correcciones visuales y hallazgos técnicos del mockup 3D de la pista de pinball.

---

## Sesión 1 — 21 de noviembre de 2026

### Contexto inicial
- **Ruta de trabajo:** `/Users/aldo/Documents/Codigo Abierto/PinReddit/Mapa3D/`
- **Archivo fuente de geometría:** `/Users/aldo/Downloads/index-2.html` (*PINDUNGEON Diario — Prototipo v3 · Mapa 1 Space Cadet clásico + Balcón elevado*, canvas `400 × 760`).
- **Herramienta 3D detectada:** Blender `5.2.2 LTS` en `/Applications/Blender.app/Contents/MacOS/Blender`.

### Iteración 1 — Mockup 3D Base (fiel a `index-2.html`)
- Se creó la carpeta `Mapa3D` y el script procedural [generar_mapa_pinball.py](file:///Users/aldo/Documents/Codigo%20Abierto/PinReddit/Mapa3D/generar_mapa_pinball.py).
- Se mapeó 1:1 la geometría `GEOM` y `walls` del canvas 2D (`400 × 760`) al espacio 3D de Blender (`2.00 m × 3.80 m`, escala `1 px = 0.005 m`, eje `+Z` hacia arriba).
- Se construyeron: gabinete, tablero con mosaico de losas, arco superior continuo, carril de lanzamiento con lanzador de resorte y 6 LEDs de *skill shot*, 3 *re-entry lanes*, 3 *pop bumpers*, 3 cofres verticales 3D, 6 *hazard targets*, banco de misión, 3 medallas, 4 *rebounds*, 2 *slingshots*, *kickout* derecho, divisores *inlane/outlane*, embudos a 24°, poste central, flippers cónicos, bola cromada, rampa izquierda elevada, balcón elevado (`Z = 64 px`) con agujero físico de caída y riel *wireform* de bajada al *kickout*.
- **Verificación visual (renders EEVEE) y correcciones aplicadas en Iteración 1.5:**
  1. Se ajustó la tangente final de la rampa izquierda para empalmar sin grieta con la diagonal del balcón.
  2. Se convirtió el tramo inferior de la rampa izquierda en rieles cromados abiertos con peldaños para dejar visibles las 3 runas verdes del banco de misión debajo.
  3. Se reemplazó el aro ovalado del agujero del balcón por un collarín en U que no se encimaba con el *rollover* central.
  4. Se separaron los *rebounds* inferiores (`y = 592`) de los *slingshots* (`y = 608..646`) para eliminar solapamiento.
  5. Se elevó el paso del *wireform* derecho para librar limpiamente el techo del chute (`y = 300`) antes de caer en el *kickout*.
- **Resultado:** `258` objetos (`254` mallas), `32` materiales, exportado y verificado mediante re-importación limpia del `.fbx`.

### Iteración 2 — Arquitectura Multi-Nivel, 5 Rieles y Detalles de Pinball
- **Feedback de Aldo:** *"Nada mal, quedó bien; ahora mete más rieles, trabaja la arquitectura y geografía de cómo están conformadas las pistas de pinball — rieles, segundos niveles y detalles."*
- **Ampliaciones implementadas:**
  - **Segundo nivel adicional (Nivel 2B — Cámara Elevada de la Cripta, `Z = 54`):** plataforma octogonal sobre 4 columnas góticas con rampa de acceso dedicada, jaula de *Multiball Lock* con aro superior abierto (mostrando bola cromada capturada), antorchas y desviador mecánico (*diverter*).
  - **Sistema completo de 5 rieles:**
    - `R1`: Rampa Izquierda → Balcón Norte (`Z = 66`).
    - `R2`: *Habitrail* de 4 alambres Balcón Norte → Kickout derecho.
    - `R3`: *Habitrail* cruzado sobre el tablero Cámara de la Cripta → *Inlane* Izquierdo.
    - `R4`: *Habitrail* derecho Cámara de la Cripta → *Inlane* Derecho.
    - `R5`: Puente Aéreo Cian (*SkyBridge*) conectando Balcón Norte con Cámara de la Cripta.
  - **Geografía y detalles de máquina de pinball:** brújula central de multiplicadores con 8 gemas, flechas luminosas de tiro (*shot arrows*), 2 *spinners* mecánicos, compuerta *one-way* de alambre en el carril de lanzamiento, riel guía interior cromado en el arco superior, respaldo de castillo con almenas/torres/vitrales, braseros encendidos, relieves 3D en los 3 bumpers (slime, calavera, murciélago), tuercas bellota en *slingshots*, *lockdown bar*, delantal esculpido con rejilla de drenaje, botones arcade laterales de flipper y 3 bolas cromadas en acción.
- **Verificación visual y pulido final (Iteración 2.5):**
  1. Se abrieron puertas físicas en la pared sur del Balcón Norte y en la pared norte de la Cámara de la Cripta para que el `R5_SkyBridge` conecte sin atravesar muros.
  2. Se cambió la corona del *Multiball Lock* de cilindro cerrado a un aro hueco (`CryptLock_CrownHalo`) para ver la bola atrapada desde arriba.
  3. Se reemplazó la cubierta dorada completa de las alas del delantal frontal por molduras únicamente en el borde inclinado.
- **Resultado:** `516` objetos (`512` mallas), `40` materiales, [PinReddit_Mapa3D_v3.fbx](file:///Users/aldo/Documents/Codigo%20Abierto/PinReddit/Mapa3D/PinReddit_Mapa3D_v3.fbx) (`1.9 MB`) y [PinReddit_Mapa3D_v3.blend](file:///Users/aldo/Documents/Codigo%20Abierto/PinReddit/Mapa3D/PinReddit_Mapa3D_v3.blend) (`516 KB`), abierto y verificado en Blender GUI.

### Hallazgos técnicos relevantes
- **Symlink de Blender en macOS:** Ejecutar `/Users/aldo/.local/bin/blender` falla al localizar el Python embebido (`ModuleNotFoundError: No module named 'encodings'`). Debe invocarse siempre el binario real `/Applications/Blender.app/Contents/MacOS/Blender`.
- **Blender 5.2.2 LTS API:** `Material.use_nodes` y `World.use_nodes` están deprecados (los nodos vienen activos por defecto); `Principled BSDF` usa `Emission Color` y `Emission Strength`.
- **Re-apertura de Blender GUI:** Usar `osascript` para cerrar Blender y abrirlo de inmediato puede generar una condición de carrera; es más confiable cerrar el proceso limpiamente antes de lanzar `open -a /Applications/Blender.app --args --python ...` y activar la ventana.

### Feedback para la siguiente sesión
- **Observación de Aldo:** La propuesta va muy bien, pero el centro se siente algo amontonado; en la siguiente sesión trabajaremos **rieles y volúmenes exteriores que salgan por fuera del mapa** para despejar el centro del tablero (ver [PROXIMA_SESION_RIELES_EXTERNOS.md](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/PROXIMA_SESION_RIELES_EXTERNOS.md)).

---

## Sesión 2 — 22 de noviembre de 2026

### Contexto y entorno
- **Ruta de trabajo (Windows 11):** `C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Mapa3D\` (rama `prueba-tecnica`).
- **Herramienta 3D detectada:** Blender `4.5.2 LTS` en `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`.
- **Integración paralela existente:** `exportar_fisica.py` importa `generar_mapa_pinball.py` para generar `mesa_gemini.json` hacia `pindungeon-daily/`. Todo el trabajo nuevo se construyó en scripts independientes para no alterar ni romper el flujo de `v3`.
- **Compatibilidad Blender 4.5 / 5.x:** Todos los scripts nuevos usan `ensure_nodes()` (solo activa `use_nodes = True` si `node_tree is None`) y detección dinámica del motor (`BLENDER_EEVEE_NEXT` en 4.5, `BLENDER_EEVEE` en 5.x).

### A. Entorno 3D de Sala Arcade Retro 80s/90s (`generar_fondo_arcade.py`)
- **Qué se hizo:** Se diseñó un cuarto arcade 80s/90s completo alrededor del gabinete hero de pinball (`PinReddit_Mapa3D_v3.blend`) para dar perspectiva real de sala arcade tanto en Blender como en Three.js (`288 × 512`, paleta **Endesga 32**), sin modificar `generar_mapa_pinball.py` ni afectar `exportar_fisica.py`.
- **Cómo se hizo:**
  - Se fijó el piso en `FLOOR_Z = -1.58 m` y se midió el encaje exacto contra los límites de `v3` (`X: -1.03..+1.12`, `Y: -2.05..+2.08`, `Z: -0.20..+0.54`) para construir la base inferior, puerta de monedas frontal (despejada del plunger) y 4 patas metálicas con regatones en `09_Arcade_Piso_y_Patas`.
  - Se generaron proceduralmente en Python puro (`bpy.data.images.new` + PNG temporal + `img.reload()` + `img.pack()` + filtro `Closest`) 12 texturas pixel art Endesga 32: alfombra cósmica tileable (`128 × 128`), 4 pantallas CRT únicas (`64 × 64`), backglass del pinball vecino (`64 × 48`), 4 marquees (`64 × 24`) y 2 pósters (`48 × 64`).
  - Se modelaron (`10_Arcade_Maquinas_Vecinas`) un pinball vecino izquierdo con backbox/DMD y flippers inclinados `±24°`, 8 gabinetes CRT verticales extruidos con silueta lateral auténtica de los 80s (`add_extruded_yz_profile` de 10 puntos + *T-molding*), máquina de garra central con peluches mate low-poly y 3 bancos cromados.
  - Se cerraron muros (`11_Arcade_Paredes_y_Neones`) con paneles acústicos, pilastras con neón vertical, rieles dobles cian/magenta para reforzar fuga de perspectiva, letreros 3D construidos por matriz bitmap `5 × 7` (`ARCADE`, `1UP`, marcianito verde), pósters enmarcados y vigas de techo restringidas a `Y > +3.0 m` para nunca obstruir cámaras superiores.
  - Se configuraron 3 cámaras (`12_Arcade_Camaras_y_Luces`): `Camera_Arcade_Mockup` (3/4), `Camera_Jugador_Arcade` (frontal jugable con sala + `ARCADE` arriba) y `Camera_Juego_ThreeJS` (réplica 1:1 de `juegoGemini.js`).
  - Se guardó [PinReddit_EscenaArcade.blend](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/PinReddit_EscenaArcade.blend) con las `467` piezas editables + emisión completa; luego, solo para exportar [fondo_arcade.glb](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/fondo_arcade.glb) (`571 KB`) y [PinReddit_FondoArcade.fbx](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/PinReddit_FondoArcade.fbx) (`343 KB`), se limpió el enlace emisivo en materiales con textura y se fusionaron las mallas por material en `bmesh` (`export_arcade_merged`) reduciendo a **`44` draw calls** (`10,666` triángulos) para mantener fluidez en móvil.
- **Hallazgos técnicos críticos resueltos al validar en Three.js real (`PALETTE_SHADER` Endesga 32):**
  1. **Texturas generadas en negro en Blender 4.5:** llamar `img.pack()` directo sobre `bpy.data.images.new()` empaquetaba buffers vacíos; resuelto guardando cada textura en PNG temporal, recargando y ejecutando `img.pack()`.
  2. **Backface culling en planos UV (`THREE.FrontSide`):** `bmesh.ops.recalc_face_normals()` volteaba quads abiertos (`add_quad_uv`: alfombra, pantallas CRT, marquees, backglass), dejándolos invisibles en Three.js; resuelto con `recalc_normals=False` y winding CCW explícito.
  3. **Compatibilidad con `juegoGemini.js` sin `emissiveMap`:** el loader actual copia `emissive` sin pasar `emissiveMap` a `MeshToonMaterial`, lo que blanquearía quads con textura emisiva; resuelto conservando emisión completa en el `.blend` y limpiando el enlace `Emission Color` en materiales con textura justo antes de exportar el `.glb`.
  4. **Encuadre de cámara en `juegoGemini.js`:** la cámara actual (`fov 29.5`, `(0, 980, 860)` → `(0, 0, 30)`) recorta pegada al tablero y apenas muestra fondo; para mostrar la sala arcade como en el mockup usar `fov = 41`, `cam.position.set(9, 610, 1110)`, `cam.lookAt(9, 124, -310)`, `far = 5000`.

### B. Pack de 3 Mapas Temáticos Originales (`Mapa3D/mapas/`)
- **Qué se hizo:** A partir de referencias de mesas reales (layout radial tipo John Wick, doble riel perimetral tipo Star Wars y jefe de esquina + riel diagonal tipo King Kong), se crearon 3 mapas de pinball 100% originales con temática arcade variada alineada a Endesga 32, centro despejado, gabinete `400 × 760` compatible 1:1 con `fondo_arcade.glb` y exportación lista para física y Three.js.
- **Cómo se hizo (`pinball_base.py` + 3 generadores independientes):**
  - Se extrajo un motor reutilizable en [pinball_base.py](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/pinball_base.py) (`MapBuilder`) que construye geometría `bmesh` y simultáneamente registra piezas sólidas y curvas 3D para exportar `*_fisica.json` en el formato exacto de `exportar_fisica.py`, además de `.blend` comprimido, `.glb` (solo mallas con nodos nombrados para flippers y destellos de `juegoGemini.js`) y `.fbx`.
  - Se integraron de fábrica en la base compartida los fixes `"Para Gemini"` de `pindungeon-daily/src/client/pinball/mesaGemini.js`: embudos tangentes a la cara superior de los flippers (`(62, 655) → (131.0, 680.3)` y simétrico), *slingshots* despejados (`>= 26 px` sin postes esquineros apretados), compuerta *one-way* `3 px` dentro del carril, bocas de rampa alejadas de muros exteriores y bumpers con separación `>= 66 px` entre centros.
  - **Mapa 02 — Ciber-Ciudad Neón** ([generar_mapa_02_ciberciudad.py](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/generar_mapa_02_ciberciudad.py)): abanico radial limpio de 5 tiros sobre medallón holo-neón central, rampa metálica en U central, domo ciber superior izquierdo, torre *lock* iluminada, dos *wireforms* apilados pegados al flanco derecho y *skyline* 3D neón en el respaldo (`301` mallas, `841 KB` GLB, `47` piezas física, `6` curvas).
  - **Mapa 03 — Estación Espacial Retro** ([generar_mapa_03_espacio.py](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/generar_mapa_03_espacio.py)): doble *wireform* exterior simétrico para máxima visibilidad central, anillo de hiperespacio con láseres en X, esfera orbital acorazada con trinchera cian, espiral helicoidal izquierda de `1.25` vueltas, crucero flotante sobre 4 escudos, 3 bumpers reactor despejados, rampa metálica larga derecha y puente orbital con radar (`257` mallas, `769 KB` GLB, `46` piezas física, `4` curvas).
  - **Mapa 04 — Templo Jungla** ([generar_mapa_04_templo.py](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/generar_mapa_04_templo.py)): escultura 3D del Gólem Guardián arriba-derecha sobre altar de 3 blancos, puente colgante con traviesas de madera, espiral *corkscrew* alrededor de tótem luminoso izquierdo, riel diagonal largo al *inlane* derecho, 3 bumpers tiki, rueda solar con arco de 7 gemas y pirámide escalonada con braseros (`276` mallas, `805 KB` GLB, `44` piezas física, `4` curvas).
  - **Comparativa en Blender:** se ensambló [pack_3_mapas_comparativa.blend](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/pack_3_mapas_comparativa.blend) cargando los 3 mapas lado a lado (`X = -2.75`, `0`, `+2.75 m`, `834` mallas) con luces de estudio y viewport en `Material Preview`.
- **Cómo se validó y qué se corrigió en iteración visual:**
  - Cada mapa se renderizó en Blender EEVEE (3/4 + planta ortográfica `Camera_TopDown`) y se probó cargando su `.glb` junto a `fondo_arcade.glb` en Playwright Chromium con el shader Endesga 32 real (`0` errores WebGL).
  - Correcciones detectadas en planta: (1) los retornos *wireform* izquierdos caían al *outlane* (`x = 42`), se curvaron en S hacia el *inlane* (`x = 78`, dentro del divisor `x = 62`) y se reubicaron las flechas de *inlane*/*outlane*; (2) en `mapa_03_espacio` se reubicaron los 3 bumpers superiores derechos, se suavizó la curva superior de `R2` y se oscureció el mosaico del piso a `#262b44`; (3) en `mapa_04_templo` se despejó la salida del puente hacia el *corkscrew* por delante de la rampa y se suavizó la horquilla superior del riel diagonal.

### Pendientes para la siguiente sesión
- Integrar `fondo_arcade.glb` y la carga dinámica de `mapa_02/03/04` en `pindungeon-daily/` (con prueba de cámara `Camera_Jugador_Arcade` vs cámara cerrada en celular).
- Correr `pindungeon-daily/herramientas/sim_gemini.mjs` sobre `mapa_02_ciberciudad_fisica.json`, `mapa_03_espacio_fisica.json` y `mapa_04_templo_fisica.json` para confirmar 0 atorones en simulación.
- (Opcional) Construir los otros 2 mapas de las referencias descargadas: **Mapa 05 — Mansión Fantasma** (grilla central + bolsillo de bumpers izq, layout tipo Addams Family) y **Mapa 06 — Arena Elemental** (abanico en V + orbe izq + arena central, layout tipo Pokémon).

---

## Revisión de Claude — 22 de noviembre de 2026

Notas para la siguiente sesión de Gemini/AGY en esta carpeta. La bitácora general está en `PinReddit/BITACORA.md`.

### Correcciones al entorno
- La máquina es **Windows 10** (19045), no Windows 11.
- **Usar el Blender de Steam, 5.3.0:** `C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe` (Aldo lo prefiere y se actualiza solo). El 4.5.2 de `Program Files` no sirve para `generar_mapa_pinball.py`: sus materiales nuevos no traen nodos y truena en `make_mat`.
- **Para mostrarle algo a Aldo** (una carpeta, un render, un `.blend` en Blender): `powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\aldo-\.gemini\abrir.ps1 "<ruta>"` (con `-Con "<blender.exe>"` para Blender). Los comandos de AGY corren en un escritorio oculto de Windows; con `Invoke-Item` o `Start-Process` no se ve nada. Solo está abierto si responde `ABIERTO:`.

### Propiedad intelectual: obligatorio antes de entregar
Las reglas del hackathon piden material propio ("original work product", sin violar derechos de terceros). Las referencias de los mapas 02–04 son mesas comerciales con licencia (The Addams Family, King Kong, John Wick, Pokémon, Star Wars).
1. Quitar de los generadores y de esta bitácora las frases "tipo John Wick", "tipo Star Wars: Fall of the Empire", "tipo King Kong: Myth of Skull Island" (y similares). El diseño debe sostenerse solo.
2. **No hacer los mapas 05 y 06 "tipo Addams Family" ni "tipo Pokémon".** Si se hacen más mapas, que partan de ideas propias (el calabozo de PinDungeon), no de una mesa comercial.
3. **Fondo de arcade:** cambiar por arte original el marciano de neón (`invader_grid` es el sprite del cangrejo de Space Invaders pixel por pixel), la pantalla `draw_crt_maze` (personaje amarillo con boca + fantasmas rosa, cian y naranja = Pac-Man) y las filas de marcianos de `draw_crt_space` (Space Invaders).

### Trampas del mockup v3 (`generar_mapa_pinball.py`) que hay que corregir en el generador
Se encontraron con la sonda de física (`pindungeon-daily/herramientas/sim_gemini.mjs`) y hoy están parchadas solo en la física (`AJUSTES` y `RELLENOS` de `mesaGemini.js`). Los mapas 02–04 ya integran 1–6; conviene revisar 7–9 también en ellos:
1. `R1_Pillar_4` (46, 212) deja 19.5 px con el muro izquierdo para una bola de 20.
2. Techo del chute derecho (`RightChute_RoofWall`) plano: la bola se queda encima.
3. Embudos terminados en el centro del eje de la paleta (escalón de 5 px).
4. Postes de las esquinas de los slingshots: 18.5 px con el divisor del inlane.
5. Esquina de abajo de los slingshots a 20 px del embudo.
6. Compuerta del carril pegada al poste del divisor.
7. Bolsa sin salida entre los hazards derechos (x 339), el divisor (x 362) y el techo del chute (y 300): 23 px, abierta solo arriba.
8. La entrada de la rampa izquierda queda encima del pasillo izquierdo (13.5 px entre el muro y el costado de la rampa).
9. Los rieles 3 y 4 salen 2 px más arriba que la cubierta del lock.

### Alcance de los tiros (para diseñar bocas de rampa)
Medido con la física de PinDungeon: los tiros de la paleta izquierda salen entre **46° y 119°** (90° = vertical, más de 90° = hacia la izquierda) y los de la derecha entre **66° y 134°**, a 500–1050 px/s. La boca de la rampa del balcón del v3 pide 114° desde la izquierda y 149° desde la derecha: casi nunca se alcanza. Las bocas deben quedar dentro de esos ángulos, medidos desde el eje de la paleta.

### Orden sugerido
1. Generalizar el cargador de física de `pindungeon-daily` (hoy busca los nombres de curvas del v3: `ramp1_ctrl`, `crypt_ramp_ctrl`, `R2_...`) y pasar los mapas 02–05 por la sonda.
2. Corregir la propiedad intelectual (arriba) antes de la entrega final a Devpost.
3. Decidir con Aldo cuál mapa es la mesa propia y si el fondo de arcade se usa (con la cámara del juego casi no se ve; abrirla le quita espacio a la mesa en el celular).

---

## Sesión 3 — 22 de noviembre de 2026 (Mapa 05: Metrópolis Nocturna, Zonas Interactivas y flujo `.fbx`)

### Contexto y decisiones de Aldo
- **Entorno verificado:** Windows 10, **Blender `5.3.0` de Steam** (`C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`).
- **Formato principal:** Aldo indicó trabajar con archivos **`.fbx`** como entregable prioritario (manteniendo `.blend`, `.glb` y `_fisica.json` sincronizados desde el mismo script).
- **Objetivo:** construir un mapa 3D replicando con alta fidelidad la fotografía de referencia entregada en el portapapeles (sin rostros ni textos con copyright), afinar a detalle la zona superior, integrar zonas interactivas donde la bola interactúe físicamente con edificios y mecanismos del entorno, y documentar toda la física e interacción en un `.md` técnico.

### Qué se hizo (`Mapa3D/mapas/generar_mapa_05_nocturna.py`)
1. **Iteración 1–2 — Replicación 1:1 del layout y calibración Endesga 32:**
   - Se rectificó la fotografía de referencia a una grilla calibrada `400 × 760 px` compatible 1:1 con `pinball_base.py` y `fondo_arcade.glb` (bounds exactos `(-1.067, -2.287, -0.2)` → `(1.158, 2.08, 0.67)`).
   - Se centró el tablero jugable en `CX_PLAY = 191.0` (`Wall_Left = 20`, `LaunchLane_Divider = 362`) con inlanes/outlanes simétricos (`>= 27 px` y `>= 32 px`), embudos tangentes exactos a flippers en `(119, 666)` y `(263, 666)` y delantal esculpido con doble borde neón rosa/blanco, katanas cruzadas, escáner, moneda y botón verde en la *lockdown bar*.
   - **Hallazgo de shader (`PALETTE_SHADER` Endesga 32 + EEVEE AgX):** materiales con `Base Color` brillante + `Emission Strength > 1.3` desaturaban a pastel en AgX y cuantizaban rojos/verdes a café/beige en Three.js al sumarse `diffuse + emissive`. Resuelto con base oscura saturada (`crimson`/`darkgreen`/`purple`) + emisión pura moderada (`0.85–0.95`) y metales `metallic = 0.48–0.62` para conservar plata brillante tanto en EEVEE como en `MeshToonMaterial`.
2. **Iteración 3 — Refinamiento intensivo de la zona superior (`y = 0..320`):**
   - Skyline Art-Deco denso con 12 torres angostas atrás y bloques angulados/escalonados rellenando ambas esquinas superiores con contornos neón verde y cero *clipping* sobre la rampa en U.
   - Galería superior izquierda con 3 aros rojos inclinados (`34°`), chute metálico oscuro y puente diagonal azul/rosa sobre el disco espiral rojo de 6 anillos; banco inclinado de 4 blancos sobre plataforma carmesí + riel azul eléctrico con LEDs.
   - Rampa metálica central en U asimétrica rodeando la torre hotel; torre hotel con fachada curva blanca escalonada en 3 niveles + azotea mansard cobre/esmeralda con 4 linternas ámbar + toldo piramidal y columna dorada de 6 monedas; pista curva superior derecha multicarril esmeralda/cromo y manifold de acero con 5 dedos cromados.
3. **Iteración 4 — 10 Zonas Interactivas + Documentación Técnica (`MAPA_05_NOCTURNA_MECANICAS.md`):**
   - **Edificio Hotel (`hotel_lobby_elevador`):** corredor abierto de `28 px` y puertas dobles (`Hotel_Door_Left/Right`) en `(257, 194)`, cubo panorámico vertical de elevador de cristal con cabina móvil (`Hotel_ElevatorCar_*`) visible desde el frente y salida por compuertas penthouse en la azotea (`Z = 81`) hacia un riel aéreo dorado (`R5_HotelElevator_ToRoofExit`) directo al manifold derecho.
   - **Túnel Subterráneo VUK (`subway_vuk_galeria_roja`):** boca en callejón carmesí `(148, 226)` que dispara la bola bajo el tablero y la saca por el aro rojo central superior bajando por el chute metálico (`R6_SubwayVUK_ToRedChute`).
   - **Auto Elevadizo + Túnel Secreto (`car_hydraulic_lift_tunnel`):** chasis articulado (`Car_BashBody_*`) sobre 4 columnas hidráulicas (`Car_LiftPillar_*`) que al recibir 3 impactos se eleva `+16 px` destapando una rampa subterránea cian hacia el túnel de garaje (`R7_CarUnderground_ToGarage`).
   - **Drop Targets Retráctiles + Bóveda Caja de Armas (`armory_crate_vault` y `bank4_retractable_shortcut`):** ranuras empotradas en el piso para `Hazard_R1..3` y `Hazard_L1..4`; al bajar los 3 de la caja se abre la tapa articulada (`Crate_HingedLid_*`) sobre pistones hidráulicos dorados exponiendo la cuna magnética de Multiball Lock (`R8_CrateVault_LockKickout`).
   - **Medallón Izquierdo Cañón Giratorio (`left_medallion_cannon`):** torreta plateada sobre rodamiento cian en `(48, 434)` con doble riel cromado, émbolo solenoide, mira láser cian, canal alimentador desde el domo y curva `R9_LeftMedallion_CannonFeed`.
   - **Poste Central Retráctil (`center_popup_save_post`):** poste *Ball Save* (`CenterPost_PopUp_*`) dentro de casquillo cromado en `(191, 686)` dentro del medallón `SHOOT AGAIN`.
   - Además: disco espiral giratorio (`RedDisc_Rotor_*`), brazo desviador articulado con LEDs de ruta en el manifold (`Manifold_DiverterArm`), visor cian en el domo plateado y kickback láser retráctil en el outlane izquierdo (`LeftOutlane_KickbackPlunger`).
   - Todas las zonas quedaron exportadas en `zonas_interactivas` dentro de `mapa_05_nocturna_fisica.json` y especificadas en [MAPA_05_NOCTURNA_MECANICAS.md](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/MAPA_05_NOCTURNA_MECANICAS.md).

### Validación técnica y correcciones de física
- **Reimportación `.fbx` limpia (Blender 5.3.0):** [mapa_05_nocturna.fbx](file:///C:/Users/aldo-/OneDrive/Documentos/CodigoAbierto/PinReddit/Mapa3D/mapas/mapa_05_nocturna.fbx) (`3.15 MB`) → **`1078` mallas**, **`49` materiales**, `2` cámaras, `3` luces, escala y rotación intactas.
- **Sonda `planck.js` (`200` lanzamientos):**
  - Trampas detectadas y corregidas en el generador durante las pruebas: (1) `Outlane_Guide` dejaba `19.2 px` con el divisor del inlane (`(50, 640)`) → pasado a visual alineado al `Apron_Wing` (`>= 32 px` libres); (2) grieta de `17–22 px` entre `Guide_RightRamp_Outer` / `Medal_3` y `LaunchLane_Divider` en `(350, 310)` → reemplazada por deflector limpio `RightCoins_WallDeflector` flush con `x = 359`; (3) grieta de `13.5 px` entre `Guide_LeftOrbit` y el costado de `R1` → cerrada con isla sólida `Guide_LeftOrbit_Island`.
  - **Medición final (`200` lanzamientos, `9,794 s` simulados):** `199/200` llegan a la mesa, **`0` atorones**, `22` empujones automáticos, `R1_Dome` `98/210`, `R2_CenterU` `113/191`, `R3_Right` `45/116`, **`HotelRoof` `36/36`**, **`SubwayVUK` `61/61`**, `364` bumpers, `2987` slingshots, `1319` blancos.
- **Validación Three.js e integración en `pindungeon-daily`:** capturado en Playwright Chromium con `PALETTE_SHADER` (`0` errores WebGL) e integrado por Claude Code en `pindungeon-daily` como mesa por defecto (`mesaNocturna.js`, `mesa_nocturna.json`, `mapa_05_nocturna.glb`, `juntarFijas()` fusionando `985 → 44` mallas fijas a `75 fps`). Ya corren las 3 rampas, desviador del manifold, portal del hotel, portal del metro, vallas en outlanes y luces dinámicas; faltan las otras 8 zonas documentadas en `MAPA_05_NOCTURNA_MECANICAS.md`.
- **Hallazgos de juego en `pindungeon-daily` para la siguiente iteración de geometría:**
  1. `sonda_lanzador.mjs nocturna` detectó drenaje directo al centro tras el lanzamiento porque la bola baja rápido por el costado izquierdo (`x ≈ 34`) y `LeftMedallion_WallGuard` la desvía al centro; se decidirá entre reangular `LeftMedallion_WallGuard` o activar el poste central retráctil (`center_popup_save_post`) al inicio de cada bola.
  2. `sim_gemini.mjs 200 nocturna` registró `30` empujones automáticos en `(270, 280)` (cara superior de `Medal_2` / borde de `HotelCoins`); conviene inclinar o reubicar ese blanco.
- **Nota de IP:** `mapa_05_nocturna` no incluye rostros ni logotipos comerciales, pero replica fielmente el layout de una mesa comercial existente; antes de la entrega final al hackathon de Devpost conviene variar distribución/tema si se usa como mesa de entrega.

---

## Revisión de Claude — mapa 05 "Metrópolis Nocturna" (22 de noviembre de 2026, noche)

El mapa 05 ya se juega en `pindungeon-daily` (es la mesa por defecto). Detalle en `PinReddit/BITACORA.md`, secciones 10 a 12. **El generador, el JSON y `MAPA_05_NOCTURNA_MECANICAS.md` no se tocaron**; Claude trabaja solo en `pindungeon-daily`.

### Cómo se usa lo que generas
- La app lee **copias**: `mapa_05_nocturna_fisica.json` → `pindungeon-daily/src/client/pinball/mesa_nocturna.json` y `mapa_05_nocturna.glb` → `pindungeon-daily/public/assets/mapa_05_nocturna.glb`. Si regeneras el mapa, avisa para volver a copiarlas.
- El cargador (`mesaNocturna.js`) usa los nombres de `curvas` y los `id` de `zonas_interactivas` tal como están; **no les cambies el nombre** sin avisar.
- Las mallas que no se mueven ni destellan se juntan por material al cargar (de 985 a 44). Se quedan sueltas las de `Flipper_*`, las que destellan (`Bumper_*_GlowRing/CapBase`, `Hazard_*`, `Chest_Center_*`, `Medal_*`) y **todas las que listes en `mallas_animables`**: si una zona necesita mover una malla, tiene que estar en esa lista.

### Lo que ya funciona
Física base, las 3 rampas con paredes y tapa en V, el desviador del manifold, el portal del hotel (R5) y el del metro (R6). Las demás zonas (auto, bóveda, banco de 4, cañón, poste salvador, disco, kickback, spinner) faltan.

### Agregado solo en el código (no está en el generador)
- **Vallas de los outlanes:** barras de neón inclinadas de (23.5, 506) a (55.4, 520) y de (359, 506) a (326.6, 520), en px del tablero. Aguantan 2 pasadas por bola. Si quieres hacerlas en el modelo, usa esas medidas.

### Hallazgos de la sonda para corregir en el generador
1. **El lanzamiento drena al centro.** La bola sale del carril, da la vuelta por la órbita de arriba, baja muy rápido por el costado izquierdo (x 34) y `LeftMedallion_WallGuard` ([23.5, 408] → [54, 434] → [54, 464] → [23.5, 480]) la desvía con fuerza hacia el centro, directo entre las paletas. Sin tocar las paletas se pierden de 3 a 20 de cada 20 lanzamientos en 6 s (en el mapa de Gemini, 0). Bajar la fuerza no lo arregla. Hay que suavizar el ángulo de ese protector para que la bola baje al inlane izquierdo o al slingshot en vez de cruzar la mesa.
2. **Algo plano en (270, 280):** la bola se queda quieta ahí; 30 empujones automáticos en 12 000 s simulados. Revisar qué pieza hay en ese punto (cerca de la boca de `R3_RightTowerRamp` y su pared) y darle pendiente.
3. Tu medición del `.md` (199/200 a la mesa, 0 atorones) se confirmó con nuestra sonda: **0 atorones**.

### Propiedad intelectual
Tu sesión 3 dice que el mapa 05 replica fielmente el layout de una mesa comercial a partir de una foto, y el tema (hotel con elevador, auto deportivo, bóveda de armas) se parece a **John Wick**. Para la entrega hace falta un acomodo y un tema propios (el calabozo de PinDungeon, por ejemplo). Lo que ya funciona en el código (rampas con paredes, desviador, portales, vallas, zonas) se puede reusar en un mapa nuevo si conserva los mismos nombres de curvas y zonas.

---

## Sesión 4 — 4 de diciembre de 2026 (Mapa 06: Gran Piano / Sala Sinfónica — 100 % Original)

### Contexto y objetivo
- **Entorno verificado:** Windows 10, **Blender `5.3.0` de Steam** (`C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`).
- **Objetivo:** diseñar y construir una pista 3D 100 % original con temática de **piano (instrumento musical)** (`mapa_06_piano`), sintetizando la arquitectura moderna de flujo alto de las 2 referencias de tablero descargadas (abanico central limpio, doble *wireform* perimetral, rampa lateral derecha emblemática, rampa espiral superior izquierda, monumento 3D en esquina superior derecha, bolsillo superior de 3 bumpers y arco semicircular luminoso de 8 luces sobre los flippers), sin copiar IP ni layout 1:1.

### Qué se hizo (`Mapa3D/mapas/generar_mapa_06_piano.py` + `MAPA_06_PIANO_MECANICAS.md`)
1. **Arquitectura 3D temática de Gran Piano (`554` mallas, `34` materiales Endesga 32):**
   - **Respaldo monumental:** órgano de tubos de sala sinfónica (`21` tubos dorados/cromados en simetría catedralicia), caja de caoba y telones laterales de terciopelo carmesí.
   - **Esquina superior derecha:** escultura 3D orgánica de **Gran Piano de Cola abierto** (`Z = 32..96`), arpa dorada con 8 cuerdas cromadas, teclado 3D de 11 teclas blancas + atril con partitura y tapa elevada sobre puntal de latón (`Z = 72..96`) para que `R2_GrandHarpCenterRamp` pase limpia por debajo de la tapa sin recortes.
   - **3 Rampas + 3 Wireforms de Pentagrama** (100 % compatibles con `mesaAGY.js` y `zonas_interactivas`):
     - `R1_TrebleSpiralRamp` → Domo dorado de Clave de Sol / Gramófono (`(76, 118)`) → `R1_LeftStaffWireform` al inlane izquierdo.
     - `R2_GrandHarpCenterRamp` (terciopelo carmesí con cuerdas doradas) → bajo la tapa del Gran Piano → `R2_CrossSymphonyWireform` cruzando en diagonal el tablero superior apilado sobre `R1` → inlane izquierdo.
     - `R3_KeyboardFlankRamp` (emblemática **rampa-teclado de piano 3D** con teclas blancas de marfil y negras de ébano en patrón real `2-3` por octava) → `R3_RightKeyboardWireform` al inlane derecho (+ `R4_ResonanceVUK_ToRightInlane` apilado debajo para futuro VUK).
   - **Bolsillo superior y centro despejado:** deflector superior izquierdo flush (`UpperArch_BumperFeed`) canalizando lanzamientos sobre `>32 px` libres hacia 3 carriles musicales (`DO-MI-SOL`) y 3 pop bumpers de martillo (`>=68 px` entre centros); bancos laterales flush contra muros (`Hazard_L1..4` de 4 teclas izq, `Hazard_R1..3` de 3 pedales/sostenidas der, `Chest_Center_1..2` flush, spinner metrónomo y scoop de resonancia); centro con silueta incrustada de piano de cola + cuerdas + medallón de nota + teclado de 1 octava + arco de 8 notas luminosas + abanico crescendo `2X–5X`; delantal con partitura, 3 pedales de latón, mini teclado, flippers de marfil, émbolo abierto (`plunger3d.js`) y `Cabinet_SideRail_R` oscuro (`ledsRiel.js`).
2. **Iteración física + visual (v1 → v4) validada:**
   - **Arreglos físicos detectados por sonda `planck.js`:** (a) bajar `UpperLane_Divider_1..2` de `y = 24` a `y = 46` + añadir `UpperArch_BumperFeed` (subió bumpers de `204` a `939` y abrió órbita superior); (b) eliminar blancos flotantes entre bocas de rampa y ajustar `RightUpper_ConductorPodium` para abrir `>=33 px` con `R3` (eliminó `4,356` empujones en `(320, 270)`); (c) iniciar `Divider_Inlane_Left/Right` en `y = 556` y activar `CenterPost_Rubber` en `(191, 686)` (`r = 5.4`, como en mapas 02–04), bajando empujones totales de `280` a `17` en `12,000 s` y subiendo supervivencia de lanzamiento sin paletas a `216/220` (`98.2 %`).
   - **Arreglos visuales Endesga 32 (`PALETTE_SHADER`):** elevar tapa del Gran Piano sobre `R2` (cero clipping), borde dorado grueso (`r = 1.95`) en la tapa, emisión carmesí (`0.34`) en terciopelo de `R2`/medallón y calibración de verde/naranja en el arco de 8 notas.
3. **Mediciones finales verificadas:**
   - **Reimportación `.fbx` limpia (Blender 5.3.0):** `mapa_06_piano.fbx` → `554` mallas, `34` materiales, `2` cámaras, `3` luces, bounds exactos `(-1.067, -2.287, -0.2)` → `(1.158, 2.08, 0.613)`.
   - **GLB:** `mapa_06_piano.glb` (`1,342.8 KB`), `47` piezas física, `7` curvas, `7` `zonas_interactivas`.
   - **Sonda `planck.js` (`MesaGemini` + `leerMesaAGY`, `12,000 s`):** `163/163` llegadas, **`0` atorones**, `17` empujones (solo por `Relleno_OutlaneDerecho` legado de `mesaAGY.js`), `R1` `164/271`, `R2` `116/198`, `R3` `192/276`, `939` bumpers, `2,441` slingshots, `1,430` blancos.
   - **Sonda lanzador (`0.0..1.0`, `6 s` sin paletas):** `19–20/20` en todas las fuerzas (`20/20` en `0.7..1.0`, `0` outlanes).
   - **Three.js `PALETTE_SHADER` (`288×512` + `fondo_arcade.glb`):** `0` errores WebGL, encaje 1:1 con la sala arcade.
   - **Documentación dedicada:** [`mapas/MAPA_06_PIANO_MECANICAS.md`](./mapas/MAPA_06_PIANO_MECANICAS.md).
4. **Pack de 3 Opciones Comparativas del tema Piano — Upgrade Nivel Pinball Pro (`piano_pro_kit.py` + 3 generadores):**
   - **Feedback de Aldo:** *"Se ven muy vacios, agregale mas rampas y mas cosas porque si esta muy simple las pistas"*.
   - **Mejora estructural aplicada a las 3 opciones (`piano_pro_kit.py`):** se escaló cada mesa de 3 a **4 rampas jugables + 5 wireforms apilados** (`9` curvas en `_fisica.json`), arcos de entrada con focos marquee y costillas estructurales, 2do nivel con balcones/escenarios elevados, plásticos temáticos en capas sobre postes hexagonales cromados, domos flasher, *manifold* cromado de 5 dedos, doble spinner mecánico, constelaciones de inserts de tiro y utilería musical 3D para eliminar zonas vacías sin sacrificar flujo físico (`>= 69 px` entre finales de rampa para lectura 100 % automática en `mesaAGY.js`).
   - **Opción 1 Pro — `mapa_06_piano_v1_sinfonico`** (sincronizado en `mapa_06_piano.*`, [`generar_mapa_06_piano.py`](./mapas/generar_mapa_06_piano.py)): Gran Piano de Concierto Clásico — órgano de 21 tubos + **Puente Organ Loft (`Z = 66`)** + **Balcón Conservatorio (`Z = 44`)** con Domo Gramófono + Gran Piano abierto (`Z = 32..102`) + 4 rampas (`R1` Espiral, `R2` Arpa Carmesí, `R3` Puente Organ Loft, `R4` Rampa-Teclado 2 octavas) + 5 wireforms + apliques, focos y plásticos en capas (`739` mallas, `35` materiales, `0` atorones en `12,000 s`, `220/220` (`100 %`) lanzador, `R1 197/295`, `R2 114/181`, `R3 126/184`, `R4 212/285`).
   - **Opción 2 Pro — `mapa_06_piano_v2_jazz`** ([`generar_mapa_06_piano_v2_jazz.py`](./mapas/generar_mapa_06_piano_v2_jazz.py)): Club de Jazz Neón — letrero 3D `JAZZ` + torres de reflectores + **Balcón DJ Vinilo (`Z = 44`)** sup-izq + **Escenario Piano Vertical Jazz (`Z = 42..82`)** sup-der + 4 rampas (`R1` espiral → wireform S-zig-zag cromado, `R2` Jazz Sky Loop → wireform cruzado dorado, `R3` Cymbal Arena Chute rodeando 3 bumpers címbales, `R4` mega rampa-teclado vertical de 2.5 octavas `y = 370→134` → triple cascada derecha) + 2 teclados cruzados en X + diamantes V + arco EQ (`618` mallas, `29` materiales, `0` atorones, `218/220` (`99.1 %`) lanzador, `R1 233/324`, `R2 121/165`, `R3 127/178`, `R4 200/314`).
   - **Opción 3 Pro — `mapa_06_piano_v3_mecanico`** ([`generar_mapa_06_piano_v3_mecanico.py`](./mapas/generar_mapa_06_piano_v3_mecanico.py)): Interior del Gran Piano / Lutier — tabla armónica con 12 cuerdas diagonales y 2 rosetones + clavijero de 16 clavijas + **Gran Metrónomo Piramidal (`Z = 32..118`)** con péndulo y campana + **Balcón Diapasón (`Z = 44..100`)** + 10 martillos de fieltro rojo + lira dorada flotante + 4 rampas (`R1` rampa de listones → **hélice corkscrew 3D de 1.15 vueltas** en latón, `R2` puente sobre martillos → wireform diagonal alto, `R3` Pinblock Sky Ramp `Z = 66`, `R4` rampa-teclado lutier → triple cascada derecha) + Bumper Gong Resonador izq con 5 LEDs + escalera de 7 peldaños Tempo + arco curvo de 11 teclas (`676` mallas, `32` materiales, `0` atorones, `220/220` (`100 %`) lanzador, `R1 188/338`, `R2 126/198`, `R3 175/241`, `R4 193/312`, `1,236` bumpers).
   - **Comparativa en Blender:** [`pack_3_piano_comparativa.blend`](./mapas/pack_3_piano_comparativa.blend) con las 3 opciones Pro lado a lado (`X = -2.75`, `0`, `+2.75 m`), todas con reimportación limpia de `.fbx` verificada en Blender `5.3.0` y render Endesga 32 (`PALETTE_SHADER` `288×512`, `0` errores WebGL).

## Sesión del 6 de diciembre: pulido de GRAND PIANO

Diseño en `docs/superpowers/specs/2026-12-06-pulido-mesa-piano-design.md` y plan en `docs/superpowers/plans/2026-12-06-pulido-mesa-piano.md`. Lo hizo Claude en el generador (`Mapa3D/mapas/generar_mapa_06_piano.py`), a pedido de Aldo.

- **Lo hecho (puntos 1 a 8 de la revisión):**
  - un solo alambre por lado: `R2`, `R3` y el VUK regresan por el alambre de `R4` a la derecha y del lado izquierdo queda solo `R1`;
  - los tres bumpers quedan fuera de la sombra de la rampa `R2`;
  - la tapa del Gran Piano cubre solo la parte trasera, en caoba con borde dorado, y el atril quedó bajo para no tapar el arpa;
  - se quitaron las columnas de luces de los lados;
  - la flecha del banco de pedales es espejo de la izquierda, en rosa;
  - un color por rampa: R1 cian, R2 rojo, R3 magenta y rosa, R4 dorado.
- **Cambio de ruta (aviso para Aldo):** `R2` ahora devuelve la bola por el carril derecho y ya no por el izquierdo. Los rieles avanzan por gravedad y la vuelta por arriba subía y frenaba la bola.
- **Bolsillo arreglado:** `Chest_Center_1` subió de `y = 274` a `250`. Junto a la tapa de la boca de `R4` formaba una V de 17.5 px donde la bola (20 px) se quedaba quieta: pasó de 33 empujones automáticos en la base a 1.
- **Revisión nueva:** `Mapa3D/mapas/revisar_vista_piano.py` lanza rayos desde la cámara del juego y revisa bumpers, arpa, teclas, alambres por zona, tramos comunes y nombres animados: 12 de 12.
- **Verificación:**
  - 148 de 148 pruebas unitarias, `tsc`, `eslint`, `npm run test:fisica` y `npm run build`;
  - `sim_gemini.mjs 150 piano`: 0 atorones; r1 117, r2 60, r3 65, r4 124 y vuk 53 (la base era 81, 46, 48, 85 y 62); bumpers 329 (base 210);
  - `sonda_lanzador.mjs piano`: 219 de 220;
  - miniatura `public/assets/mesas/piano.png` regenerada.

## Sesión del 6 de diciembre (tarde): palco del Gran Piano

Aldo pidió un segundo piso como el de Space Cadet: algo llamativo donde se sumen puntos. Se tomó la idea, no la mesa. Diseño en `docs/superpowers/specs/2026-12-06-palco-piano-design.md` y plan en `docs/superpowers/plans/2026-12-06-palco-piano.md`; lo hizo Claude.

- **Dónde:** primero se puso arriba, sobre el Gran Piano. Al ver las capturas, Aldo lo pidió en el costado para que arriba no quedara saturado. Quedó como un palco de teatro en el muro izquierdo, a media mesa, con parapeto dorado, 3 lámparas, postes y telón.
- **Quién llega:** la rampa azul (R1), por su alambre del muro, y la rampa roja (R2), que cruza bajo la tapa del piano y baja por debajo del puente del órgano hasta el domo de R1. La rampa del órgano (R3) vuelve a bajar por la derecha.
- **Puntos:** cada llegada da 3,000 y prende una lámpara ("BALCONY 1/3"); la tercera da **SYMPHONY!** de 15,000. Las lámparas se conservan entre bolas y se apagan al empezar otra partida. La salida al carril izquierdo da 500.
- **Música:** una llegada al palco cuenta una vez para el arco de 8 notas, y la salida toca la melodía de la rampa que trajo la bola.
- **Motor compartido:** el lock de `fisicaGemini.js` se volvió configurable por mesa; la cripta de Gemini da exactamente los mismos números que antes (comparado contra la versión en git).
- **Verificación:**
  - 154 de 154 pruebas unitarias, `tsc`, `eslint`, `npm run test:fisica` (con la prueba nueva `prueba_palco.mjs`) y `npm run build`;
  - `sim_gemini.mjs 150 piano`: 0 atorones; 158 llegadas al palco (r1 99, r2 59), 52 SYMPHONY, 0 reintentos; r3 68, r4 109 y vuk 53; bumpers 313;
  - `sonda_lanzador.mjs piano`: 219 de 220; revisión de cámara 17 de 17;
  - miniatura del menú regenerada.

## Sesión del 6 de diciembre (noche): pulido de las otras cinco mesas, parte 1 (juego)

Aldo pidió pulir las demás mesas. Diseño en `docs/superpowers/specs/2026-12-06-pulido-cinco-mesas-design.md`; lo hizo Claude.

- **Diagnóstico:** capturas desde el juego, `sim_gemini.mjs 150` y `sonda_lanzador.mjs` por mesa, más un escáner nuevo de bolsas: suelta una bola quieta en una cuadrícula y anota dónde se queda en reposo (está en el scratchpad de la sesión, no en el repo).
- **Causa común:** rendijas más angostas que la bola (20 px) entre dos piezas, o caras de arriba planas. Muchas rendijas se forman entre una pieza del generador y las paredes o la tapa en V que el juego calcula para cada rampa (`paredesDeRampa`, `tapaEnV` en `mesaGemini.js`).
- **Arreglos (en los generadores):**
  - `pinball_base.py`: `add_bank_cap` (cuña sobre el banco de blancos de un costado) y `add_roof` (techo en pico sobre una pieza de tapa plana).
  - Ciudad neón, estación espacial y templo: cuñas sobre los bancos `Hazard_L` y `Hazard_R`; techos sobre `ShieldBank_Back`, `Golem_Pedestal` y `TowerLock_Base`; en la ciudad neón, la bóveda y sus 3 blancos 8 px a la izquierda y una cuña entre la guía de la órbita y la rampa izquierda.
  - Ciudad nocturna: la isla de la órbita izquierda y la isla del coche con pico sobre la tapa de su rampa; `Medal_2` y `Medal_3` movidas para dejar 22 px o más.
  - Gemini (`Mapa3D/generar_mapa_pinball.py`, que ahora se regenera con el `.blend`, `blend_a_glb.py` y `exportar_fisica.py`): techos sobre las columnas de blancos y cuñas junto al pilar del balcón y al pilar de la cripta.
- **Empujones automáticos en 150 bolas:** ciudad nocturna de 120 a 0, templo de 103 a 1, estación espacial de 48 a 0, Gemini de 22 a 5 y ciudad neón de 19 a 0. Las rampas y bumpers bajaron un poco en algunas mesas porque antes cada empujón lanzaba la bola hacia arriba (con 400 bolas: rampa 1 del templo 34 % de sus toques).
- **Sin arreglar, esperando a Aldo:**
  - El lanzador de la ciudad nocturna (151 de 220): el tiro fuerte baja por la órbita izquierda sin perder velocidad, porque el juego no implementa el spinner ni el cañón del medallón.
  - La rampa del balcón de Gemini (0 completas): su boca está abajo junto al carril izquierdo y recorrer la mesa hasta arriba pide más velocidad de la que da un tiro.
- **Verificación:** 156 de 156 pruebas unitarias, `tsc`, `eslint`, `test:fisica` 5 de 5 y `npm run build`; lanzador 219 a 220 de 220 en Gemini, ciudad neón, estación espacial y templo.

## Sesión del 6 de diciembre (noche): spinner, elevador del balcón y guarda de la nocturna

Aldo eligió implementar el spinner y poner un elevador en la rampa del balcón de Gemini; después aprobó cambiar la guarda izquierda de la ciudad nocturna.

- **Spinner (las 6 mesas, `fisicaGemini.js`):** un sensor sobre la aleta de cada pieza `spinner` del JSON (`spinnersDe` en `mesaGemini.js`, usado por los cuatro lectores). Da 100 puntos por vuelta (una vuelta por cada 250·K px/s, hasta 12), un clic `plunger_tick` por vuelta (hasta 8, `sfx.ts`) y la bola se queda con el 80 % de su velocidad (`TUNING.spinnerFreno`); el de la órbita izquierda de la nocturna con el 55 %. Los que están en la boca de una rampa no frenan. La aleta gira en el juego (`aletas.ts`, pivote en el eje en `juegoGemini.js`).
- **Elevador del balcón (Gemini):** `mesa.rieles.balcon.ascensor`: la bola que entra subiendo a 115 px/s o más sube a velocidad fija hasta el nivel del balcón y de ahí sigue sola (`RailRide.motorHastaZ` en `rail.js`). En 400 bolas: 26 completas de 85 toques; 46 de esos toques son bolas que bajan por la boca.
- **Guarda izquierda de la nocturna:** `LeftMedallion_WallGuard` es ahora una cuña larga de (18, 373) a (61, 518). La bola que baja por la órbita la roza y entra al carril de la paleta izquierda en vez de rebotar entre las resorteras y perderse por el centro. Tiros de 0.64 a 1.0: 18 de 21 llegan a la paleta izquierda (antes 0) y 1 cruza por el centro (antes 8). Cierra la entrada de arriba del carril de salida izquierdo, por donde no se perdía ninguna bola en las simulaciones.
- **Resultado:** ciudad nocturna con 152 s por bola en la simulación (antes 95 s), 0 atorones, domo 151, U 103, torre 56. `sonda_lanzador.mjs nocturna` sigue en 147 de 220 porque no mueve las paletas: la bola llega a la paleta quieta y se resbala al centro.
- **Pruebas:** `herramientas/prueba_mecanismos.mjs` (spinners en las 6 mesas, freno, puntos y elevador) entra a `test:fisica`; `aletas.test.ts` y una prueba de los clics en `sfx.test.ts`. `prueba_skill.mjs` corta cuando la bola se pierde (antes contaba la bola siguiente servida como un regreso por el carril). 160 de 160 unitarias, `tsc`, `test:fisica` 6 de 6, `npm run build`, capturas sin errores de página.

## Sesión del 6 de diciembre (noche): pulido de las otras cinco mesas, parte 2 (alambres)

Plan aprobado por Aldo: desenredar los alambres de la ciudad nocturna y el templo, como en el piano (un alambre por lado, nada cruzando el centro, bumpers visibles desde la cámara).

- **Ciudad nocturna (`generar_mapa_05_nocturna.py`):** se quitó el alambre diagonal `R2_CrossDiagonal_ToLeftInlane`, que cruzaba toda la mesa del colector derecho al carril izquierdo, y el segundo alambre derecho `R4_RightStackLow_ToInlane`, que solo era adorno. El colector manda todas las bajadas (rampa en U, torre y hotel) por la pila derecha (`mesaNocturna.js`, `bajadas = ["pila"]`). El alambre del domo se enderezó en (68, 452) para que su ancho no entre al centro.
- **Templo (`generar_mapa_04_templo.py`):**
  - R1: el alambre ya no da la espiral alrededor del tótem por el centro: hace una horquilla detrás del puente, corre por el arco de arriba y baja por el muro izquierdo.
  - R2: el alambre ya no cruza en diagonal: hace una horquilla de bajada al final de la rampa del altar, pasa bajo y por delante de los blancos del altar y baja por el muro derecho.
  - Los dos van siempre de bajada en energía de riel (la misma regla del piano).
- **Revisión desde la cámara (`Mapa3D/mapas/revisar_vista_mesa.py`):** nocturna 6 de 6, templo 9 de 9 (los bumpers Tiki 2 y 3 pasan de 68 % y 77 % visibles a 100 %; los blancos del altar al 100 %). El bumper de arriba a la izquierda de la nocturna sigue tapado al 75 % por el final del canal de la galería (`UpperLeft_GalleryChute`), que no es un alambre: queda como piso de regresión (0.24).
- **Juego (150 bolas):** templo r1 59 y r2 83 completas (antes 46 y 67), nocturna domo 190, U 135, torre 66; 0 atorones; lanzador del templo 220 de 220.
- **Pruebas:** `herramientas/prueba_alambres.mjs` (ningún alambre de regreso pasa por el centro ni sobre un bumper, uno por lado, el colector de la nocturna solo baja por la pila) entra a `test:fisica`. Miniaturas del menú de la nocturna y el templo regeneradas.
- **Revisión final (revisor nuevo):** dos arreglos importantes, cada uno con su prueba en `prueba_mecanismos.mjs` que falló antes:
  - Los spinners junto a la boca de una rampa (los dos de Gemini) solo daban puntos en tiros fallidos, porque la boca se lleva la bola antes de que llegue al sensor. Ahora `entrarBoca` hace girar el spinner de esa boca y lo deja en espera 4 s (`TUNING.spinnerEspera`) para que la bola que regresa no lo cobre otra vez.
  - El motor del elevador del balcón se volvía a prender en la bajada al kickout. Ahora se apaga para el resto del viaje al llegar a `motorHastaZ` (`rail.js`).
  - Menores, sin arreglar (para que Aldo decida): la aleta del spinner siempre gira hacia el mismo lado; la valla del carril de salida izquierdo de la nocturna quedó dentro de la guarda nueva (el kickback de ese carril queda de adorno); nombres de los alambres quitados en `revisar_vista_mesa.py` y en el encabezado del generador de la nocturna; `prueba_skill.mjs` ya no distingue un tiro que se pierde por el centro de uno que llega a la paleta.
