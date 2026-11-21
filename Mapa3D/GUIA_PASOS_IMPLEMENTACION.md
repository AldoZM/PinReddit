# Guía de Pasos e Implementación — Mockup 3D de PinReddit (`Mapa3D`)

Este documento explica paso a paso cómo se construyó el flujo de trabajo procedural en **Blender + Python (`bpy` / `bmesh`)** para generar el mapa 3D en `.fbx` y `.blend`, cómo modificarlo y cómo volver a exportarlo o visualizarlo.

---

## 1. Requisitos del entorno

- **macOS** con **Blender 5.2.2 LTS** instalado en `/Applications/Blender.app`.
- **Importante:** usar siempre la ruta directa del binario dentro del `.app` (no el symlink `~/.local/bin/blender`) para evitar errores de inicialización del Python interno de Blender:
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender --version
  ```

---

## 2. Estructura de la carpeta `Mapa3D`

Ubicación: `/Users/aldo/Documents/Codigo Abierto/PinReddit/Mapa3D/`

| Archivo | Propósito |
|---|---|
| `generar_mapa_pinball.py` | Script maestro en Python (`bpy` + `bmesh`) que genera toda la geometría, materiales, luces, cámara, `.blend` y `.fbx`. |
| `PinReddit_Mapa3D_v3.fbx` | Archivo 3D exportado listo para importar en Blender, Three.js, Unity, Unreal o Godot. |
| `PinReddit_Mapa3D_v3.blend` | Escena nativa de Blender con 8 colecciones organizadas por sistema. |
| `BITACORA.md` | Registro histórico de iteraciones, cambios y decisiones de diseño. |
| `PROXIMA_SESION_RIELES_EXTERNOS.md` | Plan de diseño para sacar rieles al exterior y despejar el centro del tablero. |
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

## 4. Cómo editar y regenerar el mapa tú mismo

### 1. Editar el diseño
Abre [generar_mapa_pinball.py](file:///Users/aldo/Documents/Codigo%20Abierto/PinReddit/Mapa3D/generar_mapa_pinball.py) y ajusta:
- **Alturas de niveles:** constantes `Z_BALC` y `Z_CRYPT` al inicio del archivo.
- **Trazado de cualquier riel:** listas de puntos de control `ramp1_ctrl`, `wf2_ctrl`, `wf3_ctrl`, `wf4_ctrl`, `express_pts` (en coordenadas `(x, y, z)` de píxeles).
- **Colores y brillos:** diccionario en `build_materials()`.

### 2. Regenerar `.fbx` y `.blend` desde terminal
```bash
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python "/Users/aldo/Documents/Codigo Abierto/PinReddit/Mapa3D/generar_mapa_pinball.py"
```

### 3. Visualizar el resultado en Blender
- **Opción A (con colecciones editables):** abrir directamente el `.blend`:
  ```bash
  open -a /Applications/Blender.app "/Users/aldo/Documents/Codigo Abierto/PinReddit/Mapa3D/PinReddit_Mapa3D_v3.blend"
  ```
- **Opción B (inspeccionar el `.fbx` exacto):** en Blender ir a `File → Import → FBX (.fbx)` y seleccionar `PinReddit_Mapa3D_v3.fbx`, luego presionar `Z → Material Preview` (o `Rendered`).

---

## 5. Siguiente paso hacia Three.js / PinReddit (cuando se apruebe el diseño)
Cuando el mockup quede aprobado tras la iteración de rieles exteriores:
1. Exportar también una variante **`.glb` (glTF binario)** desde el mismo script (`bpy.ops.export_scene.gltf`) porque `THREE.GLTFLoader` en `prueba/` (Three.js + Devvit Web) es más ligero y conserva materiales PBR + emisivos de forma nativa.
2. Separar las partes dinámicas (flippers, bolas, *spinners*, desviador, luces activables) por nombre exacto de nodo para animarlas desde Planck.js / física del juego.
3. Reducir subdivisiones en aros/esferas si se busca un paquete web ultrarrápido (< 500 KB).
