# Checks how the night city (05) and temple (04) tables read from the game camera after their wires were
# untangled: bumper visibility and which return wires fall in each zone of the table.
# Usage (from Mapa3D/mapas):
#   blender --background mapa_05_nocturna.blend --factory-startup --python revisar_vista_mesa.py
# Prints one "CHECK <name> OK|FAIL <detail>" line per check and "RESUMEN ok/total"; exits 1 if any fails.
import os
import sys

import bpy
from mathutils import Vector

S, CXO, CYO = 0.005, 200.0, 380.0
CAM = Vector((0.0, (CYO - 1240.0) * S, 980.0 * S))  # CAM_BASE of juegoGemini.js in Blender coords

MESAS = {
    "mapa_05_nocturna": {
        "wires": ("R1_LeftDome_ToInlane", "R2_CrossDiagonal_ToLeftInlane", "R3_RightStackTop_ToInlane", "R4_RightStackLow_ToInlane"),
        # the upper left bumper sits under the end of the gallery chute (not a wire): regression floor
        "bumpers": (("Bumper_UpperLeft_CapBase", 0.24), ("Bumper_AmberGold_CapBase", 0.9), ("RedDisc_Rotor_CapBase", 0.9)),
    },
    "mapa_04_templo": {
        "wires": ("R1_JungleCorkscrew_ToInlane", "R2_DiagonalCrossing_ToRightInlane"),
        "bumpers": (("Bumper_Tiki1_CapBase", 0.9), ("Bumper_Tiki2_CapBase", 0.9), ("Bumper_Tiki3_CapBase", 0.9),
                    ("Chest_Center_1_Body", 0.8), ("Chest_Center_2_Body", 0.8), ("Chest_Center_3_Body", 0.8)),
    },
}
ZONES = {
    "alambres_izq": (lambda x, y: x < 70 and 200 < y < 450, 1),
    "alambres_der": (lambda x, y: x > 320 and 200 < y < 450, 1),
    "alambres_centro": (lambda x, y: 90 < x < 300 and 200 < y < 480, 0),
}
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"CHECK {name} {'OK' if ok else 'FAIL'} {detail}")


def to_px(v):
    return (v.x / S + CXO, CYO - v.y / S, v.z / S)


def world_verts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


def top_samples(o, n=9):
    # n x n grid over the bbox, kept where a ray from straight above lands on this object's top face
    vs = world_verts(o)
    zt = max(v.z for v in vs)
    x0, x1 = min(v.x for v in vs), max(v.x for v in vs)
    y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
    dg = bpy.context.evaluated_depsgraph_get()
    inv = o.matrix_world.inverted()
    pts = []
    for i in range(n):
        for j in range(n):
            x, y = x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (j + 0.5) / n
            ok, loc, _, _ = o.evaluated_get(dg).ray_cast(inv @ Vector((x, y, zt + 0.01)), inv.to_3x3() @ Vector((0, 0, -1)))
            if ok:
                pts.append(o.matrix_world @ loc)
    return pts


def visible_fraction(o, group):  # noqa: C901
    # hits on the bumper itself (any mesh of the same bumper) are skipped; any other hit occludes
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    seen = total = 0
    for p in top_samples(o):
        d = (CAM - p).normalized()
        q, blocked = p + d * 1e-4, False
        for _ in range(32):
            hit, loc, _, _, hob, _ = sc.ray_cast(dg, q, d, distance=(CAM - q).length)
            if not hit:
                break
            if not (hob.name.startswith(group) or (group == "RedDisc" and "RedDisc" in hob.name)):
                blocked = True
                break
            q = loc + d * 1e-4
        total += 1
        seen += not blocked
    return seen / max(total, 1)


cfg = MESAS[os.path.splitext(os.path.basename(bpy.data.filepath))[0]]
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
by_name = {o.name: o for o in meshes}

# 1) bumpers (and the temple's altar targets) seen from the game camera
for name, thr in cfg["bumpers"]:
    o = by_name.get(name)
    # a piece's own meshes share its prefix (the red disc's rotor and its bumper ring both start with RedDisc)
    grupo = "RedDisc" if "RedDisc" in name else name.rsplit("_", 1)[0] + "_"
    f = visible_fraction(o, grupo) if o else 0.0
    check(f"vista_{name}", f >= thr, f"{f:.2f} (min {thr})")

# 2) return wires per zone
found = {z: set() for z in ZONES}
for o in meshes:
    pref = next((w for w in cfg["wires"] if o.name.startswith(w)), None)
    if not pref:
        continue
    for v in world_verts(o):
        x, y, _ = to_px(v)
        for z, (inside, _) in ZONES.items():
            if inside(x, y):
                found[z].add(pref)
for z, (_, want) in ZONES.items():
    check(z, len(found[z]) == want, f"{sorted(found[z])} (want {want})")

print(f"RESUMEN {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
