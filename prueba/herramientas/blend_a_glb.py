# Exporta las mallas de un .blend a GLB para three.js (sin camaras ni luces).
# Uso: Blender --background --disable-autoexec ARCHIVO.blend --python blend_a_glb.py -- SALIDA.glb

import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
for o in list(bpy.context.scene.objects):
    if o.type not in ("MESH",):
        o.select_set(False)
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_materials="EXPORT", export_cameras=False, export_lights=False)
