# Opens a .blend and makes two renders: from its camera and from above; prints pieces, sizes and materials.
# Uso: Blender --background --disable-autoexec ARCHIVO.blend --python render_blend.py -- PREFIJO_SALIDA

import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
objs = [o for o in sc.objects if o.type == "MESH"]
print("MESHES", len(objs), "CAMERAS", [o.name for o in sc.objects if o.type == "CAMERA"])
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
print("BOUNDS", tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx))
print("MATERIALS", sorted({m.name for o in objs for m in o.data.materials if m}))
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.resolution_percentage = 100
cam = sc.camera
if cam:
    sc.render.filepath = out + "_camara.png"; bpy.ops.render.render(write_still=True)
# top view
bpy.ops.object.camera_add()
top = bpy.context.object; top.data.type = "ORTHO"
c = (mn + mx) / 2; top.location = (c.x, c.y, mx.z + 5); top.rotation_euler = (0, 0, 0)
top.data.ortho_scale = max(mx.x - mn.x, mx.y - mn.y) * 1.05
sc.camera = top; sc.render.filepath = out + "_arriba.png"; bpy.ops.render.render(write_still=True)
