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
1. Generalizar el cargador de física de `pindungeon-daily` (hoy busca los nombres de curvas del v3: `ramp1_ctrl`, `crypt_ramp_ctrl`, `R2_...`) y pasar los mapas 02–04 por la sonda.
2. Corregir la propiedad intelectual (arriba).
3. Decidir con Aldo cuál mapa es la mesa propia y si el fondo de arcade se usa (con la cámara del juego casi no se ve; abrirla le quita espacio a la mesa en el celular).
