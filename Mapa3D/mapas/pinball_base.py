"""
Nucleo compartido para generadores de mapas 3D de PinReddit (Mapa3D/mapas/).

Caracteristicas:
  - Exacta misma escala y cabina externa que PinReddit_Mapa3D_v3 (400x760 px,
    S=0.005 m, CX=200, CY=380) -> encaja 1:1 con fondo_arcade.glb y PinReddit_EscenaArcade.blend.
  - Tolerancias fisicas seguras ("Para Gemini" de mesaGemini.js) integradas de fabrica:
      * Embudos tangentes a la cara superior de los flippers (sin escalon en el eje).
      * Slingshots limpios sin postes esquineros apretados (>=26 px de holgura).
      * Compuerta one-way del carril iniciando 3 px dentro del carril.
      * Rieles y rampas con entradas despejadas (>=28 px de muros laterales).
  - Paleta alineada a Endesga 32 + compatibilidad Blender 4.5 LTS y Blender 5.x.
  - Grabador de fisica integrado: exporta <slug>_fisica.json con el mismo esquema
    de exportar_fisica.py (mesa_gemini.json), ademas de .blend, .glb y .fbx.
"""

import json
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# Escala compartida: 1 px del tablero (400x760) = 0.005 m -> mesa de 2.00 x 3.80 m
S = 0.005
CX_OFFSET = 200.0
CY_OFFSET = 380.0

# Paleta Endesga 32
E32 = {
    "void": "#181425",
    "navy": "#262b44",
    "slate": "#3a4466",
    "steel": "#5a6988",
    "silver": "#8b9bb4",
    "chrome": "#c0cbdc",
    "white": "#ffffff",
    "plum": "#3e2731",
    "mahogany": "#733e39",
    "wood": "#b86f50",
    "sand": "#e4a672",
    "cream": "#ead4aa",
    "skin": "#e8b796",
    "tan": "#c28569",
    "rust": "#be4a2f",
    "terracotta": "#d77643",
    "purple": "#68386c",
    "magenta": "#b55088",
    "hotpink": "#ff0044",
    "coral": "#f6757a",
    "red": "#e43b44",
    "crimson": "#a22633",
    "orange": "#f77622",
    "amber": "#feae34",
    "yellow": "#fee761",
    "green": "#63c74d",
    "emerald": "#3e8948",
    "darkgreen": "#265c42",
    "darkteal": "#193c3e",
    "cobalt": "#124e89",
    "blue": "#0099db",
    "cyan": "#2ce8f5",
}


def p2b(x, y, z=0.0):
    """Canvas 2D (x derecha, y hacia el jugador) -> Blender 3D (X derecha, Y norte, Z arriba)."""
    return Vector(((x - CX_OFFSET) * S, (CY_OFFSET - y) * S, z * S))


def _srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_lin(r), _srgb_to_lin(g), _srgb_to_lin(b), alpha)


def ensure_nodes(datablock):
    if getattr(datablock, "node_tree", None) is None and hasattr(datablock, "use_nodes"):
        datablock.use_nodes = True


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_mat(name, hex_col, metallic=0.1, roughness=0.45, emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    ensure_nodes(mat)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    rgba = hex_to_rgba(hex_col, 1.0)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_hex and emission_strength > 0.0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission_hex, 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    mat.diffuse_color = rgba
    return mat


def create_mesh_obj(name, bm, mat, col, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


# ---------------------------------------------------------------------------
# Grabador de Fisica (esquema 100% compatible con exportar_fisica.py / mesaGemini.js)
# ---------------------------------------------------------------------------
class MapBuilder:
    def __init__(self, source_name, niveles=None):
        self.source_name = source_name
        self.niveles = niveles or {"nivel_alto": 64.0, "nivel_medio": 48.0}
        self.piezas = []
        self.curvas = {}

    @staticmethod
    def _r(v, n=2):
        return round(float(v), n)

    def _pts2(self, pts):
        return [[self._r(p[0]), self._r(p[1])] for p in pts]

    def _pts3(self, pts):
        return [[self._r(p[0]), self._r(p[1]), self._r(p[2])] for p in pts]

    def record(self, tipo, nombre, **datos):
        self.piezas.append({"tipo": tipo, "nombre": nombre, **datos})

    def record_curve(self, nombre, pts_3d):
        self.curvas[nombre] = self._pts3(pts_3d)

    # --- Primitivas 3D + registro de fisica ---
    def add_box(self, name, x0, x1, y0, y1, z0, z1, mat, col, bevel=0.0, physics=True):
        if physics:
            self.record("caja", name, x0=self._r(x0), x1=self._r(x1), y0=self._r(y0), y1=self._r(y1), z0=self._r(z0), z1=self._r(z1))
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
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel * S, segments=1, affect="EDGES", clamp_overlap=True)
        return create_mesh_obj(name, bm, mat, col, smooth=False)

    def add_cylinder(self, name, cx, cy, z0, z1, radius, mat, col, segments=20, smooth=True, physics=True):
        if physics:
            self.record("cilindro", name, x=self._r(cx), y=self._r(cy), z0=self._r(z0), z1=self._r(z1), r=self._r(radius))
        bm = bmesh.new()
        h = (z1 - z0) * S
        center = p2b(cx, cy, (z0 + z1) * 0.5)
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=radius * S, radius2=radius * S, depth=h, matrix=Matrix.Translation(center),
        )
        return create_mesh_obj(name, bm, mat, col, smooth=smooth)

    def add_cone_frustum(self, name, cx, cy, z0, z1, r0, r1, mat, col, segments=24, smooth=True, physics=True):
        if physics:
            self.record("cono", name, x=self._r(cx), y=self._r(cy), z0=self._r(z0), z1=self._r(z1), r0=self._r(r0), r1=self._r(r1))
        bm = bmesh.new()
        h = (z1 - z0) * S
        center = p2b(cx, cy, (z0 + z1) * 0.5)
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=r0 * S, radius2=r1 * S, depth=h, matrix=Matrix.Translation(center),
        )
        return create_mesh_obj(name, bm, mat, col, smooth=smooth)

    def add_sphere(self, name, cx, cy, cz, radius, mat, col, segments=24, rings=14, physics=True):
        if physics:
            self.record("esfera", name, x=self._r(cx), y=self._r(cy), z=self._r(cz), r=self._r(radius))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(
            bm, u_segments=segments, v_segments=rings, radius=radius * S,
            matrix=Matrix.Translation(p2b(cx, cy, cz)),
        )
        return create_mesh_obj(name, bm, mat, col, smooth=True)

    def add_wall_segment(self, name, x1, y1, x2, y2, z0, z1, thickness, mat, col, cap_posts=False, cap_mat=None, physics=True):
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length < 1e-4:
            return None
        if physics:
            self.record("muro", name, a=[self._r(x1), self._r(y1)], b=[self._r(x2), self._r(y2)], z0=self._r(z0), z1=self._r(z1), grosor=self._r(thickness))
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
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(thickness * 0.16, 0.7) * S, segments=1, affect="EDGES", clamp_overlap=True)
        obj = create_mesh_obj(name, bm, mat, col, smooth=False)
        if cap_posts:
            r = thickness * 0.65
            self.add_cylinder(f"{name}_PostA", x1, y1, z0, z1 + 1.4, r, cap_mat or mat, col, segments=14, physics=physics)
            self.add_cylinder(f"{name}_PostB", x2, y2, z0, z1 + 1.4, r, cap_mat or mat, col, segments=14, physics=physics)
        return obj

    def add_polyline_wall(self, name, pts_2d, z0, z1, thickness, mat, col, physics=True):
        n = len(pts_2d)
        if n < 2:
            return None
        if physics:
            self.record("polilinea", name, puntos=self._pts2(pts_2d), z0=self._r(z0), z1=self._r(z1), grosor=self._r(thickness))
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

    def add_extruded_polygon(self, name, pts_2d, z0, z1, mat, col, bevel=0.0, physics=True):
        if physics:
            self.record("poligono", name, puntos=self._pts2(pts_2d), z0=self._r(z0), z1=self._r(z1))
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

    @staticmethod
    def catmull_rom_3d(pts, samples_per_seg=8):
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

    def add_tube_along_points(self, name, pts_3d, radius, mat, col, sides=8, physics=False):
        if physics:
            self.record("tubo", name, puntos=self._pts3(pts_3d), r=self._r(radius))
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

    def add_ribbon_track(self, name, pts_3d, half_width, thickness, mat, col):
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

    def build_elevated_ramp(
        self, name, ctrl_pts, deck_mat, wall_mat, trim_mat, glow_mat, col,
        half_width=13.5, wall_h=12.5, samples=8, pillar_indices=None, pillar_mat=None
    ):
        """Rampa elevada de metal/pista con barandales laterales y arco luminoso de entrada."""
        self.record_curve(name, ctrl_pts)
        pts = self.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
        n = len(pts)
        self.add_ribbon_track(f"{name}_Deck", pts, half_width, 3.6, deck_mat, col)
        for tag, sign in [("WallL", 1.0), ("WallR", -1.0)]:
            w_pts = []
            t_pts = []
            for i, p in enumerate(pts):
                dx = pts[min(i + 1, n - 1)].x - pts[max(i - 1, 0)].x
                dy = pts[min(i + 1, n - 1)].y - pts[max(i - 1, 0)].y
                ln = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / ln, dx / ln
                w_pts.append(Vector((p.x + nx * sign * (half_width - 0.8), p.y + ny * sign * (half_width - 0.8), p.z + wall_h * 0.5)))
                t_pts.append(Vector((p.x + nx * sign * (half_width - 0.8), p.y + ny * sign * (half_width - 0.8), p.z + wall_h)))
            self.add_ribbon_track(f"{name}_{tag}", w_pts, 1.5, wall_h, wall_mat, col)
            self.add_tube_along_points(f"{name}_{tag}Trim", t_pts, 1.3, trim_mat, col, sides=6)

        # Arco de entrada luminoso (los postes de entrada van en el borde de la rampa)
        p0, p1 = pts[0], pts[min(2, n - 1)]
        dx, dy = p1.x - p0.x, p1.y - p0.y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        ep_l = (p0.x + nx * (half_width + 1.2), p0.y + ny * (half_width + 1.2))
        ep_r = (p0.x - nx * (half_width + 1.2), p0.y - ny * (half_width + 1.2))
        self.add_cylinder(f"{name}_GatePostL", ep_l[0], ep_l[1], 0, 27.0, 2.8, trim_mat, col, segments=12, physics=False)
        self.add_cylinder(f"{name}_GatePostR", ep_r[0], ep_r[1], 0, 27.0, 2.8, trim_mat, col, segments=12, physics=False)
        self.add_wall_segment(f"{name}_GateHeader", ep_l[0], ep_l[1], ep_r[0], ep_r[1], 23.0, 29.0, 3.6, glow_mat, col, physics=False)

        if pillar_indices:
            for pi in pillar_indices:
                if 0 <= pi < n and pts[pi].z > 14.0:
                    p = pts[pi]
                    self.add_cylinder(f"{name}_Pillar_{pi}", p.x, p.y, 0.0, p.z - 3.2, 2.6, pillar_mat or trim_mat, col, segments=12, physics=False)
                    self.add_cylinder(f"{name}_PillarFoot_{pi}", p.x, p.y, 0.0, 2.4, 4.6, wall_mat, col, segments=12, physics=False)
        return pts

    def build_wireform_habitrail(
        self, name, ctrl_pts, rail_mat, guard_mat, hoop_mat, col,
        samples=7, hoop_step=6, stanchion_indices=None, stanchion_mat=None
    ):
        """Riel wireform de 4 alambres + aros en U + puntales (sin bloquear piso de fisica)."""
        self.record_curve(name, ctrl_pts)
        pts = self.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
        nw = len(pts)
        offsets = [
            ("BotL", -6.0, -2.4, rail_mat, 1.35),
            ("BotR", +6.0, -2.4, rail_mat, 1.35),
            ("TopL", -10.8, +5.6, guard_mat, 1.45),
            ("TopR", +10.8, +5.6, guard_mat, 1.45),
        ]
        for tag, ox, oz, mat, rad in offsets:
            r_pts = []
            for i, p in enumerate(pts):
                dx = pts[min(i + 1, nw - 1)].x - pts[max(i - 1, 0)].x
                dy = pts[min(i + 1, nw - 1)].y - pts[max(i - 1, 0)].y
                ln = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / ln, dx / ln
                r_pts.append(Vector((p.x + nx * ox, p.y + ny * ox, p.z + oz)))
            self.add_tube_along_points(f"{name}_{tag}", r_pts, rad, mat, col, sides=6)

        for idx in range(3, nw - 2, hoop_step):
            p = pts[idx]
            dx = pts[min(idx + 1, nw - 1)].x - pts[max(idx - 1, 0)].x
            dy = pts[min(idx + 1, nw - 1)].y - pts[max(idx - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            u_pts = [
                Vector((p.x - nx * 10.8, p.y - ny * 10.8, p.z + 5.6)),
                Vector((p.x - nx * 7.5, p.y - ny * 7.5, p.z - 3.4)),
                Vector((p.x, p.y, p.z - 4.4)),
                Vector((p.x + nx * 7.5, p.y + ny * 7.5, p.z - 3.4)),
                Vector((p.x + nx * 10.8, p.y + ny * 10.8, p.z + 5.6)),
            ]
            self.add_tube_along_points(f"{name}_Hoop_{idx}", u_pts, 1.15, hoop_mat, col, sides=5)

        if stanchion_indices:
            for si in stanchion_indices:
                if 0 <= si < nw and pts[si].z > 10.0:
                    p = pts[si]
                    self.add_cylinder(f"{name}_Stanchion_{si}", p.x, p.y, 0.0, p.z - 4.2, 1.9, stanchion_mat or rail_mat, col, segments=10, physics=False)
                    self.add_cylinder(f"{name}_StanchionFoot_{si}", p.x, p.y, 0.0, 2.2, 3.8, hoop_mat, col, segments=10, physics=False)
        return pts

    def add_arrow_insert(self, name, cx, cy, angle_rad, size, mat_glow, mat_bezel, col):
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)

        def rot(lx, ly):
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

        s = size
        bezel = [rot(s * 0.9, 0), rot(-s * 0.65, -s * 0.68), rot(-s * 0.35, 0), rot(-s * 0.65, s * 0.68)]
        inner = [rot(s * 0.68, 0), rot(-s * 0.48, -s * 0.48), rot(-s * 0.24, 0), rot(-s * 0.48, s * 0.48)]
        self.add_extruded_polygon(f"{name}_Bezel", bezel, 0.2, 1.2, mat_bezel, col, physics=False)
        self.add_extruded_polygon(f"{name}_Glow", inner, 0.4, 1.8, mat_glow, col, physics=False)

    def add_mechanical_spinner(self, name, cx, cy, z_axle, width, angle_2d, chrome_mat, pad_mat, col):
        self.record("spinner", name, x=self._r(cx), y=self._r(cy), z=self._r(z_axle), ancho=self._r(width), angulo=self._r(angle_2d, 4))
        ca, sa = math.cos(angle_2d), math.sin(angle_2d)
        hw = width * 0.5
        p1 = Vector((cx - ca * hw, cy - sa * hw, z_axle))
        p2 = Vector((cx + ca * hw, cy + sa * hw, z_axle))
        self.add_tube_along_points(f"{name}_Axle", [p1, p2], 0.9, chrome_mat, col, sides=6)
        self.add_cylinder(f"{name}_PostL", p1.x, p1.y, 0, z_axle + 3.0, 2.0, chrome_mat, col, segments=10, physics=False)
        self.add_cylinder(f"{name}_PostR", p2.x, p2.y, 0, z_axle + 3.0, 2.0, chrome_mat, col, segments=10, physics=False)
        nx, ny = -sa, ca
        hw_p = width * 0.36
        h_pad = 12.0
        tilt = 3.0
        bm = bmesh.new()
        c0 = p2b(cx - ca * hw_p, cy - sa * hw_p, z_axle)
        c1 = p2b(cx + ca * hw_p, cy + sa * hw_p, z_axle)
        c2 = p2b(cx + ca * hw_p + nx * tilt, cy + sa * hw_p + ny * tilt, z_axle - h_pad)
        c3 = p2b(cx - ca * hw_p + nx * tilt, cy - sa * hw_p + ny * tilt, z_axle - h_pad)
        thick = Vector((nx, -ny, 0)).normalized() * (0.9 * S)
        vf = [bm.verts.new(p) for p in (c0, c1, c2, c3)]
        vb = [bm.verts.new(p + thick) for p in (c0, c1, c2, c3)]
        bm.faces.new(vf)
        bm.faces.new(vb[::-1])
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((vf[i], vf[j], vb[j], vb[i]))
        create_mesh_obj(f"{name}_Blade", bm, pad_mat, col, smooth=False)

    def build_pop_bumper(self, name, cx, cy, skirt_mat, glow_mat, cap_mat, chrome_mat, col, radius=18.5):
        """Pop bumper nombrado compatible con mesaGemini.js (Bumper_*_Skirt) y juegoGemini.js (destellos)."""
        self.add_cone_frustum(f"{name}_Skirt", cx, cy, 0.5, 11.5, radius, radius * 0.82, skirt_mat, col, segments=22, physics=True)
        self.add_cylinder(f"{name}_GlowRing", cx, cy, 11.5, 17.0, radius * 0.92, glow_mat, col, segments=22, physics=False)
        self.add_cone_frustum(f"{name}_CapBase", cx, cy, 17.0, 24.5, radius * 1.04, radius * 0.80, cap_mat, col, segments=22, physics=False)
        self.add_cylinder(f"{name}_CapGem", cx, cy, 24.5, 27.5, radius * 0.45, glow_mat, col, segments=16, physics=False)
        self.add_cylinder(f"{name}_CenterPin", cx, cy, 27.5, 29.0, 2.5, chrome_mat, col, segments=10, physics=False)

    def add_roof(self, name, x0, x1, y_top, mat, col, h=20.0, slope=0.4):
        """Peaked cap over a flat-topped piece (its top edge runs along x at y_top): a ball landing on it rolls
        off one side instead of resting on the flat top."""
        rise = max(8.0, (x1 - x0) * 0.5 * slope)
        pts = [(x0, y_top + 0.5), ((x0 + x1) * 0.5, y_top - rise), (x1, y_top + 0.5)]
        self.add_extruded_polygon(name, pts, 0.0, h, mat, col, bevel=0.4, physics=True)

    def add_bank_cap(self, name, x_wall, x_face, y_top, mat, col, rise=16.0, h=18.0):
        """Wedge over the top target of a side bank: from the wall (high) down to the target's playfield face,
        so a ball falling on the bank slides back into play instead of resting on the flat top or in the gap
        between the bank and the wall."""
        side = 1.0 if x_wall > x_face else -1.0
        pts = [(x_face, y_top + 0.5), (x_wall + 2.0 * side, y_top + 0.5), (x_wall + 2.0 * side, y_top - rise)]
        if side < 0:
            pts = [pts[0], pts[2], pts[1]]
        self.add_extruded_polygon(name, pts, 0.0, h, mat, col, bevel=0.4, physics=True)

    def build_target_box(self, name, cx, cy, w, d, angle_rad, body_mat, glow_mat, col, h=20.0):
        """Standup / drop target orientado que destella al golpe (Hazard_* o Chest_Center_* o Medal_*)."""
        if abs(angle_rad) < 1e-3:
            self.add_box(f"{name}_Body", cx - w * 0.5, cx + w * 0.5, cy - d * 0.5, cy + d * 0.5, 0.5, h, body_mat, col, bevel=0.6, physics=True)
            self.add_box(f"{name}_TopGem", cx - w * 0.36, cx + w * 0.36, cy - d * 0.32, cy + d * 0.32, h, h + 3.0, glow_mat, col, physics=False)
        else:
            ca, sa = math.cos(angle_rad), math.sin(angle_rad)
            hw, hd = w * 0.5, d * 0.5
            pts = [
                (cx + (-hw) * ca - (-hd) * sa, cy + (-hw) * sa + (-hd) * ca),
                (cx + (+hw) * ca - (-hd) * sa, cy + (+hw) * sa + (-hd) * ca),
                (cx + (+hw) * ca - (+hd) * sa, cy + (+hw) * sa + (+hd) * ca),
                (cx + (-hw) * ca - (+hd) * sa, cy + (-hw) * sa + (+hd) * ca),
            ]
            self.add_extruded_polygon(f"{name}_Body", pts, 0.5, h, body_mat, col, bevel=0.5, physics=True)
            pts_g = [
                (cx + (-hw * 0.7) * ca - (-hd * 0.6) * sa, cy + (-hw * 0.7) * sa + (-hd * 0.6) * ca),
                (cx + (+hw * 0.7) * ca - (-hd * 0.6) * sa, cy + (+hw * 0.7) * sa + (-hd * 0.6) * ca),
                (cx + (+hw * 0.7) * ca - (+hd * 0.6) * sa, cy + (+hw * 0.7) * sa + (+hd * 0.6) * ca),
                (cx + (-hw * 0.7) * ca - (+hd * 0.6) * sa, cy + (-hw * 0.7) * sa + (+hd * 0.6) * ca),
            ]
            self.add_extruded_polygon(f"{name}_TopGem", pts_g, h, h + 3.0, glow_mat, col, physics=False)

    # --- Base Compartida: Gabinete + Playfield Inferior + Carril + Flippers (100% libre de atorones) ---
    def build_standard_cabinet_shell(self, theme_mats, col_base):
        """
        Gabinete exterior identico en medidas a PinReddit_Mapa3D_v3 (encaja 1:1 en fondo_arcade.glb).
        theme_mats requiere: playfield, tile, lane_floor, drain, cabinet_wood, cabinet_trim,
        side_rail, steel, chrome, dark_iron, wall_outer, rail_top, flipper_rubber, led_glow.
        """
        self.add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, theme_mats["playfield"], col_base, physics=False)
        self.add_box("LaunchLane_Floor", 366, 397, 80, 715, -0.2, 0.4, theme_mats["lane_floor"], col_base, physics=False)
        self.add_box("Drain_Pit", 20, 365, 720, 760, -2.5, 0.3, theme_mats["drain"], col_base, physics=False)
        for gx in range(135, 270, 14):
            self.add_box(f"Drain_Grate_{gx}", gx - 1.5, gx + 1.5, 728, 756, 0.2, 1.5, theme_mats["dark_iron"], col_base, physics=False)

        # Mosaico sutil del playfield (en un solo mesh liviano)
        bm_tiles = bmesh.new()
        for ty in range(22, 700, 36):
            for tx in range(28, 355, 36):
                if ((tx - 28) // 36 + (ty - 22) // 36) % 2 == 0:
                    x0, x1 = tx, min(tx + 32, 358)
                    y0, y1 = ty, min(ty + 32, 710)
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
        create_mesh_obj("Playfield_FloorTiles", bm_tiles, theme_mats["tile"], col_base)

        # Gabinete exterior (exactas dimensiones del v3)
        self.add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 46, theme_mats["cabinet_wood"], col_base, bevel=1.6, physics=False)
        self.add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 46, theme_mats["cabinet_wood"], col_base, bevel=1.6, physics=False)
        self.add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 62, theme_mats["cabinet_wood"], col_base, bevel=1.8, physics=False)
        self.add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, theme_mats["cabinet_wood"], col_base, bevel=1.6, physics=False)
        self.add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, theme_mats["cabinet_trim"], col_base, physics=False)

        self.add_box("Cabinet_SideRail_L", -3, 14, -18, 772, 46, 50, theme_mats["side_rail"], col_base, bevel=0.7, physics=False)
        self.add_box("Cabinet_SideRail_R", 404, 421, -18, 772, 46, 50, theme_mats["side_rail"], col_base, bevel=0.7, physics=False)
        self.add_box("Cabinet_LockdownBar", -8, 426, 766, 790, 22, 34, theme_mats["steel"], col_base, bevel=2.0, physics=False)
        self.add_box("Cabinet_LockdownTrim", 6, 412, 770, 786, 33.5, 35.5, theme_mats["side_rail"], col_base, bevel=0.4, physics=False)

        # Botones laterales de flipper
        for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
            bm_b = bmesh.new()
            rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
            bmesh.ops.create_cone(
                bm_b, cap_ends=True, segments=16, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S,
                matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y,
            )
            create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, theme_mats["chrome"], col_base, smooth=True)
            bm_k = bmesh.new()
            bmesh.ops.create_cone(
                bm_k, cap_ends=True, segments=16, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S,
                matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y,
            )
            create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, theme_mats["flipper_rubber"], col_base, smooth=True)

        # Arco superior continuo + riel de acero interior
        arch_pts = []
        inner_steel_pts = []
        segs = 36
        acx, acy, arx, ary = 209.0, 130.0, 189.0, 124.0
        for i in range(segs + 1):
            ang = math.pi + (math.pi * i / segs)
            arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
            inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 5.0), acy + math.sin(ang) * (ary - 5.0), 11.0)))
        self.add_polyline_wall("UpperArch_Wall", arch_pts, 0, 38, 8.0, theme_mats["wall_outer"], col_base, physics=True)
        self.add_polyline_wall("UpperArch_TopRail", arch_pts, 38, 41.5, 5.0, theme_mats["rail_top"], col_base, physics=False)
        self.add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.7, theme_mats["chrome"], col_base, sides=8)

        # Enjutas de esquina superior
        sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 130)]
        self.add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 32, theme_mats["cabinet_trim"], col_base, physics=False)
        sp_r = [(209, -8), (400, -8), (400, 130)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
        self.add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 32, theme_mats["cabinet_trim"], col_base, physics=False)

        # Delantal frontal
        apron_l = [(20, 700), (124, 748), (124, 758), (20, 758)]
        apron_r = [(365, 700), (365, 758), (276, 758), (276, 748)]
        self.add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 24, theme_mats["cabinet_wood"], col_base, bevel=1.0, physics=True)
        self.add_wall_segment("Apron_Wing_Left_Trim", 20, 700, 124, 748, 23, 26.5, 4.5, theme_mats["rail_top"], col_base, physics=False)
        self.add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 24, theme_mats["cabinet_wood"], col_base, bevel=1.0, physics=True)
        self.add_wall_segment("Apron_Wing_Right_Trim", 365, 700, 276, 748, 23, 26.5, 4.5, theme_mats["rail_top"], col_base, physics=False)

    def build_standard_walls_and_lower_playfield(self, theme_mats, col_walls, col_play):
        """
        Paredes perimetrales, carril de lanzamiento con plunger + compuerta one-way,
        inlanes/outlanes, embudos tangentes, slingshots sin atorones, flippers y poste central.
        """
        # Paredes exteriores del tablero (izquierda y derecha del carril)
        self.add_wall_segment("Wall_Left_Main", 20, 130, 20, 700, 0, 34, 7.0, theme_mats["wall_outer"], col_walls, physics=True)
        self.add_wall_segment("Wall_Left_TopRail", 20, 130, 20, 700, 34, 37.5, 4.5, theme_mats["rail_top"], col_walls, physics=False)
        self.add_wall_segment("Wall_Right_Outer", 398, 130, 398, 725, 0, 34, 7.0, theme_mats["wall_outer"], col_walls, physics=True)
        self.add_wall_segment("Wall_Right_TopRail", 398, 130, 398, 725, 34, 37.5, 4.5, theme_mats["rail_top"], col_walls, physics=False)

        # Divisor del carril de lanzamiento (x=362) + pared inferior del carril
        self.add_wall_segment("LaunchLane_Divider", 362, 118, 362, 718, 0, 28, 6.0, theme_mats["wall_outer"], col_walls, cap_posts=True, cap_mat=theme_mats["rail_top"], physics=True)
        self.add_wall_segment("LaunchLane_BottomWall", 362, 718, 398, 718, 0, 26, 6.0, theme_mats["wall_outer"], col_walls, physics=True)

        # Compuerta one-way arriba del carril (empieza 3 px adentro para evitar atorones!)
        gate_pts = [Vector((365.0, 108.0, 22.0)), Vector((396.0, 108.0, 22.0))]
        self.add_tube_along_points("Launch_OneWay_Axle", gate_pts, 1.3, theme_mats["chrome"], col_walls, sides=8, physics=True)
        for gx in (372, 380, 388):
            self.add_tube_along_points(
                f"Launch_OneWay_Wire_{gx}",
                [Vector((gx, 108.0, 22.0)), Vector((gx, 113.0, 7.0))],
                0.7, theme_mats["chrome"], col_walls, sides=5, physics=False,
            )

        # 6 LEDs de skill shot en el carril
        for idx, ly in enumerate(range(138, 258, 22)):
            self.add_cylinder(f"SkillShot_LED_{idx+1}", 380, ly, 0.3, 1.6, 4.4, theme_mats["led_glow"], col_walls, segments=12, physics=False)

        # Plunger de resorte mecanico (sobresale por el frente derecho x=378)
        self.add_cylinder("Plunger_Plate", 378, 706, 1.5, 19.5, 9.0, theme_mats["dark_iron"], col_walls, segments=16, physics=False)
        self.add_tube_along_points("Plunger_Rod", [Vector((378, 706, 10.2)), Vector((378, 825, 10.2))], 2.6, theme_mats["chrome"], col_walls, sides=10)
        self.add_sphere("Plunger_HandleKnob", 378, 828, 10.2, 9.5, theme_mats["plunger_knob"], col_walls, segments=16, rings=10, physics=False)
        # Espiral del resorte
        spring_pts = []
        for k in range(36):
            t = k / 35.0
            ang = t * 6.0 * 2.0 * math.pi
            spring_pts.append(Vector((378 + math.cos(ang) * 5.2, 712 + t * 52.0, 10.2 + math.sin(ang) * 5.2)))
        self.add_tube_along_points("Plunger_Spring", spring_pts, 1.0, theme_mats["chrome"], col_walls, sides=5)

        # Divisores Inlane / Outlane (x=62 y x=338, espacio amplio >=34 px!)
        self.add_wall_segment("Divider_Inlane_Left", 62, 548, 62, 655, 0, 22, 5.5, theme_mats["wall_outer"], col_walls, cap_posts=True, cap_mat=theme_mats["rail_top"], physics=True)
        self.add_wall_segment("Divider_Inlane_Right", 338, 548, 338, 655, 0, 22, 5.5, theme_mats["wall_outer"], col_walls, cap_posts=True, cap_mat=theme_mats["rail_top"], physics=True)
        # Guias de outlane abajo -> drenaje limpio
        self.add_wall_segment("Outlane_Guide_Left", 20, 658, 62, 686, 0, 20, 5.5, theme_mats["wall_outer"], col_walls, physics=True)
        self.add_wall_segment("Outlane_Guide_Right", 362, 658, 338, 686, 0, 20, 5.5, theme_mats["wall_outer"], col_walls, physics=True)

        # Embudos tangentes exactos a la cara superior de los flippers (FIX mesaGemini.js!)
        self.add_wall_segment("Funnel_Left", 62, 655, 131.0, 680.3, 0, 20, 6.0, theme_mats["chrome"], col_walls, physics=True)
        self.add_wall_segment("Funnel_Right", 338, 655, 269.0, 680.3, 0, 20, 6.0, theme_mats["chrome"], col_walls, physics=True)

        # Slingshots con holgura segura >=26 px respecto a divisores y embudos (FIX mesaGemini.js!)
        sl_l = [(88, 594), (124, 624), (92, 636)]
        sl_r = [(312, 594), (276, 624), (308, 636)]
        self.add_extruded_polygon("Slingshot_Left_Rubber", sl_l, 1.5, 17.5, theme_mats["slingshot_body"], col_walls, bevel=0.8, physics=True)
        self.add_extruded_polygon("Slingshot_Right_Rubber", sl_r, 1.5, 17.5, theme_mats["slingshot_body"], col_walls, bevel=0.8, physics=True)
        self.add_cylinder("Slingshot_Left_Cap", 101, 618, 17.5, 21.5, 6.0, theme_mats["led_glow"], col_walls, segments=14, physics=False)
        self.add_cylinder("Slingshot_Right_Cap", 299, 618, 17.5, 21.5, 6.0, theme_mats["led_glow"], col_walls, segments=14, physics=False)

        # Flechas luminosas de inlane (dentro de los divisores x=78 y x=322) y outlane (afuera x=41 y x=350)
        self.add_arrow_insert("Arrow_Inlane_L", 78, 616, math.pi * 0.5, 8.5, theme_mats["inlane_glow"], theme_mats["dark_iron"], col_walls)
        self.add_arrow_insert("Arrow_Inlane_R", 322, 616, math.pi * 0.5, 8.5, theme_mats["inlane_glow"], theme_mats["dark_iron"], col_walls)
        self.add_arrow_insert("Arrow_Outlane_L", 41, 616, math.pi * 0.5, 8.0, theme_mats["outlane_glow"], theme_mats["dark_iron"], col_walls)
        self.add_arrow_insert("Arrow_Outlane_R", 350, 616, math.pi * 0.5, 8.0, theme_mats["outlane_glow"], theme_mats["dark_iron"], col_walls)

        # Flippers conicos exactos compatibles con paleta() de mesaGemini.js y juegoGemini.js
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
            self.add_extruded_polygon(f"{name}_Rubber", pts_outer, 1.5, 17.5, theme_mats["flipper_rubber"], col_play, bevel=1.0, physics=True)
            self.add_extruded_polygon(f"{name}_Core", pts_inner, 16.5, 19.5, theme_mats["flipper_body"], col_play, bevel=0.4, physics=False)
            self.add_cylinder(f"{name}_PivotBolt", px, py, 0, 21.2, 4.2, theme_mats["chrome"], col_play, segments=14, physics=False)

        make_flipper("Flipper_Left", 128.0, 685.0, 0.524, 60.0)
        make_flipper("Flipper_Right", 272.0, 685.0, math.pi - 0.524, 60.0)

        # Poste central
        self.add_cylinder("CenterPost_GlowBase", 200, 705, 0.3, 1.6, 8.8, theme_mats["outlane_glow"], col_play, segments=16, physics=False)
        self.add_cylinder("CenterPost_Rubber", 200, 705, 1.2, 17.5, 6.2, theme_mats["flipper_body"], col_play, segments=16, physics=True)
        self.add_cylinder("CenterPost_Pin", 200, 705, 0, 21.0, 3.4, theme_mats["chrome"], col_play, segments=12, physics=False)

        # Bola principal en carril de lanzamiento (requerida por mesaGemini.js)
        self.add_sphere("Pinball_LaunchLane", 378.0, 690.0, 10.2, 10.0, theme_mats["chrome"], col_play, segments=22, rings=12, physics=True)

    def setup_studio_and_cameras(self, col_studio, key_hex="#fff2d6", fill_hex="#c8b2ff", rim_hex="#bfe8ff"):
        world = bpy.data.worlds.new("PinReddit_MapWorld")
        ensure_nodes(world)
        bpy.context.scene.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Color"].default_value = hex_to_rgba(E32["void"], 1.0)
            bg.inputs["Strength"].default_value = 0.65

        def add_area(name, loc, target, energy, color_hex, size):
            ldata = bpy.data.lights.new(name=name, type="AREA")
            ldata.energy = energy
            ldata.color = hex_to_rgba(color_hex)[:3]
            ldata.size = size
            lobj = bpy.data.objects.new(name=name, object_data=ldata)
            lobj.location = Vector(loc)
            lobj.rotation_euler = (Vector(target) - lobj.location).to_track_quat("-Z", "Y").to_euler()
            link_obj(lobj, col_studio)
            return lobj

        add_area("Light_Key", (-1.9, -2.3, 3.3), (0.0, 0.15, 0.20), 340.0, key_hex, 2.5)
        add_area("Light_Fill", (2.5, 0.3, 2.6), (0.1, 0.1, 0.15), 220.0, fill_hex, 2.6)
        add_area("Light_Rim", (0.2, 3.3, 2.4), (0.0, 0.35, 0.30), 230.0, rim_hex, 2.2)

        # Camara 3/4 mockup
        cdata = bpy.data.cameras.new("Camera_Pinball3D")
        cdata.lens = 35.0
        cobj = bpy.data.objects.new("Camera_Pinball3D", cdata)
        cobj.location = Vector((-1.62, -3.55, 2.78))
        cobj.rotation_euler = (Vector((0.03, 0.12, 0.16)) - cobj.location).to_track_quat("-Z", "Y").to_euler()
        link_obj(cobj, col_studio)
        bpy.context.scene.camera = cobj

        # Camara ortografica superior para inspeccion de layout/fisica
        tdata = bpy.data.cameras.new("Camera_TopDown")
        tdata.type = "ORTHO"
        tdata.ortho_scale = 4.65
        tobj = bpy.data.objects.new("Camera_TopDown", tdata)
        tobj.location = Vector((0.05, -0.06, 5.5))
        tobj.rotation_euler = (0.0, 0.0, 0.0)
        link_obj(tobj, col_studio)

    def export_map_bundle(self, out_dir, slug):
        """Guarda .blend, .glb (mallas sin luces/camaras), .fbx y _fisica.json."""
        os.makedirs(out_dir, exist_ok=True)
        blend_path = os.path.join(out_dir, f"{slug}.blend")
        glb_path = os.path.join(out_dir, f"{slug}.glb")
        fbx_path = os.path.join(out_dir, f"{slug}.fbx")
        json_path = os.path.join(out_dir, f"{slug}_fisica.json")

        sc = bpy.context.scene
        engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
        sc.render.resolution_x = 540
        sc.render.resolution_y = 960

        bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)

        # GLB: solo mallas (compatible directo con GLTFLoader + scale.setScalar(200) de juegoGemini.js)
        bpy.ops.object.select_all(action="DESELECT")
        mesh_count = 0
        for obj in bpy.context.scene.objects:
            if obj.type == "MESH":
                obj.select_set(True)
                mesh_count += 1

        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
            export_materials="EXPORT",
            export_cameras=False,
            export_lights=False,
        )

        bpy.ops.export_scene.fbx(
            filepath=fbx_path,
            use_selection=False,
            object_types={"MESH", "LIGHT", "CAMERA"},
            apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z",
            axis_up="Y",
            bake_space_transform=True,
            mesh_smooth_type="FACE",
            path_mode="AUTO",
        )

        datos = {
            "fuente": f"Mapa3D/mapas/{self.source_name}",
            "mesa": {"ancho": 400, "alto": 760},
            "niveles": self.niveles,
            "curvas": self.curvas,
            "piezas": self.piezas,
        }
        with open(json_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)

        glb_kb = os.path.getsize(glb_path) / 1024.0
        print(f"SUCCESS [{slug}]: {mesh_count} mallas | GLB {glb_kb:.1f} KB | {len(self.piezas)} piezas fisica | {len(self.curvas)} curvas")
        return {"blend": blend_path, "glb": glb_path, "fbx": fbx_path, "json": json_path}
