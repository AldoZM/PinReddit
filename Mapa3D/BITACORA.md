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
- **Observación de Aldo:** La propuesta va muy bien, pero el centro se siente algo amontonado; en la siguiente sesión trabajaremos **rieles y volúmenes exteriores que salgan por fuera del mapa** para despejar el centro del tablero (ver [PROXIMA_SESION_RIELES_EXTERNOS.md](file:///Users/aldo/Documents/Codigo%20Abierto/PinReddit/Mapa3D/PROXIMA_SESION_RIELES_EXTERNOS.md)).
