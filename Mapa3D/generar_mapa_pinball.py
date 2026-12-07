"""
Generador de Mockup 3D (.fbx y .blend) — PinReddit / PinDungeon Diario v4 (Edicion Arquitectura Multi-Nivel)
Basado en la geometria de index-2.html (Mapa 1 Space Cadet + Balcon elevado) enriquecido con:
  - Sistema completo de 4 rieles de alambre (wireforms / habitrails) y 2 rampas elevadas
  - Dos segundos niveles: Balcon Elevado Norte (Z=66) + Camara Elevada de la Cripta con Lock de Multiball (Z=54)
  - Arquitectura autentica de pinball: spinners mecanicos, compuerta one-way, desviador, delantal frontal,
    inserts luminosos de flechas de tiro, brujula central de multiplicadores, botones laterales de flipper,
    lockdown bar, almenas goticas en el respaldo y antorchas arcanas.

Uso:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python generar_mapa_pinball.py
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Configuracion y rutas
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FBX_PATH = os.path.join(SCRIPT_DIR, "PinReddit_Mapa3D_v3.fbx")
BLEND_PATH = os.path.join(SCRIPT_DIR, "PinReddit_Mapa3D_v3.blend")

# Escala: 1 px del canvas (400x760) = 0.005 m -> mesa de 2.00 m x 3.80 m
S = 0.005
CX_OFFSET = 200.0
CY_OFFSET = 380.0
Z_BALC = 66.0   # Nivel 2A: Balcon elevado principal (norte)
Z_CRYPT = 54.0  # Nivel 2B: Camara elevada de la cripta (centro-derecha)


def p2b(x, y, z=0.0):
    """Canvas 2D (x derecha, y abajo) -> Blender 3D (X derecha, Y norte/arriba, Z altura)."""
    return Vector(((x - CX_OFFSET) * S, (CY_OFFSET - y) * S, z * S))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


# ---------------------------------------------------------------------------
# Materiales Principled BSDF (compatibles con Blender 4/5 y exportacion FBX)
# ---------------------------------------------------------------------------
def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)


def make_mat(name, color_hex, metallic=0.0, roughness=0.45, emission_hex=None, emission_strength=0.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    rgba = hex_to_rgba(color_hex, alpha)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission_hex and emission_strength > 0.0:
        em_rgba = hex_to_rgba(emission_hex, 1.0)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = em_rgba
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = em_rgba
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    mat.diffuse_color = rgba
    return mat


def build_materials():
    return {
        "playfield": make_mat("M_Playfield_Dark", "#121222", metallic=0.06, roughness=0.50),
        "tile": make_mat("M_Playfield_Tile", "#1c1c35", metallic=0.10, roughness=0.44),
        "lane_floor": make_mat("M_LaunchLane_Floor", "#0b0b18", metallic=0.12, roughness=0.38),
        "drain": make_mat("M_Drain_Pit", "#070710", metallic=0.10, roughness=0.70),
        "cabinet_wood": make_mat("M_Cabinet_Obsidian", "#1b1428", metallic=0.14, roughness=0.36),
        "cabinet_trim": make_mat("M_Cabinet_Bronze", "#524022", metallic=0.72, roughness=0.32),
        "dark_iron": make_mat("M_Forged_Iron", "#2b2b38", metallic=0.82, roughness=0.36),
        "steel": make_mat("M_Brushed_Steel", "#bfc6d6", metallic=0.94, roughness=0.18),
        "chrome": make_mat("M_Chrome_Mirror", "#eef1fa", metallic=0.99, roughness=0.06),
        "gold": make_mat("M_Gold_Rail", "#d8ae2e", metallic=0.90, roughness=0.20),
        "copper": make_mat("M_Copper_Wireform", "#cf7b3a", metallic=0.88, roughness=0.22),
        "gold_glow": make_mat("M_Gold_Glow", "#ffd166", metallic=0.15, roughness=0.22, emission_hex="#ffd166", emission_strength=2.4),
        "cyan_glow": make_mat("M_Cyan_Arcane", "#38e8ff", metallic=0.10, roughness=0.20, emission_hex="#38e8ff", emission_strength=2.6),
        "flame_glow": make_mat("M_Torch_Flame", "#ff8822", metallic=0.05, roughness=0.20, emission_hex="#ff7b1a", emission_strength=3.8),
        "wall_purple": make_mat("M_Wall_DungeonStone", "#46386b", metallic=0.18, roughness=0.44),
        "stone_castle": make_mat("M_Castle_Stone", "#322c4a", metallic=0.10, roughness=0.58),
        "wall_chute": make_mat("M_Chute_Arcane", "#6648a8", metallic=0.35, roughness=0.30),
        "balcony_deck": make_mat("M_Balcony_Deck", "#342858", metallic=0.26, roughness=0.28),
        "crypt_deck": make_mat("M_Crypt_Mezzanine", "#233554", metallic=0.30, roughness=0.26),
        "ramp_deck": make_mat("M_Ramp_Deck", "#2c224a", metallic=0.28, roughness=0.24),
        "plastic_cover": make_mat("M_Plastic_Canopy", "#3d2766", metallic=0.18, roughness=0.20),
        "bumper_blue": make_mat("M_Bumper_BlueGlow", "#3a6bff", metallic=0.15, roughness=0.20, emission_hex="#3a6bff", emission_strength=2.8),
        "bumper_cap": make_mat("M_Bumper_Cap", "#232852", metallic=0.45, roughness=0.26),
        "bumper_slime": make_mat("M_Emblem_Slime", "#3aff7a", metallic=0.10, roughness=0.22, emission_hex="#3aff7a", emission_strength=2.0),
        "bumper_skull": make_mat("M_Emblem_Skull", "#eef5ff", metallic=0.10, roughness=0.24, emission_hex="#c8e4ff", emission_strength=1.8),
        "bumper_bat": make_mat("M_Emblem_Bat", "#ff4a6e", metallic=0.10, roughness=0.22, emission_hex="#ff4a6e", emission_strength=2.0),
        "chest_wood": make_mat("M_Chest_Oak", "#6b4a1e", metallic=0.05, roughness=0.52),
        "hazard_body": make_mat("M_Hazard_Body", "#5a3a7a", metallic=0.22, roughness=0.34),
        "hazard_glow": make_mat("M_Hazard_Glow", "#ffaa33", metallic=0.10, roughness=0.24, emission_hex="#ffaa33", emission_strength=2.2),
        "mission_base": make_mat("M_Mission_Base", "#2a4a32", metallic=0.15, roughness=0.38),
        "mission_glow": make_mat("M_Mission_Glow", "#7be495", metallic=0.10, roughness=0.22, emission_hex="#7be495", emission_strength=2.2),
        "medal_base": make_mat("M_Medal_Base", "#6e6828", metallic=0.55, roughness=0.32),
        "rebound_body": make_mat("M_Rebound_Rubber", "#3a3a5e", metallic=0.05, roughness=0.52),
        "rebound_trim": make_mat("M_Rebound_Trim", "#8e7eb8", metallic=0.38, roughness=0.28),
        "kickout_well": make_mat("M_Kickout_Core", "#7a36c4", metallic=0.15, roughness=0.20, emission_hex="#b366ff", emission_strength=3.8),
        "inlane_green": make_mat("M_Inlane_Green", "#7be495", metallic=0.10, roughness=0.26, emission_hex="#7be495", emission_strength=1.6),
        "outlane_red": make_mat("M_Outlane_Red", "#ff5a4a", metallic=0.10, roughness=0.26, emission_hex="#ff5a4a", emission_strength=1.7),
        "flipper_rubber": make_mat("M_Flipper_Orange", "#ff8c42", metallic=0.05, roughness=0.38),
        "flipper_body": make_mat("M_Flipper_Ivory", "#f5f0e1", metallic=0.10, roughness=0.28),
        "plunger_knob": make_mat("M_Plunger_Red", "#d93b3b", metallic=0.25, roughness=0.20),
    }


# ---------------------------------------------------------------------------
# Primitivas de geometria limpias con bmesh
# ---------------------------------------------------------------------------
def create_mesh_obj(name, bm, mat, col, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def add_box(name, x0, x1, y0, y1, z0, z1, mat, col, bevel=0.0):
    bm = bmesh.new()
    v000 = bm.verts.new(p2b(x0, y0, z0))
    v100 = bm.verts.new(p2b(x1, y0, z0))
    v110 = bm.verts.new(p2b(x1, y1, z0))
    v010 = bm.verts.new(p2b(x0, y1, z0))
    v001 = bm.verts.new(p2b(x0, y0, z1))
    v101 = bm.verts.new(p2b(x1, y0, z1))
    v111 = bm.verts.new(p2b(x1, y1, z1))
    v011 = bm.verts.new(p2b(x0, y1, z1))
    bm.faces.new((v000, v010, v110, v100))
    bm.faces.new((v001, v101, v111, v011))
    bm.faces.new((v000, v100, v101, v001))
    bm.faces.new((v100, v110, v111, v101))
    bm.faces.new((v110, v010, v011, v111))
    bm.faces.new((v010, v000, v001, v011))
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel * S, segments=2, affect="EDGES", clamp_overlap=True)
    return create_mesh_obj(name, bm, mat, col, smooth=False)


def add_cylinder(name, cx, cy, z0, z1, radius, mat, col, segments=24, smooth=True):
    bm = bmesh.new()
    h = (z1 - z0) * S
    center = p2b(cx, cy, (z0 + z1) * 0.5)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius * S,
        radius2=radius * S,
        depth=h,
        matrix=Matrix.Translation(center),
    )
    return create_mesh_obj(name, bm, mat, col, smooth=smooth)


def add_cone_frustum(name, cx, cy, z0, z1, r0, r1, mat, col, segments=28, smooth=True):
    bm = bmesh.new()
    h = (z1 - z0) * S
    center = p2b(cx, cy, (z0 + z1) * 0.5)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=r0 * S,
        radius2=r1 * S,
        depth=h,
        matrix=Matrix.Translation(center),
    )
    return create_mesh_obj(name, bm, mat, col, smooth=smooth)


def add_sphere(name, cx, cy, cz, radius, mat, col, segments=32, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=rings,
        radius=radius * S,
        matrix=Matrix.Translation(p2b(cx, cy, cz)),
    )
    return create_mesh_obj(name, bm, mat, col, smooth=True)


def add_wall_segment(name, x1, y1, x2, y2, z0, z1, thickness, mat, col, cap_posts=False, cap_mat=None):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return None
    nx, ny = -dy / length, dx / length
    hw = thickness * 0.5
    pts = [
        (x1 + nx * hw, y1 + ny * hw),
        (x2 + nx * hw, y2 + ny * hw),
        (x2 - nx * hw, y2 - ny * hw),
        (x1 - nx * hw, y1 - ny * hw),
    ]
    bm = bmesh.new()
    bot = [bm.verts.new(p2b(px, py, z0)) for px, py in pts]
    top = [bm.verts.new(p2b(px, py, z1)) for px, py in pts]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(thickness * 0.18, 0.8) * S, segments=1, affect="EDGES", clamp_overlap=True)
    obj = create_mesh_obj(name, bm, mat, col, smooth=False)
    if cap_posts:
        r = thickness * 0.65
        add_cylinder(f"{name}_PostA", x1, y1, z0, z1 + 1.4, r, cap_mat or mat, col, segments=16)
        add_cylinder(f"{name}_PostB", x2, y2, z0, z1 + 1.4, r, cap_mat or mat, col, segments=16)
    return obj


def add_polyline_wall(name, pts_2d, z0, z1, thickness, mat, col):
    n = len(pts_2d)
    if n < 2:
        return None
    hw = thickness * 0.5
    left_pts, right_pts = [], []
    for i in range(n):
        p = Vector(pts_2d[i])
        if i == 0:
            t = (Vector(pts_2d[1]) - p).normalized()
            norm, miter = Vector((-t.y, t.x)), hw
        elif i == n - 1:
            t = (p - Vector(pts_2d[-2])).normalized()
            norm, miter = Vector((-t.y, t.x)), hw
        else:
            t1 = (p - Vector(pts_2d[i - 1])).normalized()
            t2 = (Vector(pts_2d[i + 1]) - p).normalized()
            n1, n2 = Vector((-t1.y, t1.x)), Vector((-t2.y, t2.x))
            bis = n1 + n2
            if bis.length < 1e-4:
                norm, miter = n1, hw
            else:
                norm = bis.normalized()
                miter = min(hw / max(0.35, norm.dot(n1)), hw * 2.2)
        left_pts.append((p.x + norm.x * miter, p.y + norm.y * miter))
        right_pts.append((p.x - norm.x * miter, p.y - norm.y * miter))

    bm = bmesh.new()
    lb = [bm.verts.new(p2b(x, y, z0)) for x, y in left_pts]
    rb = [bm.verts.new(p2b(x, y, z0)) for x, y in right_pts]
    lt = [bm.verts.new(p2b(x, y, z1)) for x, y in left_pts]
    rt = [bm.verts.new(p2b(x, y, z1)) for x, y in right_pts]

    for i in range(n - 1):
        bm.faces.new((lb[i], lb[i + 1], lt[i + 1], lt[i]))
        bm.faces.new((rb[i + 1], rb[i], rt[i], rt[i + 1]))
        bm.faces.new((lt[i], lt[i + 1], rt[i + 1], rt[i]))
        bm.faces.new((rb[i], rb[i + 1], lb[i + 1], lb[i]))
    bm.faces.new((rb[0], lb[0], lt[0], rt[0]))
    bm.faces.new((lb[-1], rb[-1], rt[-1], lt[-1]))
    return create_mesh_obj(name, bm, mat, col, smooth=False)


def add_extruded_polygon(name, pts_2d, z0, z1, mat, col, bevel=0.0):
    bm = bmesh.new()
    bot = [bm.verts.new(p2b(x, y, z0)) for x, y in pts_2d]
    top = [bm.verts.new(p2b(x, y, z1)) for x, y in pts_2d]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    n = len(pts_2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel * S, segments=1, affect="EDGES", clamp_overlap=True)
    return create_mesh_obj(name, bm, mat, col, smooth=False)


def catmull_rom_3d(pts, samples_per_seg=10):
    vecs = [Vector(p) for p in pts]
    if len(vecs) < 2:
        return vecs
    ext = [vecs[0] + (vecs[0] - vecs[1])] + vecs + [vecs[-1] + (vecs[-1] - vecs[-2])]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2, t3 = t * t, t * t * t
            pos = 0.5 * (
                (2 * p1)
                + (-p0 + p2) * t
                + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
            )
            out.append(pos)
    out.append(vecs[-1])
    return out


def add_tube_along_points(name, pts_3d, radius, mat, col, sides=10):
    bm = bmesh.new()
    rings = []
    up_ref = Vector((0, 0, 1))
    n = len(pts_3d)
    for i, p in enumerate(pts_3d):
        bp = p2b(p.x, p.y, p.z)
        if i == 0:
            t = (p2b(pts_3d[1].x, pts_3d[1].y, pts_3d[1].z) - bp).normalized()
        elif i == n - 1:
            t = (bp - p2b(pts_3d[-2].x, pts_3d[-2].y, pts_3d[-2].z)).normalized()
        else:
            t = (
                p2b(pts_3d[i + 1].x, pts_3d[i + 1].y, pts_3d[i + 1].z)
                - p2b(pts_3d[i - 1].x, pts_3d[i - 1].y, pts_3d[i - 1].z)
            ).normalized()
        side = t.cross(up_ref)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        else:
            side.normalize()
        up = side.cross(t).normalized()
        ring = []
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides
            offset = (side * math.cos(ang) + up * math.sin(ang)) * (radius * S)
            ring.append(bm.verts.new(bp + offset))
        rings.append(ring)

    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(sides):
            kn = (k + 1) % sides
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return create_mesh_obj(name, bm, mat, col, smooth=True)


def add_ribbon_track(name, pts_3d, half_width, thickness, mat, col):
    bm = bmesh.new()
    n = len(pts_3d)
    sections = []
    for i, p in enumerate(pts_3d):
        if i == 0:
            dx, dy = pts_3d[1].x - p.x, pts_3d[1].y - p.y
        elif i == n - 1:
            dx, dy = p.x - pts_3d[-2].x, p.y - pts_3d[-2].y
        else:
            dx, dy = pts_3d[i + 1].x - pts_3d[i - 1].x, pts_3d[i + 1].y - pts_3d[i - 1].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        lx, ly = p.x + nx * half_width, p.y + ny * half_width
        rx, ry = p.x - nx * half_width, p.y - ny * half_width
        lt = bm.verts.new(p2b(lx, ly, p.z))
        rt = bm.verts.new(p2b(rx, ry, p.z))
        rb = bm.verts.new(p2b(rx, ry, p.z - thickness))
        lb = bm.verts.new(p2b(lx, ly, p.z - thickness))
        sections.append((lt, rt, rb, lb))

    for i in range(n - 1):
        a, b = sections[i], sections[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((a[k], a[kn], b[kn], b[k]))
    bm.faces.new(sections[0][::-1])
    bm.faces.new(sections[-1])
    return create_mesh_obj(name, bm, mat, col, smooth=False)


def build_wireform_habitrail(name, ctrl_pts, rail_mat, guard_mat, hoop_mat, col, samples=8, hoop_step=6, stanchion_indices=None, stanchion_mat=None):
    """Construye un riel de alambre profesional de pinball (4 alambres paralelos + aros en U + puntales)."""
    pts = catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    nw = len(pts)
    offsets = [
        ("BotL", -6.2, -2.5, rail_mat, 1.45),
        ("BotR", +6.2, -2.5, rail_mat, 1.45),
        ("TopL", -11.2, +5.8, guard_mat, 1.55),
        ("TopR", +11.2, +5.8, guard_mat, 1.55),
    ]
    for tag, ox, oz, mat, rad in offsets:
        r_pts = []
        for i, p in enumerate(pts):
            dx = pts[min(i + 1, nw - 1)].x - pts[max(i - 1, 0)].x
            dy = pts[min(i + 1, nw - 1)].y - pts[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            r_pts.append(Vector((p.x + nx * ox, p.y + ny * ox, p.z + oz)))
        add_tube_along_points(f"{name}_{tag}", r_pts, rad, mat, col, sides=8)

    for idx in range(3, nw - 2, hoop_step):
        p = pts[idx]
        dx = pts[min(idx + 1, nw - 1)].x - pts[max(idx - 1, 0)].x
        dy = pts[min(idx + 1, nw - 1)].y - pts[max(idx - 1, 0)].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        u_pts = [
            Vector((p.x - nx * 11.2, p.y - ny * 11.2, p.z + 5.8)),
            Vector((p.x - nx * 7.8, p.y - ny * 7.8, p.z - 3.6)),
            Vector((p.x, p.y, p.z - 4.6)),
            Vector((p.x + nx * 7.8, p.y + ny * 7.8, p.z - 3.6)),
            Vector((p.x + nx * 11.2, p.y + ny * 11.2, p.z + 5.8)),
        ]
        add_tube_along_points(f"{name}_Hoop_{idx}", u_pts, 1.25, hoop_mat, col, sides=6)

    if stanchion_indices:
        for si in stanchion_indices:
            if 0 <= si < nw:
                p = pts[si]
                if p.z > 8.0:
                    add_cylinder(f"{name}_Stanchion_{si}", p.x, p.y, 0.0, p.z - 4.2, 2.0, stanchion_mat or rail_mat, col, segments=12)
                    add_cylinder(f"{name}_StanchionFoot_{si}", p.x, p.y, 0.0, 2.5, 4.0, hoop_mat, col, segments=12)
    return pts


def add_arrow_insert(name, cx, cy, angle_rad, size, mat_glow, mat_bezel, col):
    """Inserta una flecha luminosa empotrada en el playfield apuntando en direccion angle_rad (en canvas 2D)."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    def rot(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Punta hacia +lx
    s = size
    bezel = [rot(s * 0.9, 0), rot(-s * 0.65, -s * 0.68), rot(-s * 0.35, 0), rot(-s * 0.65, s * 0.68)]
    inner = [rot(s * 0.68, 0), rot(-s * 0.48, -s * 0.48), rot(-s * 0.24, 0), rot(-s * 0.48, s * 0.48)]
    add_extruded_polygon(f"{name}_Bezel", bezel, 0.2, 1.2, mat_bezel, col)
    add_extruded_polygon(f"{name}_Glow", inner, 0.4, 1.8, mat_glow, col)


def add_torch_brazier(name, cx, cy, z0, mats, col, scale=1.0):
    """Pequeno brasero/antorcha gotica con cristal de fuego brillante."""
    r = 4.5 * scale
    add_cylinder(f"{name}_Stand", cx, cy, z0, z0 + 6 * scale, 1.8 * scale, mats["dark_iron"], col, segments=10)
    add_cone_frustum(f"{name}_Bowl", cx, cy, z0 + 5 * scale, z0 + 10 * scale, 2.2 * scale, r, mats["gold"], col, segments=12)
    add_cone_frustum(f"{name}_FlameA", cx, cy, z0 + 9.5 * scale, z0 + 17.5 * scale, r * 0.72, 0.5 * scale, mats["flame_glow"], col, segments=10)
    add_sphere(f"{name}_FlameCore", cx, cy, z0 + 11.5 * scale, r * 0.58, mats["gold_glow"], col, segments=12, rings=8)


def add_mechanical_spinner(name, cx, cy, z_axle, width, angle_2d, mats, col):
    """Spinner mecanico de pinball (marco + eje cromado + paleta metalica inclinada)."""
    ca, sa = math.cos(angle_2d), math.sin(angle_2d)
    hw = width * 0.5
    p1 = Vector((cx - ca * hw, cy - sa * hw, z_axle))
    p2 = Vector((cx + ca * hw, cy + sa * hw, z_axle))
    add_tube_along_points(f"{name}_Axle", [p1, p2], 0.9, mats["chrome"], col, sides=8)
    # Paleta colgando del eje, ligeramente inclinada en dinamica
    nx, ny = -sa, ca
    w_pad = width * 0.72
    h_pad = 12.0
    hw_p = w_pad * 0.5
    bm = bmesh.new()
    # Inclinacion de 18 grados
    tilt_y = 3.2
    c0 = p2b(cx - ca * hw_p, cy - sa * hw_p, z_axle)
    c1 = p2b(cx + ca * hw_p, cy + sa * hw_p, z_axle)
    c2 = p2b(cx + ca * hw_p + nx * tilt_y, cy + sa * hw_p + ny * tilt_y, z_axle - h_pad)
    c3 = p2b(cx - ca * hw_p + nx * tilt_y, cy - sa * hw_p + ny * tilt_y, z_axle - h_pad)
    thick = Vector((nx, -ny, 0)).normalized() * (0.9 * S)
    vf = [bm.verts.new(v + thick) for v in (c0, c1, c2, c3)]
    vb = [bm.verts.new(v - thick) for v in (c0, c1, c2, c3)]
    bm.faces.new(vf)
    bm.faces.new(vb[::-1])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vf[i], vb[i], vb[j], vf[j]))
    create_mesh_obj(f"{name}_Blade", bm, mats["gold_glow"], col)


# ---------------------------------------------------------------------------
# 1. Gabinete, Arquitectura Gotica de Respaldo, Delantal y Playfield
# ---------------------------------------------------------------------------
def build_cabinet_and_architecture(mats, col):
    # Placa principal del playfield (superficie Z=0)
    add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, mats["playfield"], col)
    add_box("LaunchLane_Floor", 366, 397, 80, 715, -0.2, 0.4, mats["lane_floor"], col)
    add_box("Drain_Pit", 20, 365, 720, 760, -2.5, 0.3, mats["drain"], col)

    # Rejilla metalica decorativa en el fondo del drenaje
    for gx in range(135, 270, 14):
        add_box(f"Drain_Grate_{gx}", gx - 1.5, gx + 1.5, 728, 756, 0.2, 1.5, mats["dark_iron"], col)

    # Mosaico de losas de piedra de mazmorra
    bm_tiles = bmesh.new()
    for ty in range(18, 700, 36):
        for tx in range(28, 355, 36):
            if ((tx - 28) // 36 + (ty - 18) // 36) % 2 == 0:
                x0, x1 = tx, min(tx + 32, 360)
                y0, y1 = ty, min(ty + 32, 712)
                if y0 < 120:
                    rx_n = (0.5 * (x0 + x1) - 209.0) / 184.0
                    ry_n = (0.5 * (y0 + y1) - 130.0) / 118.0
                    if rx_n * rx_n + ry_n * ry_n > 0.92:
                        continue
                v000 = bm_tiles.verts.new(p2b(x0, y0, 0.0))
                v100 = bm_tiles.verts.new(p2b(x1, y0, 0.0))
                v110 = bm_tiles.verts.new(p2b(x1, y1, 0.0))
                v010 = bm_tiles.verts.new(p2b(x0, y1, 0.0))
                v001 = bm_tiles.verts.new(p2b(x0, y0, 0.45))
                v101 = bm_tiles.verts.new(p2b(x1, y0, 0.45))
                v111 = bm_tiles.verts.new(p2b(x1, y1, 0.45))
                v011 = bm_tiles.verts.new(p2b(x0, y1, 0.45))
                bm_tiles.faces.new((v001, v101, v111, v011))
                bm_tiles.faces.new((v000, v100, v101, v001))
                bm_tiles.faces.new((v100, v110, v111, v101))
                bm_tiles.faces.new((v110, v010, v011, v111))
                bm_tiles.faces.new((v010, v000, v001, v011))
    create_mesh_obj("Playfield_DungeonTiles", bm_tiles, mats["tile"], col)

    # Gabinete exterior arcade con armadura metalica, lockdown bar y botones de flipper
    add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 46, mats["cabinet_wood"], col, bevel=1.8)
    add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 46, mats["cabinet_wood"], col, bevel=1.8)
    add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 62, mats["cabinet_wood"], col, bevel=2.0)
    add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, mats["cabinet_wood"], col, bevel=1.8)
    add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, mats["cabinet_trim"], col)

    # Armadura lateral cromada y Lockdown Bar frontal (tipica de maquinas Williams/Stern)
    add_box("Cabinet_SideRail_L", -3, 14, -18, 772, 46, 50, mats["gold"], col, bevel=0.8)
    add_box("Cabinet_SideRail_R", 404, 421, -18, 772, 46, 50, mats["gold"], col, bevel=0.8)
    add_box("Cabinet_LockdownBar", -8, 426, 766, 790, 22, 34, mats["steel"], col, bevel=2.4)
    add_box("Cabinet_LockdownTrim", 6, 412, 770, 786, 33.5, 35.5, mats["gold"], col, bevel=0.5)

    # Botones arcade laterales de Flipper (izquierdo y derecho en el exterior del gabinete)
    for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
        bm_b = bmesh.new()
        rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        bmesh.ops.create_cone(
            bm_b, cap_ends=True, segments=20, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S,
            matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y,
        )
        create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, mats["chrome"], col, smooth=True)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(
            bm_k, cap_ends=True, segments=20, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S,
            matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y,
        )
        create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, mats["flipper_rubber"], col, smooth=True)

    # Fachada Gotica de Castillo / Mazmorra en la pared trasera (Backboard)
    add_box("Backboard_StoneWall", 12, 406, -28, -10, 42, 76, mats["stone_castle"], col, bevel=1.0)
    # Almenas (battlements) a lo largo de la corona trasera
    for idx, mx in enumerate(range(14, 398, 28)):
        add_box(f"Backboard_Merlon_{idx+1}", mx, mx + 16, -29, -9, 76, 86, mats["stone_castle"], col, bevel=0.8)
        add_box(f"Backboard_MerlonCap_{idx+1}", mx - 1, mx + 17, -30, -8, 86, 88.5, mats["gold"], col)
    # 3 Ventanales / Nichos goticos iluminados en el respaldo
    for idx, (ax, glow_m) in enumerate([(110, mats["cyan_glow"]), (209, mats["gold_glow"]), (308, mats["cyan_glow"])]):
        add_box(f"Backboard_ArchFrame_{idx+1}", ax - 24, ax + 24, -12, -6, 46, 72, mats["gold"], col, bevel=0.8)
        add_box(f"Backboard_ArchGlow_{idx+1}", ax - 18, ax + 18, -10, -5, 49, 69, glow_m, col)
    # Dos torrecillas laterales en las esquinas traseras con braseros encendidos
    for tag, tx in [("Left", 10), ("Right", 408)]:
        add_cylinder(f"BackTurret_{tag}", tx, -20, 46, 92, 13.0, mats["stone_castle"], col, segments=12, smooth=False)
        add_cone_frustum(f"BackTurret_Roof_{tag}", tx, -20, 92, 108, 15.0, 2.0, mats["gold"], col, segments=12, smooth=False)
        add_torch_brazier(f"BackTorch_{tag}", tx + (18 if tx < 100 else -18), -6, 62, mats, col, scale=1.15)

    # Arco superior continuo (orbita) + riel guia interior de acero inoxidable
    arch_pts = []
    inner_steel_pts = []
    segs = 40
    acx, acy, arx, ary = 209.0, 130.0, 189.0, 124.0
    for i in range(segs + 1):
        ang = math.pi + (math.pi * i / segs)
        arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
        inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 5.0), acy + math.sin(ang) * (ary - 5.0), 11.0)))
    add_polyline_wall("UpperArch_Wall", arch_pts, 0, 40, 8.0, mats["wall_purple"], col)
    add_polyline_wall("UpperArch_GoldRail", arch_pts, 40, 43.5, 5.0, mats["gold"], col)
    add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.8, mats["chrome"], col, sides=10)

    # Enjutas de esquina superior + cubiertas plasticas con tornillos cromados
    sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 130)]
    add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 34, mats["cabinet_trim"], col)
    sp_r = [(209, -8), (400, -8), (400, 130)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
    add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 34, mats["cabinet_trim"], col)

    # Delantal inferior esculpido (Apron Wings a izquierda y derecha del drenaje con moldura solo en el borde)
    apron_l = [(20, 700), (124, 748), (124, 758), (20, 758)]
    apron_r = [(365, 700), (365, 758), (276, 758), (276, 748)]
    add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 24, mats["cabinet_wood"], col, bevel=1.2)
    add_wall_segment("Apron_Wing_Left_Trim", 20, 700, 124, 748, 23, 26.5, 4.5, mats["gold"], col)
    add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 24, mats["cabinet_wood"], col, bevel=1.2)
    add_wall_segment("Apron_Wing_Right_Trim", 365, 700, 276, 748, 23, 26.5, 4.5, mats["gold"], col)


# ---------------------------------------------------------------------------
# 2. Inserts Luminosos de Geografia de Tiros + Brujula Central del Tablero
# ---------------------------------------------------------------------------
def build_playfield_inserts(mats, col):
    # Brujula arcana / Anillo de multiplicadores en el centro del playfield (200, 468)
    cx, cy = 200.0, 468.0
    add_cylinder("Compass_OuterBezel", cx, cy, 0.2, 1.2, 44.0, mats["gold"], col, segments=36)
    add_cylinder("Compass_InnerBed", cx, cy, 0.3, 1.5, 39.5, mats["playfield"], col, segments=36)
    add_cylinder("Compass_MidRing", cx, cy, 0.4, 1.8, 25.0, mats["gold"], col, segments=32)
    add_cylinder("Compass_CoreBed", cx, cy, 0.5, 2.0, 21.5, mats["cabinet_wood"], col, segments=32)
    # Estrella central de la brujula (8 puntas)
    star8 = []
    for k in range(16):
        ang = k * math.pi / 8.0
        r = 18.5 if k % 2 == 0 else 8.0
        star8.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    add_extruded_polygon("Compass_CenterStar", star8, 1.8, 2.6, mats["gold_glow"], col)
    # 8 gemas de multiplicador alrededor del anillo
    for k in range(8):
        ang = k * math.pi / 4.0
        gx = cx + math.cos(ang) * 32.0
        gy = cy + math.sin(ang) * 32.0
        mat_g = mats["cyan_glow"] if k % 2 == 0 else mats["gold_glow"]
        add_cylinder(f"Compass_GemBezel_{k+1}", gx, gy, 0.8, 2.0, 5.4, mats["gold"], col, segments=14)
        add_cylinder(f"Compass_Gem_{k+1}", gx, gy, 1.0, 2.6, 3.8, mat_g, col, segments=14)

    # Flechas direccionales de tiro (Shot Arrows) apuntando a cada pista/rampa principal!
    # 1) Tiro a la Rampa Izquierda (3 flechas doradas)
    for i, (ax, ay) in enumerate([(92, 600), (85, 582), (79, 566)]):
        add_arrow_insert(f"Arrow_LeftRamp_{i+1}", ax, ay, -1.92, 9.5, mats["gold_glow"], mats["gold"], col)
    # 2) Tiro a los Cofres Centrales (3 flechas ambar)
    for i, ay in enumerate([398, 376, 354]):
        add_arrow_insert(f"Arrow_CenterChests_{i+1}", 200, ay, -math.pi * 0.5, 10.5, mats["hazard_glow"], mats["gold"], col)
    # 3) Tiro a la Rampa de la Cripta (Nivel 2B, 3 flechas cian)
    for i, (ax, ay) in enumerate([(254, 558), (260, 538), (266, 518)]):
        add_arrow_insert(f"Arrow_CryptRamp_{i+1}", ax, ay, -1.32, 9.5, mats["cyan_glow"], mats["gold"], col)
    # 4) Tiro al Chute Derecho / Kickout (2 flechas purpura)
    for i, ay in enumerate([580, 556]):
        add_arrow_insert(f"Arrow_RightChute_{i+1}", 347, ay, -math.pi * 0.5, 9.5, mats["kickout_well"], mats["gold"], col)


# ---------------------------------------------------------------------------
# 3. Paredes, Carriles, Lanzador, Compuerta One-Way y Embudo Inlane/Outlane
# ---------------------------------------------------------------------------
def build_walls_and_lanes(mats, col):
    add_wall_segment("Wall_Left_Main", 20, 130, 20, 720, 0, 36, 7.0, mats["wall_purple"], col)
    add_wall_segment("Wall_Right_Outer", 398, 130, 398, 720, 0, 36, 7.0, mats["wall_purple"], col)

    # Carril de lanzamiento + divisor + compuerta one-way en la salida superior
    add_wall_segment("LaunchLane_Divider", 365, 110, 365, 715, 0, 28, 5.5, mats["wall_purple"], col, cap_posts=True, cap_mat=mats["gold"])
    add_wall_segment("LaunchLane_DividerRail", 365, 110, 365, 715, 28, 30.5, 4.0, mats["gold"], col)
    add_wall_segment("LaunchLane_FloorStop", 365, 715, 398, 715, 0, 24, 6.0, mats["cabinet_trim"], col)

    # Compuerta mecanica One-Way de alambre arriba del carril de lanzamiento (y=98)
    add_tube_along_points("Launch_OneWay_Axle", [Vector((366, 98, 26)), Vector((396, 98, 26))], 1.1, mats["chrome"], col, sides=8)
    for wi, wx in enumerate([371, 378, 385, 392]):
        gate_wire = [Vector((wx, 98, 26)), Vector((wx, 92, 6)), Vector((wx, 98, 4))]
        add_tube_along_points(f"Launch_OneWay_Wire_{wi+1}", gate_wire, 0.85, mats["chrome"], col, sides=6)

    # Plunger con carcasa cromada, resorte helicoidal y perilla roja
    px = 381.5
    add_cylinder("Plunger_RubberTip", px, 703, 5, 16, 7.0, mats["rebound_body"], col, segments=18)
    bm_rod = bmesh.new()
    v0, v1 = p2b(px, 703, 10.5), p2b(px, 822, 10.5)
    rot_x = Matrix.Rotation(math.pi * 0.5, 4, "X")
    bmesh.ops.create_cone(
        bm_rod, cap_ends=True, segments=16, radius1=2.6 * S, radius2=2.6 * S, depth=(v1 - v0).length,
        matrix=Matrix.Translation((v0 + v1) * 0.5) @ rot_x,
    )
    create_mesh_obj("Plunger_Rod", bm_rod, mats["chrome"], col, smooth=True)
    spring_pts = []
    for i in range(61):
        t = i / 60.0
        ang = t * 6.0 * 2.0 * math.pi
        spring_pts.append(Vector((px + math.cos(ang) * 5.2, 718 + t * 36.0, 10.5 + math.sin(ang) * 5.2)))
    add_tube_along_points("Plunger_Spring", spring_pts, 1.1, mats["chrome"], col, sides=6)
    add_sphere("Plunger_Knob", px, 826, 10.5, 11.5, mats["plunger_knob"], col, segments=24, rings=14)
    add_box("Plunger_HousingPlate", px - 13, px + 13, 777, 784, 0, 21, mats["steel"], col, bevel=1.0)
    add_cylinder("Plunger_Collar", px, 785, 2, 19, 8.2, mats["gold"], col, segments=18)

    # 6 luces de Skill Shot
    for i in range(6):
        ly = 110 + i * 22
        add_cylinder(f"SkillShot_Bezel_{i+1}", 381.5, ly, 0.3, 1.6, 6.2, mats["gold"], col, segments=18)
        add_cylinder(f"SkillShot_LED_{i+1}", 381.5, ly, 0.5, 2.2, 4.6, mats["gold_glow"], col, segments=18)

    # Re-entry lanes superiores (4 divisores + 3 luces)
    for idx, lx in enumerate([110, 170, 230, 290]):
        add_wall_segment(f"ReEntry_Divider_{idx+1}", lx, 75, lx, 135, 0, 24, 6.0, mats["wall_purple"], col, cap_posts=True, cap_mat=mats["gold"])
        add_wall_segment(f"ReEntry_DividerRail_{idx+1}", lx, 75, lx, 135, 24, 26.5, 4.0, mats["gold"], col)
    for idx, lx in enumerate([140, 200, 260]):
        add_cylinder(f"ReEntry_Bezel_{idx+1}", lx, 105, 0.3, 1.8, 9.0, mats["gold"], col, segments=20)
        add_cylinder(f"ReEntry_Light_{idx+1}", lx, 105, 0.6, 2.5, 6.8, mats["gold_glow"], col, segments=20)

    # Chute derecho (Hyperspace)
    add_wall_segment("RightChute_InnerWall", 330, 300, 330, 560, 0, 23, 6.0, mats["wall_chute"], col, cap_posts=True, cap_mat=mats["gold"])
    add_wall_segment("RightChute_InnerRail", 330, 300, 330, 560, 23, 25.5, 4.2, mats["gold"], col)
    add_wall_segment("RightChute_RoofWall", 330, 300, 365, 300, 0, 20, 6.0, mats["wall_chute"], col)
    add_wall_segment("RightChute_RoofRail", 330, 300, 365, 300, 20, 22.2, 4.2, mats["gold"], col)

    # Divisorias inlane/outlane + embudos con guias de acero cromado
    add_wall_segment("Inlane_Divider_Left", 62, 610, 62, 655, 0, 22, 5.0, mats["gold"], col, cap_posts=True, cap_mat=mats["chrome"])
    add_wall_segment("Inlane_Divider_Right", 338, 610, 338, 655, 0, 22, 5.0, mats["gold"], col, cap_posts=True, cap_mat=mats["chrome"])

    # Arco guia de acero en el borde superior de las divisorias inlane
    add_tube_along_points("Inlane_GuideWire_L", [Vector((62, 610, 24)), Vector((62, 655, 24)), Vector((126, 684, 22))], 1.5, mats["chrome"], col, sides=8)
    add_tube_along_points("Inlane_GuideWire_R", [Vector((338, 610, 24)), Vector((338, 655, 24)), Vector((274, 684, 22))], 1.5, mats["chrome"], col, sides=8)

    add_wall_segment("Funnel_Left", 62, 655, 128, 685, 0, 20, 6.0, mats["wall_purple"], col)
    add_wall_segment("Funnel_Left_Rail", 62, 655, 128, 685, 20, 22.0, 4.0, mats["gold"], col)
    add_wall_segment("Funnel_Right", 338, 655, 272, 685, 0, 20, 6.0, mats["wall_purple"], col)
    add_wall_segment("Funnel_Right_Rail", 338, 655, 272, 685, 20, 22.0, 4.0, mats["gold"], col)

    # Flechas/franjas luminosas Inlane (verde) y Outlane (rojo)
    add_arrow_insert("Inlane_Arrow_Left", 78, 636, math.pi * 0.5, 11.5, mats["inlane_green"], mats["gold"], col)
    add_arrow_insert("Inlane_Arrow_Right", 322, 636, math.pi * 0.5, 11.5, mats["inlane_green"], mats["gold"], col)
    add_arrow_insert("Outlane_Arrow_Left", 41, 636, math.pi * 0.5, 11.0, mats["outlane_red"], mats["gold"], col)
    add_arrow_insert("Outlane_Arrow_Right", 352, 636, math.pi * 0.5, 11.0, mats["outlane_red"], mats["gold"], col)


# ---------------------------------------------------------------------------
# 4. Bumpers Esculpidos, Cofres, Targets, Slingshots y Kickout
# ---------------------------------------------------------------------------
def build_chest(name, cx, cy, z0, w, d, h, mats, col):
    body_h = h * 0.58
    add_box(f"{name}_Body", cx - w * 0.5, cx + w * 0.5, cy - d * 0.5, cy + d * 0.5, z0, z0 + body_h, mats["chest_wood"], col, bevel=0.8)
    bm = bmesh.new()
    hw, hd, hd_top = w * 0.52, d * 0.52, d * 0.32
    z_mid, z_top = z0 + body_h, z0 + h
    x0, x1 = cx - hw, cx + hw
    pl = [
        bm.verts.new(p2b(x0, cy - hd, z_mid)),
        bm.verts.new(p2b(x0, cy + hd, z_mid)),
        bm.verts.new(p2b(x0, cy + hd_top, z_top)),
        bm.verts.new(p2b(x0, cy - hd_top, z_top)),
    ]
    pr = [
        bm.verts.new(p2b(x1, cy - hd, z_mid)),
        bm.verts.new(p2b(x1, cy + hd, z_mid)),
        bm.verts.new(p2b(x1, cy + hd_top, z_top)),
        bm.verts.new(p2b(x1, cy - hd_top, z_top)),
    ]
    bm.faces.new(pl[::-1])
    bm.faces.new(pr)
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((pl[k], pl[kn], pr[kn], pr[k]))
    create_mesh_obj(f"{name}_Lid", bm, mats["chest_wood"], col)
    for sx in (-w * 0.32, w * 0.32):
        add_box(f"{name}_Strap_{'L' if sx < 0 else 'R'}", cx + sx - 1.5, cx + sx + 1.5, cy - d * 0.54, cy + d * 0.54, z0 + 0.5, z_top + 0.6, mats["gold"], col)
    add_box(f"{name}_Lock", cx - 2.6, cx + 2.6, cy + d * 0.46, cy + d * 0.62, z_mid - 3.0, z_mid + 2.5, mats["gold_glow"], col)


def build_bumpers_and_targets(mats, col):
    # 3 Pop Bumpers con corona estriada y detalles esculpidos en la tapa
    bumpers = [
        ("Bumper_Slime_Left", 140, 185, 28, mats["bumper_slime"], "slime"),
        ("Bumper_Skull_Center", 200, 165, 28, mats["bumper_skull"], "skull"),
        ("Bumper_Bat_Right", 260, 185, 28, mats["bumper_bat"], "bat"),
    ]
    for name, bx, by, br, emblem_mat, kind in bumpers:
        add_cone_frustum(f"{name}_Skirt", bx, by, 0, 5.5, br + 2.5, br - 1, mats["chrome"], col, segments=28)
        add_cylinder(f"{name}_GlowRing", bx, by, 5.5, 19.5, br - 2, mats["bumper_blue"], col, segments=28)
        add_cylinder(f"{name}_Core", bx, by, 18, 25, br * 0.64, mats["bumper_cap"], col, segments=24)
        add_cone_frustum(f"{name}_CapBase", bx, by, 23, 29.5, br * 1.04, br * 0.92, mats["gold"], col, segments=28)
        add_cone_frustum(f"{name}_CapDome", bx, by, 29.5, 34.5, br * 0.88, br * 0.48, mats["bumper_cap"], col, segments=28)
        # 8 pernos radiales dorados alrededor de la corona
        for k in range(8):
            ang = k * math.pi / 4.0
            add_sphere(f"{name}_Stud_{k}", bx + math.cos(ang) * (br * 0.82), by + math.sin(ang) * (br * 0.82), 30.2, 2.2, mats["gold_glow"], col, segments=10, rings=6)
        add_cylinder(f"{name}_Medallion", bx, by, 34.0, 36.2, br * 0.48, emblem_mat, col, segments=20)
        # Relieve 3D del monstruo en el centro del bumper
        if kind == "slime":
            add_sphere(f"{name}_SlimeBody", bx, by, 37.0, 7.5, emblem_mat, col, segments=16, rings=10)
            add_sphere(f"{name}_SlimeEyeL", bx - 2.8, by + 5.2, 39.2, 1.5, mats["dark_iron"], col, segments=10, rings=6)
            add_sphere(f"{name}_SlimeEyeR", bx + 2.8, by + 5.2, 39.2, 1.5, mats["dark_iron"], col, segments=10, rings=6)
        elif kind == "skull":
            add_sphere(f"{name}_SkullCranium", bx, by - 1.0, 38.2, 7.2, emblem_mat, col, segments=16, rings=10)
            add_box(f"{name}_SkullJaw", bx - 4.2, bx + 4.2, by + 2.0, by + 7.5, 35.8, 39.2, emblem_mat, col, bevel=0.8)
            add_sphere(f"{name}_SkullEyeL", bx - 2.6, by + 4.5, 39.8, 1.6, mats["dark_iron"], col, segments=10, rings=6)
            add_sphere(f"{name}_SkullEyeR", bx + 2.6, by + 4.5, 39.8, 1.6, mats["dark_iron"], col, segments=10, rings=6)
        else:
            wing_l = [(bx - 2, by), (bx - 13, by - 5), (bx - 10, by + 4), (bx - 5, by + 2)]
            wing_r = [(bx + 2, by), (bx + 13, by - 5), (bx + 10, by + 4), (bx + 5, by + 2)]
            add_extruded_polygon(f"{name}_BatWingL", wing_l, 36.2, 39.0, mats["dark_iron"], col)
            add_extruded_polygon(f"{name}_BatWingR", wing_r, 36.2, 39.0, mats["dark_iron"], col)
            add_sphere(f"{name}_BatHead", bx, by, 38.2, 4.5, emblem_mat, col, segments=14, rings=8)

    # 3 Cofres verticales centrales
    for i, cy in enumerate([250, 280, 310]):
        build_chest(f"Chest_Center_{i+1}", 200, cy, 0.0, 28, 18, 17, mats, col)

    # 6 Hazard Targets + plasticos protectores traseros sobre postes cromados
    hazard_coords = [
        ("L1", 75, 250), ("L2", 75, 280), ("L3", 75, 310),
        ("R1", 325, 250), ("R2", 325, 280), ("R3", 325, 310),
    ]
    for tag, hx, hy in hazard_coords:
        add_box(f"Hazard_{tag}_Base", hx - 14, hx + 14, hy - 9, hy + 9, 0, 17, mats["hazard_body"], col, bevel=1.2)
        add_box(f"Hazard_{tag}_TopGem", hx - 10, hx + 10, hy - 5, hy + 5, 17, 20.5, mats["hazard_glow"], col, bevel=0.8)
        add_box(f"Hazard_{tag}_FrontStrip", hx - 10, hx + 10, hy + 7.5, hy + 10.0, 4, 14, mats["gold_glow"], col)
    # caps on the top target of each column: its flat top held a ball falling from above. The right one only
    # slopes left, into the game's filler on its right (Relleno_BolsaHazardsDerechos, from (339, 241) up to (362, 190))
    add_extruded_polygon("Hazard_L_Roof", [(61, 241.5), (75, 231.5), (89, 241.5)], 0, 17, mats["hazard_body"], col, bevel=0.6)
    add_extruded_polygon("Hazard_R_Roof", [(311, 241.5), (346, 226.5), (346, 241.5)], 0, 17, mats["hazard_body"], col, bevel=0.6)

    # Banco de Mision (3 pads bajos de runas verdes visibles bajo el tramo abierto de la rampa)
    for i, my in enumerate([480, 510, 540]):
        add_box(f"MissionBank_{i+1}_Frame", 56, 84, my - 9, my + 9, 0, 5.5, mats["mission_base"], col, bevel=0.8)
        add_box(f"MissionBank_{i+1}_Rune", 60, 80, my - 6, my + 6, 5.5, 7.8, mats["mission_glow"], col, bevel=0.5)

    # 3 Medallas doradas
    for i, mx in enumerate([130, 160, 190]):
        add_box(f"Medal_{i+1}_Base", mx - 14, mx + 14, 551, 569, 0, 13, mats["medal_base"], col, bevel=1.0)
        add_cylinder(f"Medal_{i+1}_Crest", mx, 560, 13, 16.8, 7.0, mats["gold_glow"], col, segments=20)

    # 4 Rebounds con tapa cromada
    rebounds = [
        ("Rebound_BotLeft", 110, 592),
        ("Rebound_BotRight", 290, 592),
        ("Rebound_MidLeft", 90, 340),
        ("Rebound_MidRight", 310, 340),
    ]
    for name, rx, ry in rebounds:
        tri = [(rx, ry - 11), (rx + 11, ry + 9), (rx - 11, ry + 9)]
        add_extruded_polygon(f"{name}_Rubber", tri, 2, 16, mats["rebound_body"], col, bevel=1.2)
        add_extruded_polygon(f"{name}_Cap", tri, 16, 19.5, mats["rebound_trim"], col, bevel=0.5)
        add_cylinder(f"{name}_Pin", rx, ry + 2, 18.5, 22.5, 2.8, mats["gold"], col, segments=16)

    # 2 Slingshots detallados con postes cromados, banda elastica, cubierta plastica decorativa y tuercas bellota
    slings = [
        ("Slingshot_Left", [(88, 608), (122, 608), (105, 646)], 105, 623),
        ("Slingshot_Right", [(278, 608), (312, 608), (295, 646)], 295, 623),
    ]
    for name, pts, cx, cy in slings:
        add_extruded_polygon(f"{name}_Rubber", pts, 4, 17, mats["rebound_body"], col, bevel=2.0)
        add_extruded_polygon(f"{name}_Canopy", pts, 19, 23.5, mats["plastic_cover"], col, bevel=1.0)
        add_cylinder(f"{name}_BoltEmblem", cx, cy, 23.5, 25.8, 6.2, mats["gold_glow"], col, segments=16)
        for pi, (px, py) in enumerate(pts):
            add_cylinder(f"{name}_Post_{pi+1}", px, py, 0, 26.0, 4.2, mats["chrome"], col, segments=16)
            add_sphere(f"{name}_AcornNut_{pi+1}", px, py, 27.5, 3.3, mats["gold"], col, segments=14, rings=8)

    # Kickout derecho (347, 326, r=20)
    kx, ky, kr = 347, 326, 20
    add_cone_frustum("Kickout_OuterRing", kx, ky, 0, 7.0, kr + 1, kr - 1.5, mats["gold"], col, segments=30)
    add_cylinder("Kickout_VortexWell", kx, ky, 0.5, 4.0, kr - 5.0, mats["kickout_well"], col, segments=28)
    star_pts = []
    for k in range(10):
        ang = -math.pi * 0.5 + k * math.pi / 5.0
        rad = 10.0 if k % 2 == 0 else 4.5
        star_pts.append((kx + math.cos(ang) * rad, ky + math.sin(ang) * rad))
    add_extruded_polygon("Kickout_StarEmblem", star_pts, 4.0, 6.5, mats["gold_glow"], col)


# ---------------------------------------------------------------------------
# 5. SEGUNDOS NIVELES Y SISTEMA COMPLETO DE 4 RIELES / HABITRAILS 3D!
# ---------------------------------------------------------------------------
def build_multi_level_and_rails(mats, col_levels, col_rails):
    # =======================================================================
    # NIVEL 2A (Z = 66): RAMPA IZQUIERDA (RIEL #1) -> BALCON ELEVADO NORTE
    # =======================================================================
    ramp1_ctrl = [
        (76.0, 566.0, 1.5),
        (65.0, 515.0, 18.0),
        (46.0, 445.0, 33.0),
        (36.0, 370.0, 46.0),
        (37.0, 290.0, 56.0),
        (46.0, 232.0, 63.5),
        (60.0, 212.0, 65.6),
        (74.0, 194.0, Z_BALC),
        (88.0, 173.0, Z_BALC),
    ]
    r1_pts = catmull_rom_3d(ramp1_ctrl, samples_per_seg=8)
    split1 = next((i for i, p in enumerate(r1_pts) if p.y < 462.0), 16)
    add_ribbon_track("R1_LeftRamp_DeckUpper", r1_pts[split1:], half_width=13.0, thickness=4.0, mat=mats["ramp_deck"], col=col_levels)

    # Tramo inferior abierto (rieles cromados + peldanos dorados) para ver el Banco de Mision debajo
    low1 = r1_pts[: split1 + 2]
    for tag, ox in [("LowerWireL", -7.0), ("LowerWireR", 7.0)]:
        pts_w = []
        nl = len(low1)
        for i, p in enumerate(low1):
            dx = low1[min(i + 1, nl - 1)].x - low1[max(i - 1, 0)].x
            dy = low1[min(i + 1, nl - 1)].y - low1[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            pts_w.append(Vector((p.x + nx * ox, p.y + ny * ox, p.z - 1.0)))
        add_tube_along_points(f"R1_LeftRamp_{tag}", pts_w, 1.8, mats["chrome"], col_rails, sides=8)
    for i in range(0, len(low1), 4):
        p = low1[i]
        dx = low1[min(i + 1, len(low1) - 1)].x - low1[max(i - 1, 0)].x
        dy = low1[min(i + 1, len(low1) - 1)].y - low1[max(i - 1, 0)].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        add_tube_along_points(
            f"R1_LeftRamp_Rung_{i}",
            [Vector((p.x - nx * 13.0, p.y - ny * 13.0, p.z - 1.5)), Vector((p.x + nx * 13.0, p.y + ny * 13.0, p.z - 1.5))],
            1.3, mats["gold"], col_rails, sides=6,
        )

    # Barandales laterales dorados + tuberia cromada superior de la Rampa Izquierda
    l_wall, r_wall, l_top, r_top = [], [], [], []
    nr1 = len(r1_pts)
    for i, p in enumerate(r1_pts):
        dx = r1_pts[min(i + 1, nr1 - 1)].x - r1_pts[max(i - 1, 0)].x
        dy = r1_pts[min(i + 1, nr1 - 1)].y - r1_pts[max(i - 1, 0)].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        l_wall.append(Vector((p.x + nx * 13.5, p.y + ny * 13.5, p.z + 6.5)))
        r_wall.append(Vector((p.x - nx * 13.5, p.y - ny * 13.5, p.z + 6.5)))
        l_top.append(Vector((p.x + nx * 13.5, p.y + ny * 13.5, p.z + 14.5)))
        r_top.append(Vector((p.x - nx * 13.5, p.y - ny * 13.5, p.z + 14.5)))
    add_ribbon_track("R1_LeftRamp_WallOuter", l_wall[split1:], half_width=1.7, thickness=12.0, mat=mats["wall_purple"], col=col_levels)
    add_ribbon_track("R1_LeftRamp_WallInner", r_wall[split1:], half_width=1.7, thickness=12.0, mat=mats["wall_purple"], col=col_levels)
    add_tube_along_points("R1_LeftRamp_GoldRailOuter", l_top, 2.2, mats["gold"], col_rails, sides=10)
    add_tube_along_points("R1_LeftRamp_GoldRailInner", r_top, 2.2, mats["gold"], col_rails, sides=10)

    # Portal de entrada Rampa Izquierda + Spinner mecanico + Antorchas
    add_cylinder("R1_GatePost_L", 62, 566, 0, 29, 3.8, mats["gold"], col_levels, segments=16)
    add_cylinder("R1_GatePost_R", 90, 566, 0, 29, 3.8, mats["gold"], col_levels, segments=16)
    add_wall_segment("R1_GateArch", 62, 566, 90, 566, 24, 30, 5.0, mats["gold_glow"], col_levels)
    add_mechanical_spinner("Spinner_LeftRamp", 75.5, 558, 22.5, 22.0, 0.15, mats, col_rails)
    add_torch_brazier("Torch_LeftRampGate", 62, 566, 29, mats, col_levels, scale=0.75)

    for idx, (sx, sy, sz) in enumerate([(26, 445, 31), (24, 365, 44), (26, 285, 55), (46, 212, 62)]):
        add_cylinder(f"R1_Pillar_{idx+1}", sx, sy, 0, sz, 3.0, mats["cabinet_trim"], col_levels, segments=14)
        add_cylinder(f"R1_PillarBase_{idx+1}", sx, sy, 0, 4, 5.0, mats["gold"], col_levels, segments=14)

    # Balcon Elevado Principal (Nivel 2A)
    z_bot, z_top = Z_BALC - 5.0, Z_BALC
    add_extruded_polygon("Balcony_Deck_Diagonal", [(74, 165), (113, 107), (137, 133), (98, 189)], z_bot, z_top, mats["balcony_deck"], col_levels)
    add_box("Balcony_Deck_LeftHoriz", 113, 185, 107, 133, z_bot, z_top, mats["balcony_deck"], col_levels)
    add_box("Balcony_Deck_HoleBridgeNorth", 185, 215, 107, 122, z_bot, z_top, mats["balcony_deck"], col_levels)
    add_box("Balcony_Deck_RightHoriz", 215, 345, 107, 133, z_bot, z_top, mats["balcony_deck"], col_levels)

    # Marco dorado en U alrededor del agujero fisico de caida sobre el bumper central
    hole_u_pts = [
        Vector((185.0, 133.0, z_top + 0.8)),
        Vector((185.0, 124.0, z_top + 0.8)),
        Vector((192.0, 121.5, z_top + 0.8)),
        Vector((200.0, 121.0, z_top + 0.8)),
        Vector((208.0, 121.5, z_top + 0.8)),
        Vector((215.0, 124.0, z_top + 0.8)),
        Vector((215.0, 133.0, z_top + 0.8)),
    ]
    add_tube_along_points("Balcony_DropHole_GoldRim", hole_u_pts, 1.8, mats["gold_glow"], col_levels, sides=10)

    # Paredes doradas + barandal cromado superior del balcon (con puerta abierta en x=272..298 para el SkyBridge!)
    balc_top_pts = [(75, 164), (94, 136), (113, 107), (345, 107)]
    balc_bot_l = [(99, 188), (118, 160), (137, 133), (185, 133)]
    balc_bot_m = [(215, 133), (272, 133)]
    balc_bot_r = [(298, 133), (340, 133)]
    add_polyline_wall("Balcony_NorthWall", balc_top_pts, z_bot, z_top + 15, 3.6, mats["gold"], col_levels)
    add_polyline_wall("Balcony_SouthWall_Left", balc_bot_l, z_bot, z_top + 15, 3.6, mats["gold"], col_levels)
    add_polyline_wall("Balcony_SouthWall_Mid", balc_bot_m, z_bot, z_top + 15, 3.6, mats["gold"], col_levels)
    add_polyline_wall("Balcony_SouthWall_Right", balc_bot_r, z_bot, z_top + 15, 3.6, mats["gold"], col_levels)
    add_tube_along_points("Balcony_NorthHandrail", [Vector((x, y, z_top + 16.5)) for x, y in balc_top_pts], 1.6, mats["chrome"], col_rails, sides=8)

    # 3 Rollovers del balcon + Cofre del balcon + Antorcha del balcon
    for i, (rx, ry, rr) in enumerate([(140, 120, 7.6), (200, 114, 6.2), (260, 120, 7.6)]):
        add_cylinder(f"Balcony_RolloverBezel_{i+1}", rx, ry, z_top, z_top + 1.6, rr, mats["gold"], col_levels, segments=20)
        add_cylinder(f"Balcony_RolloverLight_{i+1}", rx, ry, z_top + 0.4, z_top + 2.4, rr - 1.8, mats["gold_glow"], col_levels, segments=20)
    build_chest("Balcony_Chest", 330, 120, z_top, 19, 14, 13, mats, col_levels)
    add_torch_brazier("Torch_BalconyCorner", 113, 107, z_top + 15, mats, col_levels, scale=0.8)

    # Pilares arquitectonicos del balcon
    for pname, px, py in [
        ("Balcony_Pillar_Entry", 76, 165),
        ("Balcony_Pillar_LaneL", 110, 107),
        ("Balcony_Pillar_LaneR", 290, 107),
        ("Balcony_Pillar_Exit", 345, 107),
    ]:
        add_cylinder(pname, px, py, 0, z_bot, 3.6, mats["cabinet_trim"], col_levels, segments=16)
        add_cylinder(f"{pname}_CapTop", px, py, z_bot - 5, z_bot, 5.5, mats["gold"], col_levels, segments=16)
        add_cylinder(f"{pname}_CapBot", px, py, 0, 5, 5.5, mats["gold"], col_levels, segments=16)
    # wedge from the launch lane post down to the exit pillar (the 11 px slit between them held the ball)
    add_extruded_polygon("Balcony_ExitWedge", [(333, 107.5), (361, 96.5), (363, 113), (345, 116)], 0, 20, mats["cabinet_trim"], col_levels)  # covers the pillar, stays left of the lane exit

    # =======================================================================
    # RIEL #2: HABITRAIL DE BAJADA DEL BALCON AL KICKOUT DERECHO (347, 326)
    # =======================================================================
    wf2_ctrl = [
        (338.0, 120.0, Z_BALC + 2.0),
        (349.0, 132.0, Z_BALC - 1.0),
        (350.0, 180.0, Z_BALC - 11.0),
        (349.0, 240.0, 44.0),
        (348.0, 292.0, 33.0),
        (347.0, 315.0, 22.0),
        (347.0, 326.0, 13.0),
    ]
    build_wireform_habitrail(
        "R2_BalconyToKickout", wf2_ctrl,
        rail_mat=mats["chrome"], guard_mat=mats["gold"], hoop_mat=mats["gold"],
        col=col_rails, samples=8, hoop_step=6, stanchion_indices=[14, 28], stanchion_mat=mats["dark_iron"],
    )

    # =======================================================================
    # NIVEL 2B (Z = 54): RAMPA DE LA CRIPTA -> CAMARA ELEVADA DE MULTIBALL LOCK
    # Ubicada sobre el claro centro-derecho (x=238..318, y=354..422) sin tocar
    # cofres, hazards ni chute derecho!
    # =======================================================================
    zc_bot, zc_top = Z_CRYPT - 5.0, Z_CRYPT

    # Rampa de acceso a la Camara de la Cripta (desde boca (268, 514) hasta plataforma (278, 420))
    crypt_ramp_ctrl = [
        (268.0, 516.0, 1.5),
        (274.0, 484.0, 16.0),
        (278.0, 452.0, 35.0),
        (278.0, 420.0, Z_CRYPT),
    ]
    cr_pts = catmull_rom_3d(crypt_ramp_ctrl, samples_per_seg=8)
    add_ribbon_track("CryptRamp_Deck", cr_pts, half_width=13.0, thickness=3.8, mat=mats["crypt_deck"], col=col_levels)

    # Barandales cian/cobre-dorado de la Rampa de la Cripta
    cr_l, cr_r = [], []
    ncr = len(cr_pts)
    for i, p in enumerate(cr_pts):
        dx = cr_pts[min(i + 1, ncr - 1)].x - cr_pts[max(i - 1, 0)].x
        dy = cr_pts[min(i + 1, ncr - 1)].y - cr_pts[max(i - 1, 0)].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        cr_l.append(Vector((p.x + nx * 13.4, p.y + ny * 13.4, p.z + 12.0)))
        cr_r.append(Vector((p.x - nx * 13.4, p.y - ny * 13.4, p.z + 12.0)))
    add_tube_along_points("CryptRamp_RailL", cr_l, 2.0, mats["copper"], col_rails, sides=10)
    add_tube_along_points("CryptRamp_RailR", cr_r, 2.0, mats["copper"], col_rails, sides=10)

    # Portal de entrada Rampa de la Cripta + Spinner mecanico + Luz cian
    add_cylinder("CryptRamp_GatePost_L", 254, 516, 0, 29, 3.6, mats["copper"], col_levels, segments=16)
    add_cylinder("CryptRamp_GatePost_R", 282, 516, 0, 29, 3.6, mats["copper"], col_levels, segments=16)
    add_wall_segment("CryptRamp_GateArch", 254, 516, 282, 516, 24, 30, 5.0, mats["cyan_glow"], col_levels)
    add_mechanical_spinner("Spinner_CryptRamp", 268.5, 506, 22.0, 22.0, -0.10, mats, col_rails)

    # Plataforma octogonal elevada de la Camara de la Cripta (Nivel 2B)
    oct_pts = [
        (248, 354), (308, 354), (318, 366), (318, 412),
        (308, 422), (248, 422), (238, 412), (238, 366),
    ]
    add_extruded_polygon("CryptMezz_Deck", oct_pts, zc_bot, zc_top, mats["crypt_deck"], col_levels, bevel=1.0)
    # Barandales perimetrales dejando abiertas las 4 bocas (norte SkyBridge, sur rampa, izq Riel #3, der Riel #4)
    add_polyline_wall("CryptMezz_NorthWall_L", [(238, 366), (248, 354), (269, 354)], zc_bot, zc_top + 14, 3.4, mats["copper"], col_levels)
    add_polyline_wall("CryptMezz_NorthWall_R", [(295, 354), (308, 354), (318, 366)], zc_bot, zc_top + 14, 3.4, mats["copper"], col_levels)
    add_tube_along_points("CryptMezz_NorthTrim_L", [Vector((238, 366, zc_top + 15.5)), Vector((248, 354, zc_top + 15.5)), Vector((269, 354, zc_top + 15.5))], 1.6, mats["gold"], col_rails, sides=8)
    add_tube_along_points("CryptMezz_NorthTrim_R", [Vector((295, 354, zc_top + 15.5)), Vector((308, 354, zc_top + 15.5)), Vector((318, 366, zc_top + 15.5))], 1.6, mats["gold"], col_rails, sides=8)

    # Jaula / Cuna de Lock de Multiball con anillo superior ABIERTO para ver la bola cromada atrapada!
    lx, ly = 278.0, 376.0
    add_cylinder("CryptLock_Ring", lx, ly, zc_top, zc_top + 2.5, 16.5, mats["gold"], col_levels, segments=24)
    add_cylinder("CryptLock_GlowCore", lx, ly, zc_top + 0.5, zc_top + 3.2, 12.5, mats["cyan_glow"], col_levels, segments=24)
    for k in range(4):
        ang = math.pi * 0.25 + k * math.pi * 0.5
        px_c = lx + math.cos(ang) * 16.0
        py_c = ly + math.sin(ang) * 16.0
        add_cylinder(f"CryptLock_Post_{k+1}", px_c, py_c, zc_top, zc_top + 22, 1.8, mats["gold"], col_levels, segments=12)
    crown_ring = [Vector((lx + math.cos(2 * math.pi * k / 24) * 16.2, ly + math.sin(2 * math.pi * k / 24) * 16.2, zc_top + 22.0)) for k in range(25)]
    add_tube_along_points("CryptLock_CrownHalo", crown_ring, 2.0, mats["gold"], col_levels, sides=10)
    # Antorchas flanqueando la Camara Elevada
    add_torch_brazier("Torch_CryptL", 248, 354, zc_top + 14, mats, col_levels, scale=0.8)
    add_torch_brazier("Torch_CryptR", 308, 354, zc_top + 14, mats, col_levels, scale=0.8)
    # Desviador mecanico (Diverter) en la salida frontal de la plataforma
    add_cylinder("Crypt_DiverterPivot", 278, 405, zc_top, zc_top + 14, 3.0, mats["chrome"], col_rails, segments=14)
    add_wall_segment("Crypt_DiverterBlade", 278, 405, 294, 396, zc_top + 1, zc_top + 12, 2.6, mats["gold_glow"], col_rails)

    # 4 Columnas goticas de soporte de la Camara Elevada
    for cname, px, py in [
        ("CryptMezz_Pillar_NW", 248, 358),
        ("CryptMezz_Pillar_NE", 308, 358),
        ("CryptMezz_Pillar_SW", 246, 416),
        ("CryptMezz_Pillar_SE", 310, 416),
    ]:
        add_cylinder(cname, px, py, 0, zc_bot, 3.2, mats["cabinet_trim"], col_levels, segments=14)
        add_cylinder(f"{cname}_Base", px, py, 0, 4.5, 5.2, mats["copper"], col_levels, segments=14)
        add_cylinder(f"{cname}_Cap", px, py, zc_bot - 4.5, zc_bot, 5.2, mats["gold"], col_levels, segments=14)
    # wedge from the right chute's inner wall down to the SE pillar (the 12 px slit between them held the ball)
    add_extruded_polygon("CryptMezz_ChuteWedge", [(304, 421), (327.5, 401), (327.5, 423), (308, 424)], 0, 20, mats["cabinet_trim"], col_levels)

    # =======================================================================
    # RIEL #3: GRAN HABITRAIL CRUZADO SOBRE EL CENTRO -> INLANE IZQUIERDO!
    # Sale de la Camara Elevada (242, 386, Z=55), cruza dramaticamente por
    # encima de la brujula central y cae directo al Inlane Izquierdo (76, 628)!
    # =======================================================================
    wf3_ctrl = [
        (242.0, 386.0, Z_CRYPT + 2.0),
        (196.0, 408.0, 50.0),
        (148.0, 446.0, 44.0),
        (118.0, 498.0, 36.0),
        (103.0, 556.0, 28.0),
        (83.0, 594.0, 18.0),
        (76.0, 622.0, 9.0),
        (76.0, 640.0, 5.0),
    ]
    build_wireform_habitrail(
        "R3_CrossTable_ToLeftInlane", wf3_ctrl,
        rail_mat=mats["chrome"], guard_mat=mats["copper"], hoop_mat=mats["gold"],
        col=col_rails, samples=8, hoop_step=6, stanchion_indices=[14, 28, 42], stanchion_mat=mats["chrome"],
    )

    # =======================================================================
    # RIEL #4: HABITRAIL DERECHO (CAMARA ELEVADA -> INLANE DERECHO!)
    # Corre en paralelo por el interior del Chute Derecho hasta el Inlane Der.
    # =======================================================================
    wf4_ctrl = [
        (312.0, 402.0, Z_CRYPT + 2.0),
        (316.0, 446.0, 46.0),
        (317.0, 500.0, 35.0),
        (318.0, 556.0, 23.0),
        (322.0, 598.0, 13.0),
        (323.0, 626.0, 7.0),
        (323.0, 642.0, 5.0),
    ]
    build_wireform_habitrail(
        "R4_CryptToRightInlane", wf4_ctrl,
        rail_mat=mats["chrome"], guard_mat=mats["gold"], hoop_mat=mats["copper"],
        col=col_rails, samples=8, hoop_step=6, stanchion_indices=[12, 26], stanchion_mat=mats["chrome"],
    )

    # =======================================================================
    # RIEL #5: PUENTE AEREO CONECTOR (BALCON NORTE -> CAMARA DE LA CRIPTA)
    # Un riel secundario tipo "Express Loop" que enlaza la zona de la Cripta
    # visualmente con el puente superior sin estorbar el chute ni los hazards!
    # =======================================================================
    express_pts = catmull_rom_3d([
        (285.0, 133.0, Z_BALC + 1.0),
        (288.0, 210.0, Z_BALC + 4.0),
        (286.0, 285.0, Z_BALC - 2.0),
        (282.0, 354.0, Z_CRYPT + 2.0),
    ], samples_per_seg=8)
    # Solo 2 rieles delgados de cobre/cromo + aros elegantes (perfil super aereo para no tapar el bumper derecho!)
    ne = len(express_pts)
    for tag, ox, oz in [("RailL", -6.0, -1.0), ("RailR", 6.0, -1.0), ("GuardL", -10.0, 6.0), ("GuardR", 10.0, 6.0)]:
        pts_e = []
        for i, p in enumerate(express_pts):
            dx = express_pts[min(i + 1, ne - 1)].x - express_pts[max(i - 1, 0)].x
            dy = express_pts[min(i + 1, ne - 1)].y - express_pts[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            pts_e.append(Vector((p.x + nx * ox, p.y + ny * ox, p.z + oz)))
        add_tube_along_points(f"R5_SkyBridge_{tag}", pts_e, 1.25, mats["chrome"] if "Rail" in tag else mats["cyan_glow"], col_rails, sides=8)
    for idx in range(4, ne - 3, 6):
        p = express_pts[idx]
        add_tube_along_points(
            f"R5_SkyBridge_Hoop_{idx}",
            [Vector((p.x - 10, p.y, p.z + 6)), Vector((p.x - 6, p.y, p.z - 2.5)), Vector((p.x + 6, p.y, p.z - 2.5)), Vector((p.x + 10, p.y, p.z + 6))],
            1.1, mats["gold"], col_rails, sides=6,
        )


# ---------------------------------------------------------------------------
# 6. Flippers, Poste Central y Bolas Cromadas (en accion multi-nivel!)
# ---------------------------------------------------------------------------
def build_flippers_and_balls(mats, col):
    def make_flipper(name, px, py, angle_2d, length):
        r_hub, r_tip = 8.5, 4.8
        tx, ty = px + math.cos(angle_2d) * length, py + math.sin(angle_2d) * length
        segs = 14
        pts_outer, pts_inner = [], []
        for i in range(segs + 1):
            a = angle_2d + math.pi * 0.5 + math.pi * i / segs
            pts_outer.append((px + math.cos(a) * r_hub, py + math.sin(a) * r_hub))
            pts_inner.append((px + math.cos(a) * (r_hub - 2.2), py + math.sin(a) * (r_hub - 2.2)))
        for i in range(segs + 1):
            a = angle_2d - math.pi * 0.5 + math.pi * i / segs
            pts_outer.append((tx + math.cos(a) * r_tip, ty + math.sin(a) * r_tip))
            pts_inner.append((tx + math.cos(a) * (r_tip - 1.6), ty + math.sin(a) * (r_tip - 1.6)))
        add_extruded_polygon(f"{name}_Rubber", pts_outer, 1.5, 17.5, mats["flipper_rubber"], col, bevel=1.2)
        add_extruded_polygon(f"{name}_Core", pts_inner, 16.5, 19.5, mats["flipper_body"], col, bevel=0.5)
        add_cylinder(f"{name}_PivotBolt", px, py, 0, 21.2, 4.2, mats["chrome"], col, segments=18)

    make_flipper("Flipper_Left", 128.0, 685.0, 0.524, 60.0)
    make_flipper("Flipper_Right", 272.0, 685.0, math.pi - 0.524, 60.0)

    # Poste central con aro luminoso en la base
    add_cylinder("CenterPost_GlowBase", 200, 705, 0.3, 1.6, 8.8, mats["outlane_red"], col, segments=20)
    add_cylinder("CenterPost_Rubber", 200, 705, 1.2, 17.5, 6.2, mats["flipper_body"], col, segments=20)
    add_cylinder("CenterPost_Pin", 200, 705, 0, 21.0, 3.4, mats["chrome"], col, segments=16)

    # 3 Bolas cromadas para mostrar escala y juego multi-nivel:
    # 1) Bola en carril de lanzamiento
    add_sphere("Pinball_LaunchLane", 378.0, 690.0, 10.2, 10.0, mats["chrome"], col, segments=32, rings=18)
    # 2) Bola capturada en el Multiball Lock de la Camara Elevada (Nivel 2B)
    add_sphere("Pinball_CryptLock", 278.0, 376.0, Z_CRYPT + 12.2, 10.0, mats["chrome"], col, segments=32, rings=18)
    # 3) Bola recorriendo el Balcon Elevado Norte (Nivel 2A)
    add_sphere("Pinball_BalconyRun", 165.0, 119.0, Z_BALC + 10.2, 10.0, mats["chrome"], col, segments=32, rings=18)


# ---------------------------------------------------------------------------
# 7. Estudio, Iluminacion Dramatica y Camara
# ---------------------------------------------------------------------------
def setup_studio_and_camera(col):
    world = bpy.data.worlds.new("PinReddit_World")
    bpy.context.scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_to_rgba("#0b0b18", 1.0)
        bg.inputs["Strength"].default_value = 0.78

    def add_area_light(name, loc, target, energy, color_hex, size):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = hex_to_rgba(color_hex)[:3]
        ldata.size = size
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (Vector(target) - lobj.location).to_track_quat("-Z", "Y").to_euler()
        link_obj(lobj, col)
        return lobj

    add_area_light("Light_Key_Gold", (-1.9, -2.3, 3.3), (0.0, 0.15, 0.20), 340.0, "#fff2d6", 2.5)
    add_area_light("Light_Fill_Arcane", (2.5, 0.3, 2.6), (0.1, 0.1, 0.15), 210.0, "#c8b2ff", 2.6)
    add_area_light("Light_Rim_Cyan", (0.2, 3.3, 2.4), (0.0, 0.35, 0.30), 230.0, "#bfe8ff", 2.2)

    cam_data = bpy.data.cameras.new("Camera_Pinball3D")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("Camera_Pinball3D", cam_data)
    cam_obj.location = Vector((-1.62, -3.55, 2.78))
    look_at = Vector((0.03, 0.12, 0.16))
    cam_obj.rotation_euler = (look_at - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj, col)
    bpy.context.scene.camera = cam_obj


def main():
    clear_scene()
    mats = build_materials()

    col_base = get_or_create_collection("01_Gabinete_y_Arquitectura")
    col_inserts = get_or_create_collection("02_Inserts_y_Geografia")
    col_walls = get_or_create_collection("03_Paredes_Carriles_Lanzador")
    col_targets = get_or_create_collection("04_Bumpers_y_Objetivos")
    col_levels = get_or_create_collection("05_Segundos_Niveles_y_Rampas")
    col_rails = get_or_create_collection("06_Rieles_Wireforms_3D")
    col_play = get_or_create_collection("07_Flippers_y_Bolas")
    col_studio = get_or_create_collection("08_Camara_y_Luces")

    build_cabinet_and_architecture(mats, col_base)
    build_playfield_inserts(mats, col_inserts)
    build_walls_and_lanes(mats, col_walls)
    build_bumpers_and_targets(mats, col_targets)
    build_multi_level_and_rails(mats, col_levels, col_rails)
    build_flippers_and_balls(mats, col_play)
    setup_studio_and_camera(col_studio)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    bpy.ops.export_scene.fbx(
        filepath=FBX_PATH,
        use_selection=False,
        object_types={"MESH", "LIGHT", "CAMERA"},
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        mesh_smooth_type="FACE",
        path_mode="AUTO",
    )
    print(f"SUCCESS: Exportado FBX en {FBX_PATH} y BLEND en {BLEND_PATH}")
    print(f"Total objetos: {len(bpy.data.objects)}, Materiales: {len(bpy.data.materials)}")


if __name__ == "__main__":
    main()
