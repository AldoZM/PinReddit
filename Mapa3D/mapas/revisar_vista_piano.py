# Checks how the piano table reads from the game camera (Mapa 06).
# Usage (from Mapa3D/mapas):
#   blender --background mapa_06_piano.blend --factory-startup --python revisar_vista_piano.py
# Prints one "CHECK <name> OK|FAIL <detail>" line per check and "RESUMEN ok/total"; exits 1 if any fails.
import json
import math
import os
import sys

import bpy
from mathutils import Vector

S, CXO, CYO = 0.005, 200.0, 380.0
CAM = Vector((0.0, (CYO - 1240.0) * S, 980.0 * S))  # CAM_BASE of juegoGemini.js in Blender coords

WIRES = ("R1_LeftStaffWireform", "R2_ToPalcoWire", "R3_OrganLoftToRightWire", "R4_RightKeyboardWireform", "R5_")
ANIMATED = (
    [f"R4_KeyboardFlankRamp_WhiteKey_{i}" for i in range(13)]
    + ["GrandPiano_Lid_Panel", "GrandPiano_Lid_GoldTrim", "TrebleDome_BaseRing", "ResonanceScoop_GlowRing"]
    + [f"OrganLoft_Lamp_{x}_Dome" for x in (176, 215, 254)]
    + [f"OctaveArc_Note_{i}_Glow" for i in range(1, 9)]
    + [f"Palco_Lamp_{i}_Dome" for i in range(1, 4)]
)

FRAMING = ("Bumper_", "Palco_", "GrandPiano_Lid", "GrandPiano_CaseBody", "GrandPiano_CaseGoldTrim", "GrandPiano_InnerMahogany",
           "GrandPiano_GoldenHarp", "GrandPiano_String_", "GrandPiano_Keybed", "GrandPiano_Keys")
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


def visible_fraction(objs, group=None):
    # hits on the piece itself (names, or the `group` prefix: gem, pin, halo) are skipped; any other hit occludes
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    names = {o.name for o in objs}

    def own(n):
        # the piano's case, keybed, keys, harp and strings frame each other; lid, desk, note or anything else covers
        return n in names or (group and n.startswith(group) and n.startswith(FRAMING))

    seen = total = 0
    for o in objs:
        for p in top_samples(o):
            d = (CAM - p).normalized()
            q, blocked = p + d * 1e-4, False
            for _ in range(32):
                hit, loc, _, _, hob, _ = sc.ray_cast(dg, q, d, distance=(CAM - q).length)
                if not hit:
                    break
                if not own(hob.name):
                    blocked = True
                    break
                q = loc + d * 1e-4
            total += 1
            seen += not blocked
    return seen / max(total, 1)


meshes = [o for o in bpy.data.objects if o.type == "MESH"]
by_name = {o.name: o for o in meshes}

# 1) visibility from the game camera
for name, thr in (("Bumper_Treble_CapBase", 0.9), ("Bumper_Alto_CapBase", 0.9), ("Bumper_Bass_CapBase", 0.9),
                  ("Palco_Deck", 0.6), ("Palco_Lamp_1_Dome", 0.8), ("Palco_Lamp_2_Dome", 0.8), ("Palco_Lamp_3_Dome", 0.8),
                  ("GrandPiano_GoldenHarp", 0.45)):  # harp: regression floor (R2 still ends inside the piano)
    o = by_name.get(name)
    group = (name.rsplit("_", 1)[0] + "_" if name.startswith("Bumper_")
             else "GrandPiano_" if name.startswith("GrandPiano_") else "Palco_")
    f = visible_fraction([o], group) if o else 0.0
    check(f"vista_{name}", f >= thr, f"{f:.2f} (min {thr})")
keys = [o for o in meshes if o.name.startswith("GrandPiano_Keys")]
f = visible_fraction(keys, "GrandPiano_") if keys else 0.0
check("vista_GrandPiano_Keys", f >= 0.6, f"{f:.2f} (min 0.6) n={len(keys)}")

# 2) wireforms per zone (prefixes whose vertices fall in each zone)
zones = {
    "alambres_izq": (lambda x, y: x < 70 and 200 < y < 450, 1),
    "alambres_der": (lambda x, y: x > 320 and 160 < y < 450, 1),  # from just below the manifold (346,152)
    "alambres_centro": (lambda x, y: 90 < x < 300 and 140 < y < 480, 0),  # below 480 the wires reach the inlanes
}
found = {z: set() for z in zones}
for o in meshes:
    pref = next((w for w in WIRES if o.name.startswith(w)), None)
    if not pref:
        continue
    for v in world_verts(o):
        x, y, _ = to_px(v)
        for z, (inside, _) in zones.items():
            if inside(x, y):
                found[z].add(pref)
for z, (_, want) in zones.items():
    check(z, len(found[z]) == want, f"{sorted(found[z])} (want {want})")

# 3) physics curves: shared tails and R2 height near the top
fis_path = os.path.join(os.path.dirname(bpy.data.filepath), "mapa_06_piano_fisica.json")
curvas = json.load(open(fis_path, encoding="utf-8"))["curvas"]


def shared_tail(a, b):
    ca, cb = curvas.get(a, []), curvas.get(b, [])
    k = 0
    while k < min(len(ca), len(cb)) and ca[-1 - k] == cb[-1 - k]:
        k += 1
    return k


pairs = [("R2_ToPalcoWire", "R1_LeftStaffWireform"),
         ("R3_OrganLoftToRightWire", "R4_RightKeyboardWireform"),
         ("R5_ResonanceVUK_ToRightInlane", "R4_RightKeyboardWireform")]
tails = {f"{a}~{b}": shared_tail(a, b) for a, b in pairs}
check("shared", all(k >= 3 for k in tails.values()), str(tails))
# rail energy as rail.js sees it (zCost 0.3): toward the back (-y) costs 980/px, height costs 0.3*G_NORMAL/px
G_NORMAL = 980.0 / math.tan(math.radians(6.5))


def energia(p):
    return -980.0 * p[1] + 0.3 * G_NORMAL * p[2]


salidas = {n: curvas.get(n, []) for n in ("R1_LeftStaffWireform", "R2_ToPalcoWire", "Palco_ToLeftInlane")}
# no point may sit above the curve's start in rail energy (a hump there stops a ball fired slowly from the lock)
subidas = [e for n, c in salidas.items() for e in [(n, [i for i in range(1, len(c)) if energia(c[i]) > energia(c[0]) - 1000.0])] if not c or e[1]]
check("palco_salidas", all(salidas.values()) and not subidas, f"above the start (rail energy) at: {subidas}")


def muestras(c, paso=4.0):
    out = []
    for a, b in zip(c, c[1:]):
        n = max(1, int(math.dist(a, b) / paso))
        out += [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)) for i in range(n)]
    return out


RAMPAS = ("R1_TrebleSpiralRamp", "R2_GrandHarpCenterRamp", "R3_OrganLoftArchRamp", "R4_KeyboardFlankRamp")
cerca = []
for n, c in salidas.items():
    # a wire is checked against the other ramps; R1's own wire starts at R1's ramp end
    ramp_pts = [q for r in RAMPAS if not (n.startswith("R1_") and r.startswith("R1_")) for q in muestras(curvas.get(r, []))]
    otro = [] if n.startswith("R1_") else curvas.get("R1_LeftStaffWireform", [])
    propios = c[: next((i for i in range(len(c)) if c[i] in otro), len(c)) + 1]
    for q in muestras(propios):
        # both ends sit where the wire meets a ramp end, the piano or R1's treble dome
        if math.dist(q, propios[0]) < 24 or math.dist(q, propios[-1]) < 32:
            continue
        d = min(math.dist(q, r) for r in ramp_pts)
        if d < 16:
            cerca.append((n, tuple(round(v) for v in q), round(d, 1)))
check("palco_holgura", all(salidas.values()) and not cerca, f"{len(cerca)} close points, first: {cerca[:3]}")

# the ball rides over the balcony floor (deck top z 40 on x 20-54, y 286-404), never through it
piso = [(n, tuple(round(v) for v in q)) for n in ("R1_LeftStaffWireform", "Palco_ToLeftInlane")
        for q in muestras(curvas.get(n, [])) if 20 <= q[0] <= 54 and 286 <= q[1] <= 404 and q[2] < 41.0]
check("palco_piso", bool(curvas.get("Palco_ToLeftInlane")) and not piso, f"{len(piso)} points under the deck, first: {piso[:3]}")

# 4) names the game animates, and removed side bonus lights
missing = [n for n in ANIMATED if n not in by_name and not any(k.startswith(n) for k in by_name)]
check("nombres", not missing, f"missing: {missing}")
side = [o.name for o in meshes if o.name.startswith("SideBonus_")]
check("sin_sidebonus", not side, f"{len(side)} left")

print(f"RESUMEN {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
