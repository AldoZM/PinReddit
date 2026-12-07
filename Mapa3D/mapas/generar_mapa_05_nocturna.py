"""
Mapa 05: METROPOLIS NOCTURNA (PinReddit)
Layout 3D fiel a la referencia fotografica del tablero moderno de pinball urbano neon:
  - Respaldo skyline 3D en capas con siluetas inclinadas/escalonadas contorneadas en neon verde
  - Galeria superior izquierda de 3 aros rojos brillantes + chute metalico descendente
  - Domo metalico plateado brillante (giro 180 grados) + rampa metalica izquierda con emblema rojo
  - Riel wireform izquierdo pasando sobre el medallon plateado esculpido -> inlane izquierdo
  - Disco espiral rojo + banco inclinado de 4 blancos cian + callejon carmesi con kickout
  - Rampa metalica central en U elevada sobre auto deportivo negro 3D (con faros blancos visibles)
  - Torre hotel iluminada curva (ventanas blancas en cuadricula + azotea cobre/esmeralda + toldo rojo + 6 monedas)
  - Manifold desviador arriba-derecha -> riel wireform diagonal cruzando todo el tablero al inlane izquierdo
    + doble banco apilado de wireforms pegados al flanco derecho -> inlane derecho
  - Caja de madera con 5 listones en flanco derecho + 3 blancos cian + cumulo de monedas doradas + bumper ambar
  - Abanico radial de 6 tiros con triangulos azul cobalto + barras diagonales neon verde/rosa + gran anillo central cian
  - Slingshots altos con borde neon verde/cian y domos rojos, flippers blancos con goma oscura, medallon central rojo,
    delantal esculpido con doble borde neon rosa/cian, espadas cruzadas con empunadura y boton verde en lockdown bar.

Escala 1:1 con pinball_base.py / PinReddit_Mapa3D_v3 (400x760 px, S=0.005 m, encaja con fondo_arcade.glb).
Tolerancias fisicas seguras integradas (embudos tangentes, canales >= 26.5 px, cero bolsas sin salida).

Uso:
  "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Blender\\blender.exe" --background --factory-startup --python generar_mapa_05_nocturna.py
"""

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bpy
import bmesh
from mathutils import Vector, Matrix
from pinball_base import (
    E32, S, p2b, MapBuilder, clear_scene, get_or_create_collection,
    make_mat, create_mesh_obj,
)

# Centro exacto del area jugable (entre Wall_Left x=23.5 y LaunchLane_Divider x=359.0)
CX_PLAY = 191.0


def build_materials():
    # Nota EEVEE AgX + Three.js:
    # - Emission Strength moderado (1.05..1.55) conserva rojos, rosas, verdes y cianes profundos sin blanquearlos en AgX.
    # - Metales brillantes usan metallic=0.52..0.64 con Base Color claro para lucir plateados tanto en EEVEE como en MeshToonMaterial.
    return {
        # Tablero y pisos por zona (paleta Endesga 32 fiel a la foto)
        "playfield_blue": make_mat("N_PlayfieldBlue", E32["cobalt"], metallic=0.08, roughness=0.40),
        "playfield_deep": make_mat("N_PlayfieldDeep", "#0d2b57", metallic=0.10, roughness=0.42),
        "playfield_navy": make_mat("N_PlayfieldNavy", E32["navy"], metallic=0.10, roughness=0.42),
        "playfield_void": make_mat("N_PlayfieldVoid", E32["void"], metallic=0.08, roughness=0.48),
        "playfield_slate": make_mat("N_PlayfieldSlate", E32["slate"], metallic=0.14, roughness=0.40),
        "alley_crimson": make_mat("N_AlleyCrimson", E32["crimson"], metallic=0.10, roughness=0.34, emission_hex=E32["crimson"], emission_strength=0.25),
        "alley_red": make_mat("N_AlleyRed", E32["red"], metallic=0.08, roughness=0.32, emission_hex=E32["crimson"], emission_strength=0.45),
        "lane_floor": make_mat("N_LaneFloor", "#100e1c", metallic=0.10, roughness=0.40),
        "drain": make_mat("N_Drain", "#080710", metallic=0.08, roughness=0.70),

        # Gabinete negro mate moderno
        "cabinet_black": make_mat("N_CabinetBlack", E32["void"], metallic=0.14, roughness=0.50),
        "cabinet_trim": make_mat("N_CabinetTrim", E32["navy"], metallic=0.28, roughness=0.42),
        "lockdown_dark": make_mat("N_LockdownDark", "#222434", metallic=0.35, roughness=0.38),

        # Metales: acero cepillado brillante, cromo luminoso, gunmetal, oro, cobre
        "dark_iron": make_mat("N_DarkIron", E32["navy"], metallic=0.55, roughness=0.36),
        "gunmetal": make_mat("N_Gunmetal", E32["steel"], metallic=0.52, roughness=0.28),
        "steel": make_mat("N_BrushedSteel", E32["chrome"], metallic=0.50, roughness=0.22),
        "chrome": make_mat("N_ChromeMirror", E32["white"], metallic=0.58, roughness=0.12),
        "silver_coin": make_mat("N_SilverCoin", E32["chrome"], metallic=0.48, roughness=0.22),
        "gold_metal": make_mat("N_GoldMetal", E32["amber"], metallic=0.62, roughness=0.22, emission_hex=E32["amber"], emission_strength=0.22),
        "copper": make_mat("N_CopperRoof", E32["terracotta"], metallic=0.45, roughness=0.36),

        # Maderas, estructuras y graficos estilizados
        "crate_wood": make_mat("N_CrateWood", E32["mahogany"], metallic=0.04, roughness=0.60),
        "crate_dark": make_mat("N_CrateDark", E32["plum"], metallic=0.06, roughness=0.66),
        "crate_trim": make_mat("N_CrateTrim", E32["cream"], metallic=0.06, roughness=0.46),
        "car_body": make_mat("N_CarBlack", "#1c2030", metallic=0.45, roughness=0.18),
        "car_trim": make_mat("N_CarTrim", E32["steel"], metallic=0.50, roughness=0.24),
        "car_glass": make_mat("N_CarGlass", E32["blue"], metallic=0.25, roughness=0.14),
        "tower_body": make_mat("N_TowerBody", E32["navy"], metallic=0.38, roughness=0.34),
        "tower_emerald": make_mat("N_TowerEmerald", E32["emerald"], metallic=0.12, roughness=0.36, emission_hex=E32["green"], emission_strength=0.35),
        "building_dark": make_mat("N_SkylineDark", E32["navy"], metallic=0.18, roughness=0.44),
        "building_mid": make_mat("N_SkylineMid", E32["slate"], metallic=0.20, roughness=0.40),
        "building_purple": make_mat("N_SkylinePurple", E32["purple"], metallic=0.18, roughness=0.40),
        "plastic_blue": make_mat("N_PlasticBlue", E32["cobalt"], metallic=0.12, roughness=0.26),
        "plastic_dark": make_mat("N_PlasticDark", E32["void"], metallic=0.15, roughness=0.30),
        "crest_magenta": make_mat("N_CrestMagenta", E32["purple"], metallic=0.10, roughness=0.30, emission_hex=E32["magenta"], emission_strength=0.62),
        "crest_purple": make_mat("N_CrestPurple", E32["purple"], metallic=0.14, roughness=0.32),

        # Flippers blancos con goma negra + plunger
        "flipper_body": make_mat("N_FlipperWhite", E32["white"], metallic=0.05, roughness=0.20, emission_hex=E32["white"], emission_strength=0.25),
        "flipper_rubber": make_mat("N_FlipperDarkRubber", E32["void"], metallic=0.04, roughness=0.58),
        "plunger_knob": make_mat("N_PlungerKnob", E32["chrome"], metallic=0.58, roughness=0.20),

        # Neones, inserts y luces emisivas calibradas para Endesga 32 (Three.js PALETTE_SHADER) + EEVEE AgX
        # Base oscura + emision pura evita que diffuse+emissive sature a beige/marron al cuantizar a Endesga 32!
        "neon_green": make_mat("N_NeonGreen", E32["darkgreen"], metallic=0.05, roughness=0.22, emission_hex=E32["green"], emission_strength=0.92),
        "neon_cyan": make_mat("N_NeonCyan", E32["blue"], metallic=0.05, roughness=0.20, emission_hex=E32["cyan"], emission_strength=0.95),
        "neon_blue": make_mat("N_NeonBlue", E32["cobalt"], metallic=0.05, roughness=0.22, emission_hex=E32["blue"], emission_strength=0.95),
        "neon_pink": make_mat("N_NeonPink", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["hotpink"], emission_strength=0.92),
        "neon_magenta": make_mat("N_NeonMagenta", E32["purple"], metallic=0.05, roughness=0.22, emission_hex=E32["magenta"], emission_strength=0.85),
        "neon_red": make_mat("N_NeonRed", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["red"], emission_strength=0.85),
        "neon_crimson": make_mat("N_NeonCrimson", E32["plum"], metallic=0.08, roughness=0.24, emission_hex=E32["crimson"], emission_strength=0.75),
        "neon_orange": make_mat("N_NeonOrange", E32["rust"], metallic=0.05, roughness=0.20, emission_hex=E32["orange"], emission_strength=0.90),
        "neon_amber": make_mat("N_NeonAmber", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.90),
        "neon_yellow": make_mat("N_NeonYellow", E32["amber"], metallic=0.05, roughness=0.20, emission_hex=E32["yellow"], emission_strength=0.92),
        "neon_white": make_mat("N_NeonWhite", E32["chrome"], metallic=0.04, roughness=0.18, emission_hex=E32["white"], emission_strength=1.00),
        "bumper_skirt": make_mat("N_BumperSkirt", E32["white"], metallic=0.10, roughness=0.26),
        "bumper_cap_red": make_mat("N_BumperCapRed", E32["crimson"], metallic=0.18, roughness=0.24),
        "bumper_cap_gold": make_mat("N_BumperCapGold", E32["amber"], metallic=0.35, roughness=0.22, emission_hex=E32["amber"], emission_strength=0.35),
    }


# ---------------------------------------------------------------------------
# Primitivas especializadas para geometria autentica de pinball moderno
# ---------------------------------------------------------------------------
def add_ring_flat(name, cx, cy, r_in, r_out, z0, z1, mat, col, segs=36):
    bm = bmesh.new()
    in_b, out_b, in_t, out_t = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        in_b.append(bm.verts.new(p2b(cx + ca * r_in, cy + sa * r_in, z0)))
        out_b.append(bm.verts.new(p2b(cx + ca * r_out, cy + sa * r_out, z0)))
        in_t.append(bm.verts.new(p2b(cx + ca * r_in, cy + sa * r_in, z1)))
        out_t.append(bm.verts.new(p2b(cx + ca * r_out, cy + sa * r_out, z1)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((in_t[i], out_t[i], out_t[j], in_t[j]))
        bm.faces.new((out_b[i], in_b[i], in_b[j], out_b[j]))
        bm.faces.new((out_b[i], out_b[j], out_t[j], out_t[i]))
        bm.faces.new((in_b[j], in_b[i], in_t[i], in_t[j]))
    return create_mesh_obj(name, bm, mat, col, smooth=True)


def add_tilted_ring(name, cx, cy, cz, r_in, r_out, thickness, tilt_deg, mat, col, segs=22):
    """Aro inclinado hacia la camara/arriba para que se vea nitido en vista superior y 3/4."""
    bm = bmesh.new()
    ht = thickness * 0.5
    tilt = math.radians(tilt_deg)
    ct, st = math.cos(tilt), math.sin(tilt)
    in_f, out_f, in_b, out_b = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for rad, lst_f, lst_b in [(r_in, in_f, in_b), (r_out, out_f, out_b)]:
            lx, ly, lz = ca * rad, sa * rad * st, sa * rad * ct
            # Offset a lo largo de la normal (0, ct, -st)
            ny, nz = ct * ht, -st * ht
            lst_f.append(bm.verts.new(p2b(cx + lx, cy + ly + ny, cz + lz - nz)))
            lst_b.append(bm.verts.new(p2b(cx + lx, cy + ly - ny, cz + lz + nz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((in_f[i], out_f[i], out_f[j], in_f[j]))
        bm.faces.new((out_b[i], in_b[i], in_b[j], out_b[j]))
        bm.faces.new((out_b[i], out_b[j], out_f[j], out_f[i]))
        bm.faces.new((in_b[j], in_b[i], in_f[i], in_f[j]))
    return create_mesh_obj(name, bm, mat, col, smooth=True)


def add_diamond_insert(name, cx, cy, rx, ry, angle_rad, mat_glow, mat_bezel, col, z_top=1.7):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    def rot(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    outer = [rot(0, -ry), rot(rx, 0), rot(0, ry), rot(-rx, 0)]
    inner = [rot(0, -ry * 0.70), rot(rx * 0.70, 0), rot(0, ry * 0.70), rot(-rx * 0.70, 0)]
    for suffix, pts, z0, z1, mat in [
        ("Bezel", outer, 0.25, 1.15, mat_bezel),
        ("Glow", inner, 0.45, z_top, mat_glow),
    ]:
        bm = bmesh.new()
        bot = [bm.verts.new(p2b(x, y, z0)) for x, y in pts]
        top = [bm.verts.new(p2b(x, y, z1)) for x, y in pts]
        bm.faces.new(bot[::-1])
        bm.faces.new(top)
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        create_mesh_obj(f"{name}_{suffix}", bm, mat, col, smooth=False)


def add_tall_triangle_insert(name, cx, cy, length, half_w, angle_rad, mat_glow, mat_bezel, col):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    def rot(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    outer = [rot(length * 0.65, 0), rot(-length * 0.45, -half_w), rot(-length * 0.45, half_w)]
    inner = [rot(length * 0.50, 0), rot(-length * 0.34, -half_w * 0.70), rot(-length * 0.34, half_w * 0.70)]
    for suffix, pts, z0, z1, mat in [
        ("Bezel", outer, 0.25, 1.15, mat_bezel),
        ("Glow", inner, 0.45, 1.85, mat_glow),
    ]:
        bm = bmesh.new()
        bot = [bm.verts.new(p2b(x, y, z0)) for x, y in pts]
        top = [bm.verts.new(p2b(x, y, z1)) for x, y in pts]
        bm.faces.new(bot[::-1])
        bm.faces.new(top)
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        create_mesh_obj(f"{name}_{suffix}", bm, mat, col, smooth=False)


def build_metal_channel_ramp(
    b, name, ctrl_pts, deck_mat, wall_mat, rim_mat, col,
    half_width=13.5, wall_h=11.5, samples=9, pillar_indices=None, pillar_mat=None,
    entry_flares=True, record=True
):
    """Rampa metalica moderna estilo Stern: canal de acero cepillado con paredes laterales y borde cromado."""
    if record:
        b.record_curve(name, ctrl_pts)
    pts = b.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    n = len(pts)
    b.add_ribbon_track(f"{name}_Deck", pts, half_width, 2.8, deck_mat, col)
    for tag, sign in [("WallL", 1.0), ("WallR", -1.0)]:
        w_pts = []
        t_pts = []
        for i, p in enumerate(pts):
            dx = pts[min(i + 1, n - 1)].x - pts[max(i - 1, 0)].x
            dy = pts[min(i + 1, n - 1)].y - pts[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            flare = (1.8 * (1.0 - i / 4.0)) if (entry_flares and i < 4) else 0.0
            off = half_width - 0.7 + flare
            w_pts.append(Vector((p.x + nx * sign * off, p.y + ny * sign * off, p.z + wall_h * 0.52)))
            t_pts.append(Vector((p.x + nx * sign * off, p.y + ny * sign * off, p.z + wall_h)))
        b.add_ribbon_track(f"{name}_{tag}", w_pts, 1.35, wall_h, wall_mat, col)
        b.add_tube_along_points(f"{name}_{tag}Rim", t_pts, 1.25, rim_mat, col, sides=6)

    p0, p1 = pts[0], pts[min(2, n - 1)]
    dx, dy = p1.x - p0.x, p1.y - p0.y
    ln = math.hypot(dx, dy) or 1.0
    tx, ty = dx / ln, dy / ln
    nx, ny = -ty, tx
    hw = half_width + 1.0
    flap = [
        (p0.x - tx * 7.0 + nx * hw, p0.y - ty * 7.0 + ny * hw),
        (p0.x - tx * 7.0 - nx * hw, p0.y - ty * 7.0 - ny * hw),
        (p0.x + tx * 3.0 - nx * (hw - 0.8), p0.y + ty * 3.0 - ny * (hw - 0.8)),
        (p0.x + tx * 3.0 + nx * (hw - 0.8), p0.y + ty * 3.0 + ny * (hw - 0.8)),
    ]
    b.add_extruded_polygon(f"{name}_EntryFlap", flap, 0.3, 1.5, rim_mat, col, physics=False)

    ep_l = (p0.x + nx * (half_width + 2.2), p0.y + ny * (half_width + 2.2))
    ep_r = (p0.x - nx * (half_width + 2.2), p0.y - ny * (half_width + 2.2))
    b.add_cylinder(f"{name}_MouthPostL", ep_l[0], ep_l[1], 0.0, 22.0, 2.3, rim_mat, col, segments=12, physics=False)
    b.add_cylinder(f"{name}_MouthPostR", ep_r[0], ep_r[1], 0.0, 22.0, 2.3, rim_mat, col, segments=12, physics=False)

    if pillar_indices:
        for pi in pillar_indices:
            if 0 <= pi < n and pts[pi].z > 16.0:
                p = pts[pi]
                b.add_cylinder(f"{name}_Pillar_{pi}", p.x, p.y, 0.0, p.z - 2.6, 2.0, pillar_mat or rim_mat, col, segments=10, physics=False)
                b.add_cylinder(f"{name}_PillarFoot_{pi}", p.x, p.y, 0.0, 2.0, 3.8, wall_mat, col, segments=10, physics=False)
    return pts


def build_sleek_wireform(
    b, name, ctrl_pts, rail_mat, guard_mat, hoop_mat, col,
    samples=8, hoop_step=7, stanchion_indices=None, record=True
):
    if record:
        b.record_curve(name, ctrl_pts)
    pts = b.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    nw = len(pts)
    offsets = [
        ("BotL", -5.0, -2.0, rail_mat, 1.10),
        ("BotR", +5.0, -2.0, rail_mat, 1.10),
        ("TopL", -9.2, +4.8, guard_mat, 1.20),
        ("TopR", +9.2, +4.8, guard_mat, 1.20),
    ]
    for tag, ox, oz, mat, rad in offsets:
        r_pts = []
        for i, p in enumerate(pts):
            dx = pts[min(i + 1, nw - 1)].x - pts[max(i - 1, 0)].x
            dy = pts[min(i + 1, nw - 1)].y - pts[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            r_pts.append(Vector((p.x + nx * ox, p.y + ny * ox, p.z + oz)))
        b.add_tube_along_points(f"{name}_{tag}", r_pts, rad, mat, col, sides=6)

    for idx in range(3, nw - 2, hoop_step):
        p = pts[idx]
        dx = pts[min(idx + 1, nw - 1)].x - pts[max(idx - 1, 0)].x
        dy = pts[min(idx + 1, nw - 1)].y - pts[max(idx - 1, 0)].y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        u_pts = [
            Vector((p.x - nx * 9.2, p.y - ny * 9.2, p.z + 4.8)),
            Vector((p.x - nx * 6.4, p.y - ny * 6.4, p.z - 2.8)),
            Vector((p.x, p.y, p.z - 3.6)),
            Vector((p.x + nx * 6.4, p.y + ny * 6.4, p.z - 2.8)),
            Vector((p.x + nx * 9.2, p.y + ny * 9.2, p.z + 4.8)),
        ]
        b.add_tube_along_points(f"{name}_Hoop_{idx}", u_pts, 0.95, hoop_mat, col, sides=5)

    if stanchion_indices:
        for si in stanchion_indices:
            if 0 <= si < nw and pts[si].z > 12.0:
                p = pts[si]
                b.add_cylinder(f"{name}_Stanchion_{si}", p.x, p.y, 0.0, p.z - 3.6, 1.5, rail_mat, col, segments=10, physics=False)
                b.add_cylinder(f"{name}_Foot_{si}", p.x, p.y, 0.0, 2.0, 3.2, hoop_mat, col, segments=10, physics=False)
    return pts


def build_silver_half_dome(b, cx, cy, cz, radius, mats, col):
    """Domo plateado brillante de giro 180 grados en la cima de la rampa izquierda."""
    bm = bmesh.new()
    segs_u = 30
    segs_v = 12
    rings = []
    for iv in range(segs_v + 1):
        phi = (math.pi * 0.50) * (iv / segs_v)
        r_ring = radius * math.cos(phi)
        z_ring = cz + radius * 0.68 * math.sin(phi)
        ring = []
        for iu in range(segs_u):
            theta = 2.0 * math.pi * iu / segs_u
            ring.append(bm.verts.new(p2b(cx + math.cos(theta) * r_ring, cy + math.sin(theta) * r_ring, z_ring)))
        rings.append(ring)
    for iv in range(segs_v):
        for iu in range(segs_u):
            inext = (iu + 1) % segs_u
            bm.faces.new((rings[iv][iu], rings[iv][inext], rings[iv + 1][inext], rings[iv + 1][iu]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=2.6 * S)
    create_mesh_obj("SilverDome_Hood", bm, mats["steel"], col, smooth=True)

    # Costilla estructural cromada y arcos reflectantes sobre el domo
    rib_pts = []
    for k in range(15):
        t = k / 14.0
        ang = -math.pi * 0.45 + math.pi * 0.90 * t
        px = cx + math.cos(ang) * (radius + 0.8) * 0.95
        py = cy - math.sin(ang) * (radius + 0.8) * 0.32
        pz = cz + math.cos(ang) * radius * 0.70
        rib_pts.append(Vector((px, py, pz)))
    b.add_tube_along_points("SilverDome_TopRib", rib_pts, 1.9, mats["chrome"], col, sides=8)

    add_ring_flat("SilverDome_BaseFlange", cx, cy, radius - 3.5, radius + 3.2, cz - 2.4, cz + 1.6, mats["chrome"], col, segs=32)
    b.add_cylinder("SilverDome_CapScrew", cx, cy, cz + radius * 0.66, cz + radius * 0.75, 4.0, mats["chrome"], col, segments=16, physics=False)
    b.add_cylinder("SilverDome_SupportL", cx - radius * 0.72, cy - radius * 0.4, 0.0, cz, 2.0, mats["gunmetal"], col, segments=10, physics=False)
    b.add_cylinder("SilverDome_SupportTop", cx, cy - radius * 0.82, 0.0, cz, 2.0, mats["gunmetal"], col, segments=10, physics=False)


# ---------------------------------------------------------------------------
# 1. Gabinete exterior (exactas dimensiones del v3) + Delantal esculpido neon
# ---------------------------------------------------------------------------
def build_cabinet_and_apron(b, mats, col_base):
    b.add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, mats["playfield_navy"], col_base, physics=False)
    b.add_box("LaunchLane_Floor", 364, 397, 80, 725, -0.2, 0.5, mats["lane_floor"], col_base, physics=False)
    b.add_box("Drain_Pit", 20, 362, 695, 760, -2.5, 0.3, mats["drain"], col_base, physics=False)

    # Gabinete exterior negro mate (exactas dimensiones del v3 -> encaja 1:1 en fondo_arcade.glb)
    b.add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 48, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 48, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 66, mats["cabinet_black"], col_base, bevel=1.6, physics=False)
    b.add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, mats["cabinet_trim"], col_base, physics=False)

    b.add_box("Cabinet_SideRail_L", -3, 15, -18, 772, 48, 52, mats["lockdown_dark"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_SideRail_R", 403, 421, -18, 772, 48, 52, mats["lockdown_dark"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_LockdownBar", -8, 426, 764, 792, 22, 35, mats["lockdown_dark"], col_base, bevel=2.2, physics=False)
    b.add_box("Cabinet_LockdownTrim", 6, 412, 768, 788, 34.5, 36.2, mats["gunmetal"], col_base, bevel=0.4, physics=False)

    # Iconico boton verde esmeralda iluminado centrado en la lockdown bar
    b.add_cylinder("Lockdown_ActionBezel", 209.0, 778.0, 35.5, 38.5, 11.8, mats["chrome"], col_base, segments=22, physics=False)
    b.add_cylinder("Lockdown_ActionRing", 209.0, 778.0, 37.5, 40.5, 9.4, mats["neon_green"], col_base, segments=22, physics=False)
    b.add_sphere("Lockdown_ActionDome", 209.0, 778.0, 39.2, 7.6, mats["neon_green"], col_base, segments=18, rings=10, physics=False)

    # Botones laterales de flipper
    for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
        bm_b = bmesh.new()
        rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        bmesh.ops.create_cone(
            bm_b, cap_ends=True, segments=16, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S,
            matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y,
        )
        create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, mats["chrome"], col_base, smooth=True)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(
            bm_k, cap_ends=True, segments=16, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S,
            matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y,
        )
        create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, mats["neon_pink"], col_base, smooth=True)

    # Arco superior continuo + guia interior cromada
    arch_pts = []
    inner_steel_pts = []
    segs = 38
    acx, acy, arx, ary = 209.0, 128.0, 189.0, 122.0
    for i in range(segs + 1):
        ang = math.pi + (math.pi * i / segs)
        arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
        inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 4.5), acy + math.sin(ang) * (ary - 4.5), 11.0)))
    b.add_polyline_wall("UpperArch_Wall", arch_pts, 0, 36, 7.5, mats["cabinet_trim"], col_base, physics=True)
    b.add_polyline_wall("UpperArch_TopRail", arch_pts, 36, 39.0, 4.0, mats["neon_green"], col_base, physics=False)
    b.add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.6, mats["chrome"], col_base, sides=8)

    sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 128)]
    b.add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 30, mats["cabinet_black"], col_base, physics=False)
    sp_r = [(209, -8), (400, -8), (400, 128)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
    b.add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 30, mats["cabinet_black"], col_base, physics=False)

    # --- DELANTAL FRONTAL ESCULPIDO CON DOBLE BORDE NEON ROSA/CIAN ---
    apron_l = [(20, 646), (146, 718), (146, 758), (20, 758)]
    apron_r = [(362, 646), (362, 758), (236, 758), (236, 718)]
    b.add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 23, mats["playfield_deep"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 23, mats["playfield_deep"], col_base, bevel=0.8, physics=True)
    apron_bridge = [(142, 716), (191, 738), (240, 716), (240, 758), (142, 758)]
    b.add_extruded_polygon("Apron_CenterBridge", apron_bridge, 18.5, 23.0, mats["playfield_deep"], col_base, physics=False)

    apron_outline = [
        Vector((24, 650, 24.0)),
        Vector((191, 738, 24.0)),
        Vector((358, 650, 24.0)),
        Vector((358, 754, 24.0)),
        Vector((24, 754, 24.0)),
        Vector((24, 650, 24.0)),
    ]
    b.add_tube_along_points("Apron_NeonPinkBorder", apron_outline, 1.85, mats["neon_pink"], col_base, sides=6)
    apron_inner = [Vector((28, 656, 24.3)), Vector((191, 734, 24.3)), Vector((354, 656, 24.3))]
    b.add_tube_along_points("Apron_NeonWhiteV", apron_inner, 1.0, mats["neon_white"], col_base, sides=6)

    # Panel izquierdo: tarjeta de instrucciones azul con borde rosa/blanco + ventana superior
    b.add_box("Apron_LeftCardFrame", 32, 128, 710, 748, 22.8, 24.5, mats["neon_pink"], col_base, physics=False)
    b.add_box("Apron_LeftCardBody", 35, 125, 713, 745, 23.2, 25.0, mats["playfield_blue"], col_base, physics=False)
    for ly in (718, 724, 730, 736, 741):
        b.add_box(f"Apron_CardLine_{ly}", 40, 118, ly, ly + 1.8, 24.8, 25.5, mats["neon_white"], col_base, physics=False)
    win_l = [(32, 664), (104, 702), (32, 702)]
    b.add_extruded_polygon("Apron_LeftViewport", win_l, 22.8, 24.6, mats["playfield_navy"], col_base, physics=False)
    b.add_box("Apron_ViewportGlow", 42, 82, 686, 696, 24.4, 25.4, mats["neon_cyan"], col_base, physics=False)

    # Centro del delantal: dos katanas cromadas cruzadas con empunaduras + placa amarilla
    b.add_tube_along_points("Apron_BladeCross_1", [Vector((136, 722, 25.8)), Vector((246, 746, 25.8))], 1.5, mats["chrome"], col_base, sides=6)
    b.add_tube_along_points("Apron_BladeCross_2", [Vector((246, 722, 25.8)), Vector((136, 746, 25.8))], 1.5, mats["chrome"], col_base, sides=6)
    b.add_box("Apron_BladeHilt_L", 132, 144, 720, 726, 24.8, 27.2, mats["gold_metal"], col_base, physics=False)
    b.add_box("Apron_BladeHilt_R", 238, 250, 720, 726, 24.8, 27.2, mats["gold_metal"], col_base, physics=False)
    b.add_box("Apron_YellowPlate", 142, 240, 742, 751, 23.0, 24.4, mats["neon_yellow"], col_base, physics=False)

    # Panel derecho: medallon metalico relieve + escaner blanco luminoso + emblema de barras naranjas/rojas
    b.add_cylinder("Apron_RightCoin", 268.0, 712.0, 22.8, 25.2, 17.5, mats["silver_coin"], col_base, segments=24, physics=False)
    add_ring_flat("Apron_RightCoinRim", 268.0, 712.0, 12.8, 16.8, 24.8, 26.0, mats["neon_cyan"], col_base, segs=24)
    b.add_box("Apron_ScannerFrame", 304, 342, 676, 712, 22.8, 25.2, mats["neon_pink"], col_base, physics=False)
    b.add_box("Apron_ScannerWhite", 307, 339, 679, 709, 23.2, 25.8, mats["neon_white"], col_base, physics=False)
    b.add_cylinder("Apron_ScannerLens", 323.0, 694.0, 25.6, 26.5, 3.2, mats["cabinet_black"], col_base, segments=12, physics=False)
    for bx in range(254, 348, 16):
        b.add_box(f"Apron_RightBar_{bx}", bx, bx + 11.5, 722, 746, 23.0, 24.8, mats["neon_orange"], col_base, physics=False)
        b.add_box(f"Apron_RightBarIn_{bx}", bx + 2.5, bx + 9.0, 725, 743, 24.6, 25.5, mats["neon_red"], col_base, physics=False)

    # Placa medidora del lanzador (skill shot gauge)
    b.add_box("PlungerGauge_Plate", 368, 394, 706, 754, 18.0, 22.5, mats["neon_pink"], col_base, physics=False)
    b.add_box("PlungerGauge_Face", 371, 391, 709, 751, 22.2, 23.4, mats["cabinet_black"], col_base, physics=False)
    for idx, gy in enumerate(range(714, 748, 7)):
        gmat = mats["neon_green"] if idx < 2 else (mats["neon_amber"] if idx < 4 else mats["neon_red"])
        b.add_box(f"PlungerGauge_Tick_{idx}", 380, 389, gy, gy + 3.2, 23.2, 24.0, gmat, col_base, physics=False)


# ---------------------------------------------------------------------------
# 2. Skyline 3D Art-Deco en capas con bordes neon verdes + Galeria de 3 aros rojos
# ---------------------------------------------------------------------------
def add_angled_skyline_block(b, name, cx, cy, w, d, z0, z1, angle_deg, body_mat, win_mat, neon_mat, col, spire=False):
    """Rascacielos Art-Deco rotado/escalonado con franjas de ventanas doradas y contorno verde neon."""
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    hw, hd = w * 0.5, d * 0.5

    def rpt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    base_pts = [rpt(-hw, -hd), rpt(hw, -hd), rpt(hw, hd), rpt(-hw, hd)]
    b.add_extruded_polygon(f"{name}_Body", base_pts, z0, z1, body_mat, col, bevel=0.35, physics=False)
    # Techo inclinado / franja luminosa superior (visible en planta ortografica y 3/4!)
    top_pts = [rpt(-hw + 1.8, -hd + 1.8), rpt(hw - 1.8, -hd + 1.8), rpt(hw - 1.8, hd - 1.8), rpt(-hw + 1.8, hd - 1.8)]
    b.add_extruded_polygon(f"{name}_TopLit", top_pts, z1, z1 + 1.6, win_mat, col, physics=False)
    # Contorno neon verde en todo el perfil superior y aristas frontales
    fl, fr = rpt(-hw, hd + 0.8), rpt(hw, hd + 0.8)
    bl, br = rpt(-hw, -hd - 0.5), rpt(hw, -hd - 0.5)
    b.add_tube_along_points(
        f"{name}_NeonFront",
        [Vector((fl[0], fl[1], z0 + 4)), Vector((fl[0], fl[1], z1 + 1.2)), Vector((fr[0], fr[1], z1 + 1.2)), Vector((fr[0], fr[1], z0 + 4))],
        1.25, neon_mat, col, sides=5,
    )
    b.add_tube_along_points(
        f"{name}_NeonRoof",
        [Vector((bl[0], bl[1], z1 + 1.2)), Vector((br[0], br[1], z1 + 1.2)), Vector((fr[0], fr[1], z1 + 1.2)), Vector((fl[0], fl[1], z1 + 1.2)), Vector((bl[0], bl[1], z1 + 1.2))],
        1.15, neon_mat, col, sides=5,
    )
    # Ventanas verticales en la fachada mirando al jugador (ly = +hd)
    cols_n = max(2, int(w // 6.5))
    for ic in range(cols_n):
        lx = -hw + 3.0 + ic * ((w - 6.0) / max(1, cols_n - 1)) if cols_n > 1 else 0.0
        for wz in range(int(z0) + 8, int(z1) - 5, 9):
            wp = [rpt(lx - 1.6, hd - 0.4), rpt(lx + 1.6, hd - 0.4), rpt(lx + 1.6, hd + 1.3), rpt(lx - 1.6, hd + 1.3)]
            b.add_extruded_polygon(f"{name}_W_{ic}_{wz}", wp, wz, wz + 5.0, win_mat, col, physics=False)
    if spire:
        b.add_cone_frustum(f"{name}_Spire", cx, cy, z1 + 1.0, z1 + 20.0, min(hw, hd) * 0.72, 1.0, body_mat, col, segments=8, physics=False)
        b.add_cylinder(f"{name}_SpireTip", cx, cy, z1 + 18.0, z1 + 26.0, 1.3, neon_mat, col, segments=8, physics=False)


def build_skyline_and_upper_gallery(b, mats, col_sky):
    # Telon nocturno azul-noche detras del skyline
    b.add_box("Skyline_NightBackdrop", 20, 398, -28, -8, 30, 86, mats["playfield_deep"], col_sky, physics=False)

    # 1) Panorama trasero denso de 12 rascacielos estrechos Art-Deco (y=-18..20)
    back_towers = [
        # (cx, cy, w, d, z1, angle, bmat, wmat, spire)
        (46, 20, 26, 24, 108, -14, mats["building_mid"], mats["neon_amber"], True),
        (68, 8, 18, 18, 92, -8, mats["building_purple"], mats["neon_yellow"], False),
        (162, 18, 22, 20, 104, -4, mats["building_mid"], mats["neon_amber"], True),
        (182, 2, 18, 18, 88, 0, mats["building_purple"], mats["neon_yellow"], False),
        (200, -4, 18, 18, 100, 0, mats["building_dark"], mats["neon_amber"], False),
        (218, -6, 20, 18, 114, 0, mats["building_mid"], mats["neon_cyan"], False),
        (238, -6, 18, 18, 96, 0, mats["building_purple"], mats["neon_amber"], False),
        (258, -4, 22, 18, 118, 0, mats["building_dark"], mats["neon_yellow"], False),
        (278, -2, 18, 18, 104, 4, mats["building_mid"], mats["neon_cyan"], False),
        (298, 2, 20, 18, 98, 8, mats["building_purple"], mats["neon_amber"], False),
        (324, 12, 24, 22, 112, 14, mats["building_mid"], mats["neon_yellow"], True),
        (354, 24, 28, 24, 116, 18, mats["building_mid"], mats["neon_amber"], True),
    ]
    for idx, (cx, cy, w, d, z1, ang, bmat, wmat, sp) in enumerate(back_towers):
        add_angled_skyline_block(b, f"SkyBack_{idx+1}", cx, cy, w, d, 38, z1, ang, bmat, wmat, mats["neon_green"], col_sky, spire=sp)

    # 2) Recortes de edificios en primer plano rellenando esquinas y flancos (EXACTO a la foto!)
    # Esquina arriba-izquierda (3 torres escalonadas en diagonal sobre el domo plateado!)
    add_angled_skyline_block(b, "SkyCut_FarLeftA", 36, 94, 18, 16, 36, 82, -26, mats["building_mid"], mats["neon_amber"], mats["neon_green"], col_sky)
    add_angled_skyline_block(b, "SkyCut_FarLeftB", 54, 82, 20, 16, 36, 92, -26, mats["building_dark"], mats["neon_yellow"], mats["neon_green"], col_sky)
    add_angled_skyline_block(b, "SkyCut_FarLeftC", 72, 72, 16, 14, 36, 74, -24, mats["building_purple"], mats["neon_amber"], mats["neon_green"], col_sky)

    # Centro-izquierda (entre galeria 3 aros rojos y rampa central U)
    add_angled_skyline_block(b, "SkyCut_MidLeftA", 132, 66, 20, 16, 36, 76, -12, mats["building_purple"], mats["neon_yellow"], mats["neon_green"], col_sky)
    add_angled_skyline_block(b, "SkyCut_MidLeftB", 154, 56, 22, 16, 36, 94, -10, mats["building_mid"], mats["neon_amber"], mats["neon_green"], col_sky, spire=True)

    # Centro detras del hotel + flanco derecho arriba de la curva verde (100% despejados de la rampa en U!)
    add_angled_skyline_block(b, "SkyCut_CenterHotelL", 224, 92, 18, 16, 32, 66, -4, mats["building_mid"], mats["neon_amber"], mats["neon_green"], col_sky)
    add_angled_skyline_block(b, "SkyCut_RightCurveA", 302, 38, 22, 16, 36, 90, 14, mats["building_purple"], mats["neon_cyan"], mats["neon_green"], col_sky)
    add_angled_skyline_block(b, "SkyCut_RightCurveB", 332, 56, 20, 16, 36, 82, 20, mats["building_mid"], mats["neon_amber"], mats["neon_green"], col_sky)

    # --- 3) GALERIA SUPERIOR IZQUIERDA DE 3 AROS ROJOS + CHUTE METALICO + PUENTE DIAGONAL AZUL/VERDE ---
    b.add_box("UpperGallery_Frame", 74, 154, 8, 30, 32, 62, mats["playfield_deep"], col_sky, bevel=0.8, physics=False)
    b.add_box("UpperGallery_InnerBack", 77, 151, 10, 20, 58, 66, mats["playfield_blue"], col_sky, physics=False)
    b.add_tube_along_points(
        "UpperGallery_GreenArch",
        [Vector((74, 30, 38)), Vector((74, 10, 74)), Vector((154, 10, 74)), Vector((154, 30, 38))],
        1.6, mats["neon_green"], col_sky, sides=6,
    )
    b.add_tube_along_points(
        "UpperGallery_FrontNeon",
        [Vector((74, 30, 62)), Vector((154, 30, 62))],
        1.4, mats["neon_cyan"], col_sky, sides=6,
    )
    for idx, rx in enumerate((89.0, 114.0, 139.0)):
        add_tilted_ring(f"UpperGallery_RedRing_{idx+1}", rx, 25.0, 69.0, 4.6, 10.8, 5.0, 34.0, mats["neon_red"], col_sky, segs=24)
        b.add_cylinder(f"UpperGallery_Core_{idx+1}", rx, 25.0, 60.0, 68.0, 4.8, mats["cabinet_black"], col_sky, segments=14, physics=False)

    # Chute metalico oscuro brillante descendiendo desde los 3 aros rojos
    chute_pts = [(106.0, 34.0, 46.0), (101.0, 66.0, 36.0), (96.0, 102.0, 24.0)]
    build_metal_channel_ramp(
        b, "UpperLeft_GalleryChute", chute_pts,
        deck_mat=mats["gunmetal"], wall_mat=mats["steel"], rim_mat=mats["chrome"],
        col=col_sky, half_width=11.0, wall_h=9.0, samples=5, entry_flares=False, record=False,
    )

    # Puente plastico diagonal iluminado (azul cobalto + borde cian/rosa) arriba del disco espiral rojo!
    diag_upper_wall = [(86.0, 132.0), (156.0, 86.0), (162.0, 95.0), (92.0, 141.0)]
    b.add_extruded_polygon("UpperLeft_DiagBridge", diag_upper_wall, 16.0, 23.0, mats["plastic_blue"], col_sky, bevel=0.4, physics=False)
    b.add_wall_segment("UpperLeft_DiagBridge_NeonC", 87.0, 133.0, 157.0, 87.0, 23.0, 25.5, 2.5, mats["neon_cyan"], col_sky, physics=False)
    b.add_wall_segment("UpperLeft_DiagBridge_NeonP", 91.0, 140.0, 161.0, 94.0, 22.0, 24.5, 2.2, mats["neon_pink"], col_sky, physics=False)

    # Flasher rojo intenso + bastidor metalico detras del apice de la rampa central en U (y=26..56)
    b.add_box("UpperCenter_RedFlasherFrame", 192, 228, 22, 54, 38, 68, mats["gunmetal"], col_sky, bevel=0.8, physics=False)
    b.add_box("UpperCenter_RedFlasherBox", 195, 225, 25, 52, 42, 70, mats["neon_red"], col_sky, bevel=0.8, physics=False)


# ---------------------------------------------------------------------------
# 3. Graficos del tablero, Medallon Central Radiante y Abanico de 6 Tiros
# ---------------------------------------------------------------------------
def build_playfield_art_and_inserts(b, mats, col_art):
    # Zonas de color de alto contraste fieles a la foto (azul cobalto profundo abajo, oscuro en medio)
    b.add_box("FloorZone_LowerDeep", 24, 358, 412, 668, 0.0, 0.50, mats["playfield_deep"], col_art, physics=False)
    b.add_cylinder("FloorZone_LowerCobaltGlow", CX_PLAY, 530.0, 0.2, 0.65, 118.0, mats["playfield_blue"], col_art, segments=40, physics=False)
    b.add_box("FloorZone_MidDark", 24, 358, 255, 415, 0.0, 0.45, mats["playfield_navy"], col_art, physics=False)
    b.add_box("FloorZone_UpperSlate", 24, 358, 40, 258, 0.0, 0.40, mats["playfield_void"], col_art, physics=False)

    # Panel diagonal sutil detras del abanico de tiros (contraste limpio para los 6 triangulos azul cobalto)
    diag_band = [(106, 422), (288, 338), (274, 294), (92, 378)]
    b.add_extruded_polygon("FloorZone_MidActionBand", diag_band, 0.2, 0.65, mats["playfield_deep"], col_art, physics=False)

    # Callejon carmesi brillante (Blood Oath Alley) llevando hacia el disco espiral rojo
    crimson_alley = [(126, 150), (168, 150), (170, 305), (132, 305)]
    b.add_extruded_polygon("FloorZone_CrimsonAlley", crimson_alley, 0.2, 0.85, mats["alley_red"], col_art, physics=False)

    # --- BARRAS DE LUZ DIAGONALES NEON VERDE Y ROSA (division media iconica!) ---
    b.add_wall_segment("DiagBeam_MainPink", 108, 428, 286, 344, 0.4, 1.8, 6.8, mats["neon_pink"], col_art, physics=False)
    b.add_wall_segment("DiagBeam_MainWhite", 110, 426, 284, 342, 0.7, 2.3, 2.6, mats["neon_white"], col_art, physics=False)
    b.add_wall_segment("DiagBeam_UpperGreen", 168, 340, 276, 294, 0.4, 1.8, 5.2, mats["neon_green"], col_art, physics=False)
    b.add_wall_segment("DiagBeam_UpperWhite", 170, 338, 274, 292, 0.7, 2.2, 1.9, mats["neon_white"], col_art, physics=False)

    # --- GRAN MEDALLON RADIANTE CENTRAL (x=191, y=528, radio 70 px) ---
    cx, cy = CX_PLAY, 528.0
    add_ring_flat("CenterRing_CyanOuter", cx, cy, 65.5, 71.0, 0.5, 2.0, mats["neon_cyan"], col_art, segs=48)
    add_ring_flat("CenterRing_WhiteCore", cx, cy, 67.2, 69.2, 0.9, 2.3, mats["neon_white"], col_art, segs=48)
    b.add_cylinder("CenterRing_InnerDisc", cx, cy, 0.4, 1.0, 65.0, mats["playfield_deep"], col_art, segments=44, physics=False)

    # Emblema geometrico central magenta/cobalto/rojo (misma fuerza cromatica que la foto, arte original)
    crest_body = [
        (cx, cy - 46),
        (cx + 24, cy - 18),
        (cx + 32, cy + 14),
        (cx + 18, cy + 46),
        (cx, cy + 56),
        (cx - 18, cy + 46),
        (cx - 32, cy + 14),
        (cx - 24, cy - 18),
    ]
    b.add_extruded_polygon("CenterCrest_Outer", crest_body, 0.6, 1.35, mats["crest_magenta"], col_art, physics=False)
    crest_inner = [
        (cx, cy - 34),
        (cx + 15, cy - 8),
        (cx + 19, cy + 18),
        (cx, cy + 38),
        (cx - 19, cy + 18),
        (cx - 15, cy - 8),
    ]
    b.add_extruded_polygon("CenterCrest_Core", crest_inner, 0.8, 1.65, mats["crest_purple"], col_art, physics=False)
    b.add_cylinder("CenterCrest_Heart", cx, cy - 4, 0.9, 2.1, 9.5, mats["neon_pink"], col_art, segments=16, physics=False)
    # 2 placas blancas horizontales arriba-izq y arriba-der dentro del anillo
    b.add_wall_segment("CenterPlaque_L", cx - 54, cy - 32, cx - 26, cy - 24, 0.8, 2.0, 4.5, mats["neon_white"], col_art, physics=False)
    b.add_wall_segment("CenterPlaque_R", cx + 54, cy - 32, cx + 26, cy - 24, 0.8, 2.0, 4.5, mats["neon_white"], col_art, physics=False)

    # 12 rayos metalicos dorados/cromados radiando a izquierda y derecha del anillo central
    for side in (-1.0, 1.0):
        for k, ang_deg in enumerate((-28, -16, -5, 6, 17, 29)):
            a = math.radians(ang_deg)
            p1 = (cx + side * math.cos(a) * 34.0, cy + math.sin(a) * 34.0)
            p2 = (cx + side * math.cos(a) * 84.0, cy + math.sin(a) * 84.0)
            rmat = mats["gold_metal"] if k % 2 == 0 else mats["chrome"]
            b.add_wall_segment(f"CenterSpoke_{'L' if side < 0 else 'R'}_{k+1}", p1[0], p1[1], p2[0], p2[1], 0.7, 1.6, 2.6, rmat, col_art, physics=False)

    # 7 medallones circulares de facciones/contratos en arco inferior dentro del anillo
    faction_mats = [
        mats["neon_magenta"], mats["neon_green"], mats["neon_red"], mats["neon_white"],
        mats["neon_amber"], mats["neon_cyan"], mats["neon_blue"],
    ]
    for idx in range(7):
        ang = math.radians(168.0 - idx * 26.0)
        mx = cx + math.cos(ang) * 51.0
        my = cy + math.sin(ang) * 51.0
        b.add_cylinder(f"FactionBadge_Rim_{idx+1}", mx, my, 0.7, 1.7, 8.6, mats["gold_metal"], col_art, segments=16, physics=False)
        b.add_cylinder(f"FactionBadge_Glow_{idx+1}", mx, my, 0.9, 2.1, 6.4, faction_mats[idx], col_art, segments=16, physics=False)

    # 5 medallones en arco superior + 3 insignias doradas/blancas de mision arriba
    for idx, (ex, ey) in enumerate([(136, 480), (162, 460), (191, 454), (220, 460), (246, 480)]):
        b.add_cylinder(f"UpperArcEmblem_Rim_{idx+1}", ex, ey, 0.6, 1.6, 8.6, mats["chrome"], col_art, segments=16, physics=False)
        b.add_cylinder(f"UpperArcEmblem_Glow_{idx+1}", ex, ey, 0.8, 2.0, 6.2, mats["neon_amber"] if idx % 2 else mats["neon_cyan"], col_art, segments=16, physics=False)

    for tag, mx, my, rad, gmat in [
        ("MissionLeft", 158.0, 434.0, 9.5, mats["neon_amber"]),
        ("MissionCenter", 191.0, 426.0, 12.5, mats["neon_white"]),
        ("MissionRight", 224.0, 434.0, 9.5, mats["neon_amber"]),
    ]:
        b.add_cylinder(f"{tag}_Bezel", mx, my, 0.6, 1.6, rad + 1.8, mats["dark_iron"], col_art, segments=18, physics=False)
        b.add_cylinder(f"{tag}_Glow", mx, my, 0.8, 2.1, rad, gmat, col_art, segments=18, physics=False)

    # --- ABANICO RADIAL DE 6 TIROS (triangulos azul cobalto altos + insignias invertidas + diamantes) ---
    fan_shots = [
        ("LeftOrbit", 90.0, 354.0, math.radians(-118.0), 102.0, 382.0),
        ("LeftRamp", 132.0, 356.0, math.radians(-105.0), 140.0, 392.0),
        ("CrimsonAlley", 162.0, 302.0, math.radians(-98.0), 166.0, 326.0),
        ("CenterRamp", 194.0, 336.0, math.radians(-92.0), 198.0, 368.0),
        ("CarLane", 232.0, 306.0, math.radians(-78.0), 226.0, 334.0),
        ("RightRamp", 268.0, 360.0, math.radians(-68.0), 260.0, 392.0),
    ]
    for tag, tx, ty, ang, ex, ey in fan_shots:
        add_tall_triangle_insert(f"ShotTri_{tag}", tx, ty, 32.0, 11.0, ang, mats["neon_blue"], mats["neon_cyan"], col_art)
        add_tall_triangle_insert(f"EnemyTri_{tag}", ex, ey, 16.5, 9.8, ang + math.pi, mats["neon_amber"], mats["playfield_deep"], col_art)

    diamonds = [
        (114, 334, mats["neon_orange"]),
        (148, 334, mats["neon_orange"]),
        (182, 308, mats["neon_cyan"]),
        (214, 322, mats["neon_orange"]),
        (274, 324, mats["neon_orange"]),
        (134, 294, mats["neon_cyan"]),
    ]
    for idx, (dx, dy, dmat) in enumerate(diamonds):
        add_diamond_insert(f"FanDiamond_{idx+1}", dx, dy, 6.4, 9.0, 0.0, dmat, mats["dark_iron"], col_art)

    # 5 inserts rectangulares rojos "CAR" debajo del auto negro
    for idx, (cx_i, cy_i) in enumerate([(206, 250), (222, 272), (242, 288), (262, 294), (278, 278)]):
        b.add_box(f"CarInsert_Frame_{idx+1}", cx_i - 7.5, cx_i + 7.5, cy_i - 4.8, cy_i + 4.8, 0.5, 1.4, mats["dark_iron"], col_art, physics=False)
        b.add_box(f"CarInsert_Glow_{idx+1}", cx_i - 5.8, cx_i + 5.8, cy_i - 3.2, cy_i + 3.2, 0.7, 1.9, mats["neon_red"], col_art, physics=False)

    # --- MEDALLON CIRCULAR ROJO "SHOOT AGAIN" + POSTE CENTRAL RETRACTIL (BALL SAVE) ---
    sx, sy = CX_PLAY, 686.0
    add_ring_flat("ShootAgain_OuterRed", sx, sy, 15.5, 22.5, 0.5, 2.0, mats["neon_red"], col_art, segs=28)
    b.add_cylinder("ShootAgain_CoreDark", sx, sy, 0.4, 1.2, 15.5, mats["cabinet_black"], col_art, segments=24, physics=False)
    add_ring_flat("ShootAgain_InnerGold", sx, sy, 8.2, 11.2, 0.8, 2.1, mats["neon_amber"], col_art, segs=20)
    # Casquillo empotrado + poste central retractil (sube en Ball Save, baja a Z=-19 al expirar!)
    add_ring_flat("CenterPost_RecessSleeve", sx, sy, 5.8, 8.2, 0.5, 2.4, mats["chrome"], col_art, segs=18)
    b.add_cylinder("CenterPost_PopUp_Shaft", sx, sy, 0.0, 14.0, 4.4, mats["steel"], col_art, segments=16, physics=False)
    b.add_cylinder("CenterPost_PopUp_Rubber", sx, sy, 3.0, 16.5, 5.6, mats["neon_amber"], col_art, segments=18, physics=False)
    b.add_cylinder("CenterPost_PopUp_GlowCap", sx, sy, 16.5, 19.2, 5.0, mats["neon_red"], col_art, segments=18, physics=False)
    b.add_cylinder("CenterPost_PopUp_Pin", sx, sy, 19.0, 20.4, 2.0, mats["chrome"], col_art, segments=12, physics=False)


# ---------------------------------------------------------------------------
# 4. Paredes, Carril de Lanzamiento, Inlanes/Outlanes, Slingshots y Flippers
# ---------------------------------------------------------------------------
def build_walls_and_lower_playfield(b, mats, col_walls, col_play):
    b.add_wall_segment("Wall_Left_Main", 20, 128, 20, 646, 0, 34, 7.0, mats["cabinet_trim"], col_walls, physics=True)
    b.add_wall_segment("Wall_Left_TopRail", 20, 128, 20, 646, 34, 37.0, 4.0, mats["neon_green"], col_walls, physics=False)
    b.add_wall_segment("Wall_Right_Outer", 398, 128, 398, 725, 0, 34, 7.0, mats["cabinet_trim"], col_walls, physics=True)
    b.add_wall_segment("Wall_Right_TopRail", 398, 128, 398, 725, 34, 37.0, 4.0, mats["neon_green"], col_walls, physics=False)

    b.add_wall_segment("LaunchLane_Divider", 362, 118, 362, 718, 0, 28, 6.0, mats["gunmetal"], col_walls, cap_posts=True, cap_mat=mats["chrome"], physics=True)
    b.add_wall_segment("LaunchLane_BottomWall", 362, 718, 398, 718, 0, 26, 6.0, mats["gunmetal"], col_walls, physics=True)
    b.add_wall_segment("LaunchLane_DividerNeon", 358, 492, 358, 644, 20, 23.0, 2.8, mats["neon_green"], col_walls, physics=False)

    # Compuerta one-way (empieza 3 px adentro del carril -> cero atorones!)
    gate_pts = [Vector((365.0, 108.0, 22.0)), Vector((396.0, 108.0, 22.0))]
    b.add_tube_along_points("Launch_OneWay_Axle", gate_pts, 1.3, mats["chrome"], col_walls, sides=8, physics=True)
    for gx in (372, 380, 388):
        b.add_tube_along_points(
            f"Launch_OneWay_Wire_{gx}",
            [Vector((gx, 108.0, 22.0)), Vector((gx, 113.0, 7.0))],
            0.7, mats["chrome"], col_walls, sides=5, physics=False,
        )

    # Plunger mecanico
    b.add_cylinder("Plunger_Plate", 380, 704, 1.5, 19.5, 8.8, mats["dark_iron"], col_walls, segments=16, physics=False)
    b.add_tube_along_points("Plunger_Rod", [Vector((380, 704, 10.2)), Vector((380, 825, 10.2))], 2.6, mats["chrome"], col_walls, sides=10)
    b.add_sphere("Plunger_HandleKnob", 380, 828, 10.2, 9.5, mats["plunger_knob"], col_walls, segments=16, rings=10, physics=False)
    spring_pts = []
    for k in range(36):
        t = k / 35.0
        ang = t * 6.0 * 2.0 * math.pi
        spring_pts.append(Vector((380 + math.cos(ang) * 5.2, 712 + t * 50.0, 10.2 + math.sin(ang) * 5.2)))
    b.add_tube_along_points("Plunger_Spring", spring_pts, 1.0, mats["chrome"], col_walls, sides=5)

    # Inlanes / Outlanes simetricos (anchos claros >= 27 px!)
    b.add_wall_segment("Divider_Inlane_Left", 59.0, 520.0, 59.0, 628.0, 0, 21, 5.5, mats["gunmetal"], col_walls, cap_posts=True, cap_mat=mats["chrome"], physics=True)
    b.add_wall_segment("Divider_Inlane_Right", 323.0, 520.0, 323.0, 628.0, 0, 21, 5.5, mats["gunmetal"], col_walls, cap_posts=True, cap_mat=mats["chrome"], physics=True)
    b.add_wall_segment("InlaneNeon_Left", 59.0, 522.0, 59.0, 628.0, 21, 23.6, 2.8, mats["neon_green"], col_walls, physics=False)
    b.add_wall_segment("InlaneNeon_Right", 323.0, 522.0, 323.0, 628.0, 21, 23.6, 2.8, mats["neon_green"], col_walls, physics=False)

    # Rollovers + BALL SAVE ambar
    for tag, rx, ry, rmat in [
        ("Roll_OutL1", 41.0, 514.0, mats["neon_white"]),
        ("Roll_OutL2", 41.0, 536.0, mats["neon_white"]),
        ("Roll_InL1", 72.0, 496.0, mats["neon_white"]),
        ("Roll_InL2", 72.0, 518.0, mats["neon_white"]),
        ("Roll_InR1", 310.0, 496.0, mats["neon_white"]),
        ("Roll_InR2", 310.0, 518.0, mats["neon_white"]),
        ("Roll_BallSaveL", 41.0, 616.0, mats["neon_amber"]),
        ("Roll_BallSaveR", 341.0, 616.0, mats["neon_amber"]),
    ]:
        rad = 8.4 if "BallSave" in tag else 6.4
        b.add_cylinder(f"{tag}_Rim", rx, ry, 0.4, 1.4, rad + 1.5, mats["dark_iron"], col_walls, segments=14, physics=False)
        b.add_cylinder(f"{tag}_Glow", rx, ry, 0.6, 1.9, rad, rmat, col_walls, segments=14, physics=False)

    # Guias visuales del borde del outlane alineadas al delantal (el propio Apron_Wing hace la fisica sin estrechar el canal!)
    b.add_wall_segment("Outlane_Guide_Left", 20.0, 646.0, 59.0, 668.0, 0, 19, 4.5, mats["gunmetal"], col_walls, physics=False)
    b.add_wall_segment("Outlane_Guide_Right", 362.0, 646.0, 323.0, 668.0, 0, 19, 4.5, mats["gunmetal"], col_walls, physics=False)

    # Embudos tangentes exactos a la cara superior de los flippers (pivot 119 y 263, y=666 -> CERO escalon!)
    b.add_wall_segment("Funnel_Left", 59.0, 628.0, 121.75, 661.24, 0, 20, 6.0, mats["chrome"], col_walls, physics=True)
    b.add_wall_segment("Funnel_Right", 323.0, 628.0, 260.25, 661.24, 0, 20, 6.0, mats["chrome"], col_walls, physics=True)
    b.add_wall_segment("FunnelNeon_Left", 59.0, 628.0, 121.0, 660.8, 20.0, 22.8, 3.0, mats["neon_green"], col_walls, physics=False)
    b.add_wall_segment("FunnelNeon_Right", 323.0, 628.0, 261.0, 660.8, 20.0, 22.8, 3.0, mats["neon_green"], col_walls, physics=False)

    # --- SLINGSHOTS ALTOS Y ESTILIZADOS CON DOBLE BORDE NEON VERDE/CIAN Y DOMOS ROJOS ---
    # Holgura garantizada >= 27 px contra divisores y >= 34 px contra embudos!
    sl_l = [(90.0, 524.0), (120.0, 604.0), (88.0, 588.0)]
    sl_r = [(292.0, 524.0), (262.0, 604.0), (294.0, 588.0)]
    b.add_extruded_polygon("Slingshot_Left_Rubber", sl_l, 1.5, 17.5, mats["plastic_blue"], col_walls, bevel=0.8, physics=True)
    b.add_extruded_polygon("Slingshot_Right_Rubber", sl_r, 1.5, 17.5, mats["plastic_blue"], col_walls, bevel=0.8, physics=True)
    for side_tag, poly, dome_xy in [("Left", sl_l, (99.0, 570.0)), ("Right", sl_r, (283.0, 570.0))]:
        rim_pts = [Vector((p[0], p[1], 19.2)) for p in poly] + [Vector((poly[0][0], poly[0][1], 19.2))]
        b.add_tube_along_points(f"Slingshot_{side_tag}_NeonRim", rim_pts, 1.6, mats["neon_green"], col_walls, sides=6)
        b.add_cylinder(f"Slingshot_{side_tag}_DomeBase", dome_xy[0], dome_xy[1], 17.5, 20.5, 8.2, mats["neon_orange"], col_walls, segments=18, physics=False)
        b.add_sphere(f"Slingshot_{side_tag}_RedDome", dome_xy[0], dome_xy[1], 22.0, 7.4, mats["neon_red"], col_walls, segments=18, rings=10, physics=False)

    # Flippers blancos con goma oscura
    def make_flipper(name, px, py, angle_2d, length):
        r_hub, r_tip = 8.5, 4.8
        tx, ty = px + math.cos(angle_2d) * length, py + math.sin(angle_2d) * length
        segs = 14
        pts_outer, pts_inner = [], []
        for i in range(segs + 1):
            a = angle_2d + math.pi * 0.5 + math.pi * i / segs
            pts_outer.append((px + math.cos(a) * r_hub, py + math.sin(a) * r_hub))
            pts_inner.append((px + math.cos(a) * (r_hub - 2.0), py + math.sin(a) * (r_hub - 2.0)))
        for i in range(segs + 1):
            a = angle_2d - math.pi * 0.5 + math.pi * i / segs
            pts_outer.append((tx + math.cos(a) * r_tip, ty + math.sin(a) * r_tip))
            pts_inner.append((tx + math.cos(a) * (r_tip - 1.5), ty + math.sin(a) * (r_tip - 1.5)))
        b.add_extruded_polygon(f"{name}_Rubber", pts_outer, 1.5, 17.5, mats["flipper_rubber"], col_play, bevel=0.9, physics=True)
        b.add_extruded_polygon(f"{name}_Core", pts_inner, 16.5, 20.2, mats["flipper_body"], col_play, bevel=0.4, physics=False)
        b.add_cylinder(f"{name}_PivotBolt", px, py, 0, 21.4, 3.6, mats["chrome"], col_play, segments=14, physics=False)

    make_flipper("Flipper_Left", 119.0, 666.0, 0.524, 60.0)
    make_flipper("Flipper_Right", 263.0, 666.0, math.pi - 0.524, 60.0)

    b.add_sphere("Pinball_LaunchLane", 380.0, 688.0, 10.2, 10.0, mats["chrome"], col_play, segments=22, rings=12, physics=True)


# ---------------------------------------------------------------------------
# 5. Mecanismos 3D Iconicos: Disco Espiral Rojo, Auto Deportivo Negro,
#    Torre Hotel Curva Iluminada, Caja de Madera, Monedas y Medallon Plateado
# ---------------------------------------------------------------------------
def build_iconic_mechs_and_targets(b, mats, col_walls, col_mechs):
    # --- A) DISCO ESPIRAL ROJO GIRATORIO (148, 136) + BUMPER SUPERIOR IZQ + BANCO 4 BLANCOS CIAN ---
    dx, dy = 148.0, 136.0
    b.add_cone_frustum("Bumper_RedDisc_Skirt", dx, dy, 0.5, 13.0, 22.0, 21.0, mats["bumper_skirt"], col_mechs, segments=30, physics=True)
    b.add_cylinder("Bumper_RedDisc_GlowRing", dx, dy, 13.0, 16.5, 21.4, mats["neon_red"], col_mechs, segments=30, physics=False)
    b.add_cylinder("RedDisc_Rotor_CapBase", dx, dy, 16.5, 19.0, 20.8, mats["bumper_cap_red"], col_mechs, segments=30, physics=False)
    for r_in, r_out, rmat in [
        (17.0, 20.0, mats["neon_red"]),
        (14.6, 17.0, mats["cabinet_black"]),
        (11.6, 14.6, mats["neon_red"]),
        (9.2, 11.6, mats["cabinet_black"]),
        (6.4, 9.2, mats["neon_red"]),
        (4.0, 6.4, mats["cabinet_black"]),
        (1.2, 4.0, mats["neon_red"]),
    ]:
        add_ring_flat(f"RedDisc_Rotor_Spiral_{int(r_out*10)}", dx, dy, r_in, r_out, 18.8, 20.4, rmat, col_mechs, segs=28)
    # Poste magnetico central + marcas radiales para notar el giro continuo del disco
    b.add_cylinder("RedDisc_Rotor_CenterMag", dx, dy, 19.8, 22.2, 2.8, mats["chrome"], col_mechs, segments=14, physics=False)
    b.add_wall_segment("RedDisc_Rotor_SpinBar", dx - 16.0, dy, dx + 16.0, dy, 20.2, 21.2, 1.8, mats["neon_white"], col_mechs, physics=False)

    b.build_pop_bumper("Bumper_UpperLeft", 98.0, 96.0, mats["bumper_skirt"], mats["neon_red"], mats["bumper_cap_red"], mats["chrome"], col_mechs, radius=15.5)

    # Plataforma carmesi/magenta + DROP TARGETS RETRACTILES (4 ranuras en piso + atajo oculto detras!)
    bank_deck = [(96.0, 152.0), (118.0, 144.0), (142.0, 202.0), (120.0, 212.0)]
    b.add_extruded_polygon("Bank4_CrimsonDeck", bank_deck, 0.4, 2.2, mats["neon_pink"], col_mechs, physics=False)
    # Atajo luminoso oculto detras de los 4 drop targets (se abre fisicamente al tumbar los 4!)
    hidden_pass = [(88.0, 166.0), (104.0, 158.0), (124.0, 206.0), (106.0, 214.0)]
    b.add_extruded_polygon("Bank4_HiddenPass_Floor", hidden_pass, 0.3, 1.4, mats["neon_cyan"], col_mechs, physics=False)
    b.add_wall_segment("Bank4_BackWall", 96.0, 168.0, 120.0, 216.0, 0, 22, 6.0, mats["plastic_dark"], col_walls, physics=True)
    bank_targets = [
        ("Hazard_L1", 106.0, 164.0, 12.5, 9.0, mats["bumper_skirt"], mats["neon_white"], 18.5),
        ("Hazard_L2", 113.0, 178.0, 11.2, 7.0, mats["plastic_blue"], mats["neon_cyan"], 18.5),
        ("Hazard_L3", 119.0, 191.0, 11.2, 7.0, mats["plastic_blue"], mats["neon_cyan"], 10.0),  # muestra semiretraida!
        ("Hazard_L4", 125.0, 204.0, 11.2, 7.0, mats["plastic_blue"], mats["neon_cyan"], 18.5),
    ]
    for tidx, (tname, bx, by, tw, td, bmat, gmat, th) in enumerate(bank_targets):
        # Ranura metalica empotrada en el piso donde se hunde el drop target
        b.add_box(f"Bank4_DropSlot_{tidx+1}", bx - 6.2, bx + 6.2, by - 4.8, by + 4.8, 0.6, 2.6, mats["drain"], col_mechs, physics=False)
        b.build_target_box(tname, bx, by, tw, td, math.radians(62.0), bmat, gmat, col_mechs, h=th)

    # Detalles luminosos electrico-azules entre callejon carmesi y rampa central
    b.add_wall_segment("AlleyRight_BlueRail", 164.0, 174.0, 170.0, 272.0, 0.5, 16.0, 3.0, mats["neon_blue"], col_mechs, physics=False)
    add_diamond_insert("AlleyDivider_WhiteDia", 163.0, 176.0, 6.5, 9.0, 0.0, mats["neon_white"], mats["dark_iron"], col_mechs, z_top=2.2)
    for ly in (198.0, 224.0, 250.0):
        b.add_sphere(f"AlleyDivider_BlueLED_{int(ly)}", 166.0, ly, 16.0, 3.0, mats["neon_cyan"], col_mechs, segments=10, rings=6, physics=False)
    mid_shield = [(158.0, 200.0), (168.0, 200.0), (168.0, 258.0), (158.0, 258.0)]
    b.add_extruded_polygon("CenterLeft_VioletPlastic", mid_shield, 12.0, 15.5, mats["crest_purple"], col_mechs, bevel=0.3, physics=False)

    # --- ZONA INTERACTIVA 4: SUBWAY VUK CARMESI (traga la bola y la dispara por el aro rojo superior!) ---
    kx, ky = 148.0, 226.0
    b.add_cone_frustum("Kickout_OuterRing", kx, ky, 0.4, 3.4, 15.5, 13.0, mats["neon_red"], col_mechs, segments=22, physics=True)
    b.add_cylinder("Kickout_Hole", kx, ky, -10.0, 2.2, 11.2, mats["drain"], col_mechs, segments=20, physics=False)
    add_ring_flat("Subway_VUK_NeonRing", kx, ky, 11.4, 14.5, 2.8, 4.2, mats["neon_amber"], col_mechs, segs=22)
    # Capucha metalica trasera del tunel subterraneo (abierta al sur para recibir tiros desde abajo!)
    b.add_box("Subway_VUK_HoodTop", kx - 13.5, kx + 13.5, ky - 14.0, ky - 3.0, 14.0, 18.5, mats["gunmetal"], col_mechs, bevel=0.6, physics=False)
    b.add_box("Subway_VUK_HoodTrim", kx - 12.0, kx + 12.0, ky - 5.0, ky - 2.2, 16.5, 19.2, mats["neon_red"], col_mechs, physics=False)
    add_tall_triangle_insert("Subway_VUK_Arrow", kx + 2.0, ky + 24.0, 20.0, 7.5, math.radians(-94.0), mats["neon_amber"], mats["dark_iron"], col_mechs)

    # --- B) ZONA INTERACTIVA 3: AUTO DEPORTIVO EN ELEVADOR HIDRAULICO + TUNEL GARAJE (212, 194) ---
    car_x, car_y = 212.0, 194.0
    # Base fisica separada del lobby del hotel! Deja pasillo abierto de 28 px para ENTRAR AL EDIFICIO en (257, 194)!
    car_island = [
        (196.0, 174.0),
        (236.0, 148.0),
        (238.0, 220.0),
        (196.0, 220.0),
        # nose over the V cap of the U ramp's walls (apex about (181, 203)): the ball slides off it instead of
        # resting between the island's left face and the cap
        (179.0, 203.0),
    ]
    b.add_extruded_polygon("Car_IslandPhysics", car_island, 0.0, 12.0, mats["cabinet_black"], col_walls, physics=True)
    # Bloque trasero del Hotel (solo detras del lobby y=130..172 -> lobby frontal 100% ABIERTO!)
    hotel_back_phys = [
        (240.0, 146.0),
        (257.0, 128.0),
        (274.0, 146.0),
        (274.0, 174.0),
        (240.0, 174.0),
    ]
    b.add_extruded_polygon("Hotel_BackPhysics", hotel_back_phys, 0.0, 24.0, mats["tower_body"], col_walls, physics=True)

    # Tunel de Garaje iluminado bajo la pasarela arquitectonica detras del auto!
    b.add_box("Car_GaragePortal_Deck", 196, 236, 122, 160, 24, 28.5, mats["playfield_navy"], col_mechs, bevel=0.6, physics=False)
    b.add_box("Car_GaragePortal_Glow", 199, 233, 125, 157, 28.0, 30.0, mats["neon_blue"], col_mechs, physics=False)
    b.add_box("Car_GaragePortal_PillarL", 196, 202, 146, 160, 0.5, 25.0, mats["gunmetal"], col_mechs, physics=False)
    b.add_box("Car_GaragePortal_PillarR", 230, 236, 146, 160, 0.5, 25.0, mats["gunmetal"], col_mechs, physics=False)
    b.add_box("Car_GaragePortal_Interior", 202, 230, 134, 154, 1.0, 22.0, mats["drain"], col_mechs, physics=False)
    b.add_wall_segment("Car_GaragePortal_ArchNeon", 198, 159, 234, 159, 24, 28, 2.4, mats["neon_cyan"], col_mechs, physics=False)
    b.add_box("Car_GaragePortal_TopArch", 204, 228, 128, 148, 30.0, 42.5, mats["gunmetal"], col_mechs, bevel=0.6, physics=False)
    b.add_box("Car_GaragePortal_TopBeacon", 208, 224, 132, 144, 42.0, 44.8, mats["neon_cyan"], col_mechs, physics=False)

    # Plataforma elevadora hidraulica + TUNEL SUBTERRANEO SECRETO DEBAJO DEL AUTO ELEVADO!
    # Al golpear 3 veces Chest_Center_1/2, las 4 columnas levantan Car_BashBody_* (+16 px en Z) destapando la rampa secreta!
    car_lift_z = 14.0  # pose semielevada en el FBX para mostrar claramente columnas + rampa secreta debajo!
    b.add_box("Car_SecretRamp_Pit", car_x - 14.5, car_x + 14.5, car_y - 44.0, car_y + 28.0, -4.0, 0.6, mats["drain"], col_mechs, physics=False)
    # Rampa subterranea luminosa bajando debajo del auto hacia el tunel de garaje
    secret_ramp_pts = [Vector((car_x, car_y + 26.0, 1.2)), Vector((car_x, car_y + 4.0, -2.5)), Vector((car_x, car_y - 36.0, -8.5))]
    b.add_ribbon_track("Car_SecretRamp_Deck", secret_ramp_pts, 11.5, 1.8, mats["playfield_blue"], col_mechs)
    b.add_wall_segment("Car_SecretRamp_RailL", car_x - 12.2, car_y + 26.0, car_x - 12.2, car_y - 34.0, 0.5, 4.5, 2.0, mats["neon_cyan"], col_mechs, physics=False)
    b.add_wall_segment("Car_SecretRamp_RailR", car_x + 12.2, car_y + 26.0, car_x + 12.2, car_y - 34.0, 0.5, 4.5, 2.0, mats["neon_cyan"], col_mechs, physics=False)
    add_tall_triangle_insert("Car_SecretRamp_Arrow", car_x, car_y + 34.0, 18.0, 7.5, math.radians(-90.0), mats["neon_cyan"], mats["dark_iron"], col_mechs)
    # 4 columnas telescopicas hidraulicas levantando el auto por las esquinas (despejando el tunel central!)
    for idx_p, (px_l, py_l) in enumerate([(car_x - 15.5, car_y - 18.0), (car_x + 15.5, car_y - 18.0), (car_x - 15.5, car_y + 18.0), (car_x + 15.5, car_y + 18.0)]):
        b.add_cylinder(f"Car_LiftPillar_Base_{idx_p+1}", px_l, py_l, 0.0, 9.0, 3.0, mats["gold_metal"], col_mechs, segments=10, physics=False)
        b.add_cylinder(f"Car_LiftPillar_Rod_{idx_p+1}", px_l, py_l, 8.0, car_lift_z + 8.0, 1.8, mats["chrome"], col_mechs, segments=10, physics=False)
    # Bola de muestra entrando por debajo del auto elevado hacia el tunel secreto!
    b.add_sphere("Pinball_CarSecretTunnel", car_x, car_y + 12.0, 5.5, 9.0, mats["chrome"], col_mechs, segments=14, rings=8, physics=False)

    b.add_box("Car_GarageBumper_L", car_x - 19.5, car_x - 17.5, car_y - 18, car_y + 20, 1.0, 6.0, mats["neon_amber"], col_mechs, physics=False)
    b.add_box("Car_GarageBumper_R", car_x + 17.5, car_x + 19.5, car_y - 18, car_y + 20, 1.0, 6.0, mats["neon_amber"], col_mechs, physics=False)

    b.add_box("Car_BashBody_LiftFrame", car_x - 16.5, car_x + 16.5, car_y - 22, car_y + 21, car_lift_z + 3.0, car_lift_z + 5.5, mats["gold_metal"], col_mechs, physics=False)
    b.add_box("Car_BashBody_Chassis", car_x - 16.2, car_x + 16.2, car_y - 25, car_y + 24, car_lift_z + 5.5, car_lift_z + 17.0, mats["car_body"], col_mechs, bevel=1.4, physics=False)
    b.add_box("Car_BashBody_FenderL", car_x - 16.5, car_x - 13.0, car_y - 23, car_y + 23, car_lift_z + 16.0, car_lift_z + 18.5, mats["car_trim"], col_mechs, physics=False)
    b.add_box("Car_BashBody_FenderR", car_x + 13.0, car_x + 16.5, car_y - 23, car_y + 23, car_lift_z + 16.0, car_lift_z + 18.5, mats["car_trim"], col_mechs, physics=False)
    b.add_box("Car_BashBody_Hood", car_x - 13.5, car_x + 13.5, car_y - 2, car_y + 22, car_lift_z + 16.5, car_lift_z + 21.0, mats["car_body"], col_mechs, bevel=0.9, physics=False)
    b.add_box("Car_BashBody_Scoop", car_x - 5.2, car_x + 5.2, car_y + 3, car_y + 16, car_lift_z + 20.8, car_lift_z + 23.8, mats["chrome"], col_mechs, bevel=0.4, physics=False)
    b.add_box("Car_BashBody_Roof", car_x - 12.2, car_x + 12.2, car_y - 20, car_y - 4, car_lift_z + 21.0, car_lift_z + 29.0, mats["car_body"], col_mechs, bevel=1.3, physics=False)
    b.add_box("Car_BashBody_RoofHi", car_x - 9.8, car_x + 9.8, car_y - 18, car_y - 6, car_lift_z + 28.8, car_lift_z + 30.2, mats["car_trim"], col_mechs, physics=False)
    b.add_box("Car_BashBody_Windshield", car_x - 11.8, car_x + 11.8, car_y - 6, car_y + 2, car_lift_z + 20.5, car_lift_z + 28.0, mats["car_glass"], col_mechs, physics=False)
    b.add_box("Car_BashBody_RearGlass", car_x - 11.0, car_x + 11.0, car_y - 23, car_y - 18, car_lift_z + 20.0, car_lift_z + 27.5, mats["car_glass"], col_mechs, physics=False)
    b.add_box("Car_BashBody_Grille", car_x - 15.8, car_x + 15.8, car_y + 22.0, car_y + 26.8, car_lift_z + 7.5, car_lift_z + 16.5, mats["chrome"], col_mechs, bevel=0.5, physics=False)
    b.add_box("Car_BashBody_HeadlightL", car_x - 14.6, car_x - 6.8, car_y + 21.5, car_y + 27.8, car_lift_z + 13.5, car_lift_z + 20.0, mats["neon_white"], col_mechs, physics=False)
    b.add_box("Car_BashBody_HeadlightR", car_x + 6.8, car_x + 14.6, car_y + 21.5, car_y + 27.8, car_lift_z + 13.5, car_lift_z + 20.0, mats["neon_white"], col_mechs, physics=False)
    for wx in (car_x - 16.8, car_x + 16.8):
        for wy in (car_y - 16.0, car_y + 14.0):
            b.add_box(f"Car_BashBody_Wheel_{int(wx)}_{int(wy)}", wx - 2.0, wx + 2.0, wy - 5.5, wy + 5.5, car_lift_z + 2.0, car_lift_z + 12.0, mats["flipper_rubber"], col_mechs, physics=False)
    b.build_target_box("Chest_Center_1", car_x - 10.5, car_y + 28.0, 10.5, 6.0, 0.14, mats["gunmetal"], mats["neon_cyan"], col_mechs, h=17.0)
    b.build_target_box("Chest_Center_2", car_x + 10.5, car_y + 28.0, 10.5, 6.0, -0.14, mats["gunmetal"], mats["neon_cyan"], col_mechs, h=17.0)

    # --- C) ZONA INTERACTIVA 1: TORRE HOTEL CON LOBBY ABIERTO -> ELEVADOR DE VIDRIO -> SALIDA POR LA AZOTEA! ---
    # Bloque trasero Art-Deco Mansard (y=68..142) con compuerta de salida en la azotea mirando al riel aereo!
    b.add_box("HotelTower_RearShaft", 240, 274, 72, 142, 16, 62, mats["tower_body"], col_mechs, bevel=0.8, physics=False)
    b.add_box("HotelTower_RoofBase", 237, 277, 68, 142, 60, 70, mats["crate_dark"], col_mechs, bevel=1.0, physics=False)
    b.add_box("HotelTower_RoofMain", 239, 275, 70, 140, 68, 76, mats["copper"], col_mechs, bevel=1.0, physics=False)
    b.add_box("HotelTower_RoofTrim", 238, 276, 69, 141, 74.5, 77.5, mats["gold_metal"], col_mechs, bevel=0.4, physics=False)
    b.add_box("HotelTower_Courtyard", 245, 269, 78, 132, 75.5, 78.2, mats["tower_emerald"], col_mechs, physics=False)
    # 4 linternas esquineras Art-Deco en la azotea
    for lx in (241.0, 273.0):
        for ly in (73.0, 136.0):
            b.add_cylinder(f"HotelTower_Turret_{int(lx)}_{int(ly)}", lx, ly, 76.0, 82.5, 3.2, mats["gold_metal"], col_mechs, segments=10, physics=False)
            b.add_sphere(f"HotelTower_Lantern_{int(lx)}_{int(ly)}", lx, ly, 83.5, 2.4, mats["neon_amber"], col_mechs, segments=10, rings=6, physics=False)

    # PENTHOUSE DE SALIDA EN LA AZOTEA (por aqui sale la bola arriba del edificio en Z=79 hacia el riel dorado!)
    b.add_box("Hotel_RoofExit_Base", 244, 268, 98, 130, 77.5, 80.0, mats["dark_iron"], col_mechs, physics=False)
    b.add_box("Hotel_RoofExit_ArchBack", 244, 250, 100, 128, 79.0, 99.0, mats["copper"], col_mechs, bevel=0.5, physics=False)
    b.add_box("Hotel_RoofExit_ArchRoof", 244, 272, 98, 130, 96.0, 101.0, mats["gold_metal"], col_mechs, bevel=0.6, physics=False)
    b.add_box("Hotel_RoofExit_PostN", 266, 272, 99, 104, 78.0, 97.0, mats["gold_metal"], col_mechs, physics=False)
    b.add_box("Hotel_RoofExit_PostS", 266, 272, 124, 129, 78.0, 97.0, mats["gold_metal"], col_mechs, physics=False)
    # Compuertas articuladas abiertas en la salida de la azotea + marco neon esmeralda
    b.add_wall_segment("Hotel_RoofHatch_N", 270, 102, 278, 96, 80.0, 95.0, 2.2, mats["neon_green"], col_mechs, physics=False)
    b.add_wall_segment("Hotel_RoofHatch_S", 270, 126, 278, 132, 80.0, 95.0, 2.2, mats["neon_green"], col_mechs, physics=False)
    b.add_box("Hotel_RoofExit_Beacon", 252, 264, 108, 120, 100.5, 104.5, mats["neon_green"], col_mechs, physics=False)

    # FACHADA CILINDRICA BLANCA CON CUBO DE ELEVADOR PANORAMICO DE VIDRIO AL CENTRO (ves subir la bola!)
    tx, ty = 257.0, 156.0
    tiers = [
        (24.0, 38.0, 19.4, 18.6),
        (38.0, 52.0, 18.0, 17.2),
        (52.0, 66.0, 16.4, 15.6),
    ]
    # Dos alas laterales curvas de ventanas iluminadas dejando el canal central abierto para el elevador!
    for tidx, (tz0, tz1, r_bot, r_top) in enumerate(tiers):
        # Arco trasero/lateral izquierdo y derecho (deja ventana frontal x=249..265 abierta al elevador!)
        for wtag, a0, a1 in [("WingL", math.radians(118), math.radians(265)), ("WingR", math.radians(-85), math.radians(62))]:
            bm_w = bmesh.new()
            segs_a = 10
            in_b, out_b, in_t, out_t = [], [], [], []
            for ii in range(segs_a + 1):
                aa = a0 + (a1 - a0) * ii / segs_a
                ca, sa = math.cos(aa), math.sin(aa)
                in_b.append(bm_w.verts.new(p2b(tx + ca * (r_bot - 3.2), ty + sa * (r_bot - 3.2), tz0)))
                out_b.append(bm_w.verts.new(p2b(tx + ca * r_bot, ty + sa * r_bot, tz0)))
                in_t.append(bm_w.verts.new(p2b(tx + ca * (r_top - 3.2), ty + sa * (r_top - 3.2), tz1)))
                out_t.append(bm_w.verts.new(p2b(tx + ca * r_top, ty + sa * r_top, tz1)))
            for ii in range(segs_a):
                bm_w.faces.new((out_b[ii], out_b[ii + 1], out_t[ii + 1], out_t[ii]))
                bm_w.faces.new((in_b[ii + 1], in_b[ii], in_t[ii], in_t[ii + 1]))
                bm_w.faces.new((in_t[ii], out_t[ii], out_t[ii + 1], in_t[ii + 1]))
                bm_w.faces.new((out_b[ii], in_b[ii], in_b[ii + 1], out_b[ii + 1]))
            bm_w.faces.new((in_b[0], out_b[0], out_t[0], in_t[0]))
            bm_w.faces.new((out_b[-1], in_b[-1], in_t[-1], out_t[-1]))
            create_mesh_obj(f"HotelTower_Lit{wtag}_{tidx+1}", bm_w, mats["neon_white"], col_mechs, smooth=True)
        add_ring_flat(f"HotelTower_Cornice_{tidx+1}", tx, ty, r_top - 1.2, r_bot + 1.0, tz1 - 1.5, tz1 + 0.6, mats["tower_body"], col_mechs, segs=26)

    # Corona de remate superior con abertura de salida al penthouse
    add_ring_flat("HotelTower_TopCrownRing", tx, ty, 11.0, 16.8, 66.0, 71.5, mats["copper"], col_mechs, segs=26)
    add_ring_flat("HotelTower_CrownGoldTrim", tx, ty, 11.2, 16.2, 71.2, 73.8, mats["gold_metal"], col_mechs, segs=26)
    # Mullions laterales en las alas iluminadas
    for ang_deg in (14, 32, 50, 130, 148, 166):
        a = math.radians(ang_deg)
        b.add_cylinder(f"HotelTower_VMull_{ang_deg}", tx + math.cos(a) * 18.6, ty + math.sin(a) * 18.6, 24.0, 66.0, 1.1, mats["tower_body"], col_mechs, segments=8, physics=False)

    # CUBO DE ELEVADOR TRANSPARENTE AL FRENTE: rieles cromados verticales + cabina iluminada + bola subiendo!
    b.add_cylinder("Hotel_ElevShaft_BackGlow", tx, ty - 2.0, 14.0, 72.0, 10.2, mats["playfield_deep"], col_mechs, segments=16, physics=False)
    for ex_rail, rtag in [(tx - 8.2, "L"), (tx + 8.2, "R")]:
        b.add_cylinder(f"Hotel_ElevRail_{rtag}", ex_rail, ty + 14.0, 4.0, 76.0, 1.4, mats["chrome"], col_mechs, segments=8, physics=False)
        b.add_cylinder(f"Hotel_ElevNeon_{rtag}", ex_rail, ty + 15.8, 22.0, 72.0, 0.9, mats["neon_amber"], col_mechs, segments=6, physics=False)
    # Cabina/plataforma movil del elevador (animable en Z=4..78!) + bola de muestra subiendo dentro!
    b.add_cylinder("Hotel_ElevatorCar_Disk", tx, ty + 6.0, 36.0, 39.0, 9.8, mats["gold_metal"], col_mechs, segments=18, physics=False)
    add_ring_flat("Hotel_ElevatorCar_Glow", tx, ty + 6.0, 7.6, 10.2, 38.5, 40.2, mats["neon_cyan"], col_mechs, segs=18)
    b.add_sphere("Pinball_HotelElevator", tx, ty + 6.0, 48.0, 9.5, mats["chrome"], col_mechs, segments=16, rings=10, physics=False)

    # ENTRADA DEL LOBBY ABIERTA EN PLANTA BAJA (y=180..208, x=242..272) + PUERTAS ARTICULADAS + ALFOMBRA ROJA!
    b.add_box("Hotel_LobbyCarpet", 246, 268, 174, 212, 0.4, 1.6, mats["alley_red"], col_mechs, physics=False)
    add_ring_flat("Hotel_LobbyPortalRing", tx, 192.0, 9.5, 13.5, 0.8, 2.4, mats["neon_amber"], col_mechs, segs=22)
    b.add_cylinder("Hotel_LobbyPortalCore", tx, 192.0, 0.3, 1.4, 9.4, mats["neon_white"], col_mechs, segments=18, physics=False)
    # Pilares dorados del arco de entrada (a los costados, dejando 24 px libres para entrar!)
    b.add_box("Hotel_ArchPost_L", 238, 244, 180, 196, 0.5, 26.0, mats["gold_metal"], col_mechs, bevel=0.4, physics=False)
    b.add_box("Hotel_ArchPost_R", 270, 276, 180, 196, 0.5, 26.0, mats["gold_metal"], col_mechs, bevel=0.4, physics=False)
    # Puertas dobles articuladas abiertas hacia afuera (Hotel_Door_Left / Hotel_Door_Right -> animables!)
    b.add_wall_segment("Hotel_Door_Left", 243.0, 194.0, 236.0, 205.0, 1.5, 22.0, 2.2, mats["gold_metal"], col_mechs, physics=False)
    b.add_wall_segment("Hotel_Door_Right", 271.0, 194.0, 278.0, 205.0, 1.5, 22.0, 2.2, mats["gold_metal"], col_mechs, physics=False)
    # Toldo carmesi elevado (z=24..32 -> la bola pasa limpia por debajo hacia el lobby!)
    awning_bot = [(237, 180), (277, 180), (270, 203), (244, 203)]
    b.add_extruded_polygon("HotelTower_RedAwning", awning_bot, 24.0, 30.0, mats["neon_red"], col_mechs, bevel=0.6, physics=False)
    awning_top = [(241, 182), (273, 182), (267, 199), (247, 199)]
    b.add_extruded_polygon("HotelTower_AwningRidge", awning_top, 29.5, 33.5, mats["alley_crimson"], col_mechs, physics=False)
    b.add_wall_segment("HotelTower_AwningGoldEdge", 244, 203, 270, 203, 25.0, 28.0, 2.2, mats["gold_metal"], col_mechs, physics=False)

    # Columna roja ornamentada con borde dorado, 6 monedas y flecha luminosa apuntando a la puerta del hotel!
    b.add_box("HotelCoins_GoldFrame", 240, 274, 212, 284, 0.4, 1.5, mats["gold_metal"], col_mechs, physics=False)
    b.add_box("HotelCoins_Panel", 242, 272, 214, 282, 0.6, 1.8, mats["alley_crimson"], col_mechs, physics=False)
    for idx, (mx, my) in enumerate([(249, 222), (264, 228), (249, 242), (264, 252), (249, 264), (264, 274)]):
        b.add_cylinder(f"HotelCoin_Rim_{idx+1}", mx, my, 1.0, 2.0, 5.5, mats["gold_metal"], col_mechs, segments=16, physics=False)
        b.add_cylinder(f"HotelCoin_Dark_{idx+1}", mx, my, 1.2, 2.3, 4.1, mats["cabinet_black"], col_mechs, segments=16, physics=False)
        b.add_cylinder(f"HotelCoin_Glow_{idx+1}", mx, my, 1.4, 2.6, 3.0, mats["neon_yellow"], col_mechs, segments=16, physics=False)
    add_tall_triangle_insert("ShotTri_HotelLobby", 257.0, 214.0, 18.0, 7.5, math.radians(-90.0), mats["neon_amber"], mats["dark_iron"], col_mechs)

    # --- D) ZONA INTERACTIVA 2: CAJA DE ARMAS CON TAPA ARTICULADA ABIERTA + BOVEDA ILUMINADA! ---
    crate_phys = [
        (288.0, 412.0),
        (359.0, 396.0),
        (359.0, 480.0),
        (288.0, 480.0),
    ]
    b.add_extruded_polygon("WeaponsCrate_PhysicsBox", crate_phys, 0.0, 24.0, mats["crate_dark"], col_walls, physics=True)
    # Cuerpo hueco exterior con cavidad iluminada de armeria en su interior!
    b.add_box("Crate_VaultInterior_Base", 289, 349, 410, 478, 1.0, 22.0, mats["crate_trim"], col_mechs, bevel=0.8, physics=False)
    b.add_box("Crate_VaultInterior_WallN", 291, 347, 411, 416, 20.0, 27.5, mats["crate_dark"], col_mechs, physics=False)
    b.add_box("Crate_VaultInterior_WallS", 291, 347, 472, 477, 20.0, 27.5, mats["crate_dark"], col_mechs, physics=False)
    b.add_box("Crate_VaultInterior_WallR", 342, 347, 411, 477, 20.0, 27.5, mats["crate_dark"], col_mechs, physics=False)
    b.add_box("Crate_VaultInterior_GlowFloor", 293, 342, 416, 472, 21.5, 23.5, mats["neon_cyan"], col_mechs, physics=False)
    b.add_box("Crate_VaultInterior_Well", 296, 338, 420, 468, 22.5, 24.2, mats["playfield_deep"], col_mechs, physics=False)
    # Silueta luminosa de equipamiento / lock magnetico dentro de la caja abierta
    b.add_box("Crate_VaultInterior_RifleBar", 304, 332, 434, 454, 24.0, 26.8, mats["gunmetal"], col_mechs, bevel=0.4, physics=False)
    b.add_box("Crate_VaultInterior_CoreLED", 308, 328, 439, 449, 26.2, 27.8, mats["neon_amber"], col_mechs, physics=False)

    # Tapa articulada con 5 listones de madera abierta 32 grados sobre bisagras derechas (x=346)!
    hinge_x, hinge_z = 346.0, 28.0
    open_ang = math.radians(32.0)
    ca_lid, sa_lid = math.cos(open_ang), math.sin(open_ang)

    def add_hinged_box(name, lx0, lx1, y0, y1, lz0, lz1, mat):
        # lx es desplazamiento negativo desde hinge_x hacia la izquierda (lx <= 0)
        bm_l = bmesh.new()
        def pt(lx, y, lz):
            rx = hinge_x + lx * ca_lid - lz * sa_lid
            rz = hinge_z + (-lx) * sa_lid + lz * ca_lid
            return p2b(rx, y, rz)
        v000 = bm_l.verts.new(pt(lx0, y0, lz0))
        v100 = bm_l.verts.new(pt(lx1, y0, lz0))
        v110 = bm_l.verts.new(pt(lx1, y1, lz0))
        v010 = bm_l.verts.new(pt(lx0, y1, lz0))
        v001 = bm_l.verts.new(pt(lx0, y0, lz1))
        v101 = bm_l.verts.new(pt(lx1, y0, lz1))
        v111 = bm_l.verts.new(pt(lx1, y1, lz1))
        v011 = bm_l.verts.new(pt(lx0, y1, lz1))
        bm_l.faces.new((v000, v010, v110, v100))
        bm_l.faces.new((v001, v101, v111, v011))
        bm_l.faces.new((v000, v100, v101, v001))
        bm_l.faces.new((v100, v110, v111, v101))
        bm_l.faces.new((v110, v010, v011, v111))
        bm_l.faces.new((v010, v000, v001, v011))
        return create_mesh_obj(name, bm_l, mat, col_mechs, smooth=False)

    add_hinged_box("Crate_HingedLid_Panel", -54.0, 0.0, 413.0, 475.0, 0.0, 2.2, mats["crate_dark"])
    for idx, sl_x in enumerate((-51.0, -41.0, -31.0, -21.0, -11.0)):
        add_hinged_box(f"Crate_HingedLid_Slat_{idx+1}", sl_x, sl_x + 8.2, 414.0, 474.0, 2.0, 4.8, mats["crate_wood"])
    for by in (424.0, 460.0):
        add_hinged_box(f"Crate_HingedLid_Batten_{int(by)}", -54.0, 0.0, by, by + 5.5, 4.4, 6.4, mats["crate_dark"])
    # 2 bisagras metalicas + 2 pistones hidraulicos dorados sosteniendo la tapa abierta!
    for hy_p in (422.0, 466.0):
        b.add_cylinder(f"Crate_Hinge_{int(hy_p)}", hinge_x, hy_p, 26.0, 30.5, 2.2, mats["chrome"], col_mechs, segments=10, physics=False)
        b.add_tube_along_points(f"Crate_HydraulicPiston_{int(hy_p)}", [Vector((304.0, hy_p, 24.0)), Vector((310.0, hy_p, 48.0))], 1.3, mats["gold_metal"], col_mechs, sides=6)

    # 3 DROP TARGETS RETRACTILES con ranuras empotradas + Cuna Magnetica de Multiball Lock dentro de la caja!
    add_ring_flat("Crate_VaultLockCradle_Ring", 314.0, 444.0, 10.0, 14.0, 24.0, 26.2, mats["neon_cyan"], col_mechs, segs=22)
    b.add_sphere("Pinball_CrateLocked", 314.0, 444.0, 32.0, 9.2, mats["chrome"], col_mechs, segments=14, rings=8, physics=False)
    for idx, (hy, th) in enumerate([(420.0, 18.5), (444.0, 9.5), (468.0, 18.5)]):  # Hazard_R2 semihundido mostrando ranura!
        b.add_box(f"Crate_DropSlot_{idx+1}", 274.5, 285.5, hy - 8.5, hy + 8.5, 0.3, 2.2, mats["drain"], col_mechs, physics=False)
        b.add_box(f"Crate_DropSlotBezel_{idx+1}", 273.5, 286.5, hy - 9.5, hy + 9.5, 0.2, 1.5, mats["chrome"], col_mechs, physics=False)
        b.build_target_box(f"Hazard_R{idx+1}", 280.0, hy, 8.5, 15.0, 0.0, mats["plastic_blue"], mats["neon_cyan"], col_mechs, h=th)
        b.add_cylinder(f"Crate_VaultLockLED_{idx+1}", 291.0, hy, 22.0, 24.8, 2.8, mats["neon_green"] if idx == 1 else mats["neon_cyan"], col_mechs, segments=10, physics=False)
    b.add_wall_segment("Crate_HammerHandle", 274, 416, 282, 442, 1.0, 3.0, 2.4, mats["gold_metal"], col_mechs, physics=False)
    b.add_box("Crate_HammerHead", 268, 280, 411, 417, 1.0, 3.6, mats["steel"], col_mechs, physics=False)

    # --- E) BUMPER DORADO/AMBAR + CUMULO DE MONEDAS DORADAS arriba de la caja ---
    b.build_pop_bumper("Bumper_AmberGold", 300.0, 354.0, mats["gold_metal"], mats["neon_amber"], mats["bumper_cap_gold"], mats["chrome"], col_mechs, radius=16.0)
    right_pocket_deflector = [
        (359.0, 272.0),
        (359.0, 404.0),
        (332.0, 396.0),
        (336.0, 326.0),
    ]
    b.add_extruded_polygon("RightCoins_WallDeflector", right_pocket_deflector, 0.0, 20.0, mats["plastic_dark"], col_walls, physics=True)
    coin_cluster = [
        (338, 344, 16.0), (346, 354, 18.5), (336, 364, 19.5), (346, 372, 17.5),
        (350, 382, 19.0), (336, 382, 17.0), (344, 392, 18.0), (328, 388, 15.0),
    ]
    for idx, (cx_c, cy_c, cz_c) in enumerate(coin_cluster):
        b.add_sphere(f"GoldPile_Coin_{idx+1}", cx_c, cy_c, cz_c, 6.2, mats["gold_metal"] if idx % 2 == 0 else mats["neon_amber"], col_mechs, segments=12, rings=8, physics=False)

    # --- F) ZONA INTERACTIVA: MEDALLON PLATEADO CONVERTIDO EN CANON GIRATORIO CON MIRA LASER! ---
    mx, my, mz = 48.0, 434.0, 25.0
    # Aro de rodamiento azimutal luminoso cian + base giratoria del medallon plateado
    add_ring_flat("LeftMedallion_Cannon_Bearing", mx, my, 23.0, 26.8, mz - 1.5, mz + 1.8, mats["neon_cyan"], col_mechs, segs=32)
    b.add_cylinder("LeftMedallion_Cannon_TurretBase", mx, my, mz, mz + 3.4, 24.5, mats["silver_coin"], col_mechs, segments=30, physics=False)
    add_ring_flat("LeftMedallion_Cannon_OuterRim", mx, my, 19.5, 24.8, mz + 3.0, mz + 5.6, mats["chrome"], col_mechs, segs=30)
    add_ring_flat("LeftMedallion_Cannon_InnerRim", mx, my, 10.5, 14.2, mz + 3.0, mz + 5.0, mats["gunmetal"], col_mechs, segs=24)
    for k in range(10):
        a = k * math.pi / 5.0
        b.add_cylinder(f"LeftMedallion_Cannon_Stud_{k}", mx + math.cos(a) * 16.8, my + math.sin(a) * 16.8, mz + 3.2, mz + 5.2, 1.8, mats["chrome"], col_mechs, segments=8, physics=False)

    # Canon articulado montado sobre el medallon apuntando diagonalmente arriba-derecha (-34 deg -> Hotel / Rampa U!)
    c_ang = math.radians(-34.0)
    cca, csa = math.cos(c_ang), math.sin(c_ang)
    cnx, cny = -csa, cca  # normal lateral del canon
    def cpt(along, side, z):
        return Vector((mx + cca * along + cnx * side, my + csa * along + cny * side, z))

    # Cuna trasera + 2 rieles paralelos de lanzamiento + boquilla luminosa + bola cargada + rayo laser de punteria!
    b.add_tube_along_points("LeftMedallion_Cannon_RailL", [cpt(-12, 9.5, mz + 9.0), cpt(30, 9.5, mz + 9.0)], 1.6, mats["chrome"], col_mechs, sides=6)
    b.add_tube_along_points("LeftMedallion_Cannon_RailR", [cpt(-12, -9.5, mz + 9.0), cpt(30, -9.5, mz + 9.0)], 1.6, mats["chrome"], col_mechs, sides=6)
    b.add_tube_along_points("LeftMedallion_Cannon_BotL", [cpt(-12, 5.5, mz + 4.5), cpt(30, 5.5, mz + 4.5)], 1.4, mats["gunmetal"], col_mechs, sides=6)
    b.add_tube_along_points("LeftMedallion_Cannon_BotR", [cpt(-12, -5.5, mz + 4.5), cpt(30, -5.5, mz + 4.5)], 1.4, mats["gunmetal"], col_mechs, sides=6)
    # Embolo trasero del lanzador solenoide del canon
    b.add_tube_along_points("LeftMedallion_Cannon_Plunger", [cpt(-19, 0, mz + 9.5), cpt(-8, 0, mz + 9.5)], 3.2, mats["gold_metal"], col_mechs, sides=8)
    # Arco de boquilla neon cian + rayo laser guia apuntando al tablero
    b.add_tube_along_points(
        "LeftMedallion_Cannon_Muzzle",
        [cpt(28, -10.5, mz + 5.0), cpt(28, -10.5, mz + 15.0), cpt(28, 10.5, mz + 15.0), cpt(28, 10.5, mz + 5.0)],
        1.5, mats["neon_cyan"], col_mechs, sides=6,
    )
    b.add_tube_along_points("LeftMedallion_Cannon_AimBeam", [cpt(30, 0, mz + 9.5), cpt(115, 0, mz + 4.0)], 0.9, mats["neon_cyan"], col_mechs, sides=5)
    b.add_sphere("Pinball_CannonLoaded", mx + cca * 4.0, my + csa * 4.0, mz + 11.5, 9.2, mats["chrome"], col_mechs, segments=16, rings=10, physics=False)
    # Canal alimentador desde el wireform del domo hacia la recamara del canon
    b.add_tube_along_points("LeftDome_ToCannon_FeedL", [Vector((44.0, 400.0, 32.0)), Vector((43.0, 426.0, 31.0))], 1.2, mats["gold_metal"], col_mechs, sides=6)
    b.add_tube_along_points("LeftDome_ToCannon_FeedR", [Vector((53.0, 400.0, 32.0)), Vector((53.0, 426.0, 31.0))], 1.2, mats["gold_metal"], col_mechs, sides=6)

    # long steep guard: a ball coming down the left orbit glances off it into the left inlane (to the flipper)
    # instead of bouncing across the table into the center drain; it closes the top of the left outlane
    left_pocket_guard = [(18.0, 373.5), (61.0, 518.0), (18.0, 518.0)]
    b.add_extruded_polygon("LeftMedallion_WallGuard", left_pocket_guard, 0.0, 22.0, mats["plastic_dark"], col_walls, physics=True)
    b.add_wall_segment("LeftMedallion_NeonEdge", 21.5, 384.0, 59.0, 512.0, 20.0, 23.2, 2.8, mats["neon_green"], col_walls, physics=False)

    # ZONA INTERACTIVA 5B: KICKBACK RETRACTIL EN OUTLANE IZQUIERDO (salva bolas con laser!)
    b.add_cylinder("LeftOutlane_KickbackBase", 41.0, 600.0, 1.0, 12.0, 6.0, mats["gunmetal"], col_mechs, segments=12, physics=False)
    b.add_tube_along_points("LeftOutlane_KickbackPlunger", [Vector((41.0, 608.0, 9.0)), Vector((41.0, 580.0, 9.0))], 2.6, mats["chrome"], col_mechs, sides=8)
    add_tall_triangle_insert("LeftOutlane_KickbackArrow", 41.0, 562.0, 18.0, 6.8, math.radians(-90.0), mats["neon_red"], mats["neon_cyan"], col_mechs)

    # Flasher domo rojo en el pasillo izquierdo medio + spinner de orbita izquierda
    b.add_cylinder("LeftOrbit_FlasherBase", 42.0, 326.0, 18.0, 22.0, 8.6, mats["neon_orange"], col_mechs, segments=14, physics=False)
    b.add_sphere("LeftOrbit_FlasherDome", 42.0, 326.0, 23.5, 7.6, mats["neon_red"], col_mechs, segments=14, rings=8, physics=False)
    b.add_mechanical_spinner("Spinner_LeftOrbit", 44.0, 250.0, 20.0, 22.0, 0.0, mats["chrome"], mats["neon_cyan"], col_mechs)

    # Guias y plasticos divisorios con bordes neon rosa/verde (cerrando huecos < 20 px contra rampas!)
    # the top peaks over the V cap the game puts on the dome ramp's walls (apex about (97, 233)) and slopes down to
    # the orbit lane: a ball falling there rolls into the lane instead of resting between the island and the cap
    left_orbit_island = [(58.0, 250.0), (96.0, 231.0), (94.0, 306.0), (62.0, 336.0)]
    b.add_extruded_polygon("Guide_LeftOrbit_Island", left_orbit_island, 0.0, 22.0, mats["plastic_dark"], col_walls, physics=True)
    b.add_wall_segment("Guide_LeftOrbit_Neon", 58.0, 250.0, 62.0, 336.0, 22, 24.8, 2.8, mats["neon_green"], col_walls, physics=False)

    # Molduras visuales neon rosa flanqueando la rampa derecha (la propia pared de la rampa hace la fisica sin crear doble pared!)
    b.add_wall_segment("Guide_RightRamp_Outer", 316.0, 222.0, 330.0, 294.0, 0, 22, 5.5, mats["plastic_dark"], col_walls, physics=False)
    b.add_wall_segment("Guide_RightRamp_NeonPink", 316.0, 222.0, 330.0, 294.0, 22, 24.8, 3.0, mats["neon_pink"], col_walls, physics=False)
    b.add_wall_segment("Guide_RightRamp_Inner", 282.0, 212.0, 272.0, 292.0, 0, 22, 5.5, mats["plastic_dark"], col_walls, physics=False)
    b.add_wall_segment("Guide_RightRamp_InnerNeon", 282.0, 212.0, 272.0, 292.0, 22, 24.8, 2.8, mats["neon_pink"], col_walls, physics=False)

    b.build_target_box("Medal_1", 122.0, 276.0, 12.0, 7.0, math.radians(-16.0), mats["plastic_blue"], mats["neon_amber"], col_mechs, h=17.0)
    # Medal_2 and Medal_3 sit 22+ px from the tower ramp wall and the right deflector (narrower slits held the ball)
    b.build_target_box("Medal_2", 250.0, 288.0, 11.0, 7.0, math.radians(-26.0), mats["plastic_blue"], mats["neon_pink"], col_mechs, h=17.0)
    b.build_target_box("Medal_3", 308.0, 304.0, 12.0, 6.5, math.radians(60.0), mats["plastic_blue"], mats["neon_amber"], col_mechs, h=17.0)


# ---------------------------------------------------------------------------
# 6. Rampas Metalicas Elevadas, Domo Plateado, Manifold y Sistema de 4 Wireforms
# ---------------------------------------------------------------------------
def build_ramps_and_wireforms(b, mats, col_ramps, col_rails):
    # === 1) RAMPA IZQUIERDA METALICA -> DOMO PLATEADO -> WIREFORM PERIMETRAL IZQUIERDO ===
    ramp_left_ctrl = [
        (108.0, 304.0, 2.0),
        (100.0, 252.0, 24.0),
        (90.0, 200.0, 46.0),
        (78.0, 166.0, 56.0),
    ]
    build_metal_channel_ramp(
        b, "R1_LeftDomeRamp", ramp_left_ctrl,
        deck_mat=mats["dark_iron"], wall_mat=mats["steel"], rim_mat=mats["chrome"],
        col=col_ramps, half_width=13.5, wall_h=11.5, pillar_indices=[14, 22], pillar_mat=mats["chrome"],
    )
    # Emblema rojo circular con radios blancos sobre la placa superior de la rampa izquierda + puente oscuro en la boca
    b.add_cylinder("LeftRamp_RedCrestBase", 94.0, 212.0, 38.0, 41.5, 9.8, mats["neon_red"], col_ramps, segments=20, physics=False)
    add_ring_flat("LeftRamp_RedCrestRing", 94.0, 212.0, 6.2, 9.4, 41.2, 42.6, mats["neon_white"], col_ramps, segs=20)
    for k in range(3):
        a = k * math.pi / 3.0
        b.add_wall_segment(f"LeftRamp_CrestSpoke_{k}", 94 - math.cos(a) * 6.0, 212 - math.sin(a) * 6.0, 94 + math.cos(a) * 6.0, 212 + math.sin(a) * 6.0, 41.2, 42.6, 1.8, mats["neon_white"], col_ramps, physics=False)
    b.add_box("LeftRamp_MidBridge", 94, 122, 276, 290, 16.0, 22.0, mats["cabinet_black"], col_ramps, bevel=0.6, physics=False)
    b.add_box("LeftRamp_MidBridgeTrim", 95, 121, 277, 289, 21.8, 23.0, mats["gunmetal"], col_ramps, physics=False)

    # Iconico Domo Metalico Plateado 180 grados con visor superior luminoso (ves girar la bola!)
    build_silver_half_dome(b, 68.0, 162.0, 52.0, 32.0, mats, col_ramps)
    add_ring_flat("SilverDome_ViewSlotRing", 68.0, 162.0, 11.0, 14.5, 73.0, 75.2, mats["neon_cyan"], col_ramps, segs=24)
    b.add_cylinder("SilverDome_ViewSlotGlass", 68.0, 162.0, 71.5, 73.5, 11.0, mats["car_glass"], col_ramps, segments=20, physics=False)
    b.add_sphere("Pinball_SilverDomeOrbit", 56.0, 164.0, 62.0, 9.0, mats["chrome"], col_ramps, segments=14, rings=8, physics=False)

    # Wireform izquierdo saliendo del domo -> pasa sobre el medallon plateado -> INLANE IZQUIERDO (x=72, y=536)
    wf_left_dome = [
        (54.0, 174.0, 54.0),
        (44.0, 232.0, 46.0),
        (42.0, 326.0, 37.0),
        (48.0, 400.0, 32.0),
        (84.0, 452.0, 24.0),
        (72.0, 496.0, 16.0),
        (72.0, 536.0, 12.0),
    ]
    build_sleek_wireform(
        b, "R1_LeftDome_ToInlane", wf_left_dome,
        rail_mat=mats["chrome"], guard_mat=mats["steel"], hoop_mat=mats["gunmetal"],
        col=col_rails, stanchion_indices=[10, 24, 38],
    )

    # === 2) RAMPA CENTRAL METALICA CON CURVA ASIMETRICA ALREDEDOR DE LA TORRE HOTEL -> MANIFOLD DERECHO ===
    # Sube por el centro-izquierdo, gira pegada al flasher rojo arriba y envuelve la torre hotel hacia la curva derecha!
    ramp_center_u = [
        (178.0, 296.0, 2.0),
        (180.0, 218.0, 26.0),
        (190.0, 134.0, 52.0),
        (206.0, 72.0, 68.0),
        (238.0, 52.0, 72.0),
        (282.0, 62.0, 68.0),
        (318.0, 102.0, 63.0),
        (328.0, 160.0, 58.0),
    ]
    build_metal_channel_ramp(
        b, "R2_CenterUTurnRamp", ramp_center_u,
        deck_mat=mats["gunmetal"], wall_mat=mats["steel"], rim_mat=mats["chrome"],
        col=col_ramps, half_width=13.8, wall_h=12.0, pillar_indices=[18, 34, 48], pillar_mat=mats["chrome"],
    )

    # === PISTA CURVA NEON VERDE MULTICARRIL ARRIBA-DERECHA (3 arcos cromados + 2 tiras neon verde + pista esmeralda!) ===
    for r_off, z_off, rad, mat_r, tag in [
        (72.0, 28.0, 2.0, mats["neon_green"], "NeonOuter"),
        (65.0, 26.0, 1.5, mats["chrome"], "ChromeOuter"),
        (58.0, 24.0, 2.0, mats["neon_green"], "NeonMid"),
        (51.0, 22.0, 1.5, mats["chrome"], "ChromeMid"),
        (44.0, 20.0, 1.4, mats["steel"], "ChromeInner"),
    ]:
        arc_pts = []
        for k in range(17):
            a = math.radians(-82.0 + k * 7.2)
            arc_pts.append(Vector((286.0 + math.cos(a) * r_off, 132.0 + math.sin(a) * (r_off - 4.0), z_off)))
        b.add_tube_along_points(f"UpperRight_Orbit_{tag}", arc_pts, rad, mat_r, col_ramps, sides=6)
    # Pista translucida esmeralda bajo la curva superior derecha
    track_pts = [Vector((286.0 + math.cos(math.radians(-82 + k * 7.2)) * 58.0, 132.0 + math.sin(math.radians(-82 + k * 7.2)) * 54.0, 18.0)) for k in range(17)]
    b.add_ribbon_track("UpperRight_EmeraldDeck", track_pts, 14.0, 2.2, mats["tower_emerald"], col_ramps)

    # === MANIFOLD / DESVIADOR ARTICULADO ARRIBA-DERECHA (brazo desviador + LEDs de ruta + 5 dedos cromados!) ===
    b.add_box("RightManifold_Housing", 310, 344, 144, 184, 52, 68, mats["dark_iron"], col_ramps, bevel=1.0, physics=False)
    b.add_box("RightManifold_TopPlate", 312, 342, 146, 182, 67, 70.5, mats["steel"], col_ramps, bevel=0.5, physics=False)
    b.add_box("RightManifold_FlangeL", 306, 314, 152, 178, 56, 66, mats["chrome"], col_ramps, physics=False)
    b.add_box("RightManifold_FlangeR", 340, 348, 152, 178, 56, 66, mats["chrome"], col_ramps, physics=False)
    # Brazo desviador dorado articulado (Manifold_DiverterArm -> rota para elegir wireform cruzado o derecho!)
    b.add_cylinder("Manifold_DiverterPivot", 327.0, 166.0, 68.0, 75.5, 3.2, mats["gold_metal"], col_ramps, segments=12, physics=False)
    b.add_wall_segment("Manifold_DiverterArm", 327.0, 166.0, 316.0, 184.0, 68.5, 74.0, 2.8, mats["gold_metal"], col_ramps, physics=False)
    # Indicadores LED de ruta activa sobre la tapa del manifold (verde=derecha, ambar=cruzada)
    b.add_cylinder("Manifold_RouteLED_Left", 318.0, 174.0, 70.2, 72.5, 2.6, mats["neon_amber"], col_ramps, segments=10, physics=False)
    b.add_cylinder("Manifold_RouteLED_Right", 336.0, 174.0, 70.2, 72.5, 2.6, mats["neon_green"], col_ramps, segments=10, physics=False)
    for bx in (316, 327, 338):
        b.add_cylinder(f"RightManifold_Bolt_{bx}", bx, 154.0, 70.0, 73.0, 2.0, mats["chrome"], col_ramps, segments=10, physics=False)
    # 5 dedos paralelos cromados saliendo del manifold hacia los wireforms
    for fx in (315.0, 321.0, 327.0, 333.0, 339.0):
        b.add_tube_along_points(f"RightManifold_Finger_{int(fx)}", [Vector((fx, 176.0, 62.0)), Vector((fx + 2.0, 206.0, 56.0))], 1.1, mats["chrome"], col_ramps, sides=6)

    # === 5) ZONA INTERACTIVA 1: RIEL AEREO DORADO SALIENDO DE LA AZOTEA DEL HOTEL -> MANIFOLD DERECHO! ===
    # La bola entra por el lobby en (257, 194, Z=4), sube por el elevador de vidrio (Z=4..79), sale por el techo del edificio!
    hotel_elevator_full_curve = [
        (257.0, 194.0, 4.0),
        (257.0, 166.0, 22.0),
        (257.0, 156.0, 48.0),
        (257.0, 140.0, 72.0),
        (257.0, 114.0, 79.0),
        (286.0, 118.0, 77.0),
        (312.0, 138.0, 71.0),
        (328.0, 168.0, 60.0),
    ]
    b.record_curve("R5_HotelElevator_ToRoofExit", hotel_elevator_full_curve)
    # Tramo aereo visible saliendo desde la puerta del penthouse de la azotea hasta el manifold derecho (pasa LIMPIO arriba de la rampa U!)
    hotel_roof_rail_vis = [
        (257.0, 114.0, 81.0),
        (286.0, 118.0, 79.0),
        (312.0, 138.0, 73.0),
        (328.0, 168.0, 62.0),
    ]
    build_sleek_wireform(
        b, "R5_HotelRoofSkyRail", hotel_roof_rail_vis,
        rail_mat=mats["gold_metal"], guard_mat=mats["neon_amber"], hoop_mat=mats["chrome"],
        col=col_rails, samples=8, hoop_step=6, stanchion_indices=None, record=False,
    )
    # Bola de muestra saliendo justo por la azotea del hotel hacia el riel aereo dorado!
    b.add_sphere("Pinball_HotelRoofExit", 294.0, 124.0, 81.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)

    # === 6) ZONA INTERACTIVA 4: CURVA SUBTERRANEA VUK -> SALIDA POR ARO ROJO SUPERIOR + CHUTE! ===
    subway_vuk_curve = [
        (148.0, 226.0, 2.0),
        (142.0, 160.0, -14.0),
        (114.0, 70.0, -14.0),
        (106.0, 26.0, 48.0),
        (106.0, 34.0, 46.0),
        (101.0, 66.0, 36.0),
        (94.0, 108.0, 12.0),
    ]
    b.record_curve("R6_SubwayVUK_ToRedChute", subway_vuk_curve)
    b.add_sphere("Pinball_RedGalleryChute", 105.0, 42.0, 50.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)

    # === 7) CURVA SECRETA DEBAJO DEL AUTO ELEVADO -> TUNEL GARAJE -> ARO ROJO SUPERIOR! ===
    b.record_curve("R7_CarUnderground_ToGarage", [
        (212.0, 222.0, 2.0),
        (212.0, 192.0, -4.0),
        (212.0, 142.0, -12.0),
        (140.0, 76.0, -14.0),
        (106.0, 26.0, 48.0),
        (106.0, 34.0, 46.0),
        (101.0, 66.0, 36.0),
        (94.0, 108.0, 12.0),
    ])

    # === 8) CURVA LOCK BOVEDA CAJA DE ARMAS -> EXPULSION DIAGONAL AL CENTRO! ===
    b.record_curve("R8_CrateVault_LockKickout", [
        (280.0, 444.0, 2.0),
        (314.0, 444.0, 16.0),
        (280.0, 434.0, 10.0),
        (244.0, 398.0, 2.0),
    ])

    # === 9) CURVA DE CARGA Y DISPARO DEL CANON GIRATORIO IZQUIERDO! ===
    b.record_curve("R9_LeftMedallion_CannonFeed", [
        (48.0, 400.0, 32.0),
        (48.0, 434.0, 31.0),
        (76.0, 415.0, 26.0),
        (110.0, 392.0, 6.0),
    ])

    # === 3) ICONICO WIREFORM DIAGONAL CRUZANDO TODO EL TABLERO (Manifold Der -> Izq -> Inlane Izq!) ===
    wf_cross_diag = [
        (322.0, 194.0, 56.0),
        (246.0, 220.0, 50.0),
        (164.0, 250.0, 44.0),
        (86.0, 282.0, 38.0),
        (54.0, 316.0, 34.0),
        (58.0, 386.0, 29.0),
        (86.0, 448.0, 24.0),
        (74.0, 496.0, 17.0),
        (74.0, 536.0, 12.5),
    ]
    build_sleek_wireform(
        b, "R2_CrossDiagonal_ToLeftInlane", wf_cross_diag,
        rail_mat=mats["chrome"], guard_mat=mats["chrome"], hoop_mat=mats["steel"],
        col=col_rails, samples=8, hoop_step=9, stanchion_indices=[20, 44],
    )

    # === 4) RAMPA DERECHA -> MANIFOLD -> DOBLE BANCO APILADO DE WIREFORMS DERECHOS -> INLANE DERECHO ===
    ramp_right_ctrl = [
        (288.0, 308.0, 2.0),
        (300.0, 256.0, 22.0),
        (314.0, 204.0, 44.0),
        (326.0, 174.0, 54.0),
    ]
    build_metal_channel_ramp(
        b, "R3_RightTowerRamp", ramp_right_ctrl,
        deck_mat=mats["dark_iron"], wall_mat=mats["steel"], rim_mat=mats["chrome"],
        col=col_ramps, half_width=12.5, wall_h=10.5, pillar_indices=[14], pillar_mat=mats["chrome"],
    )
    # Placa puente oscura sobre la rampa derecha (como en la foto) + chevron rosa/azul en plasticos laterales
    b.add_box("RightRamp_MidBridge", 286, 314, 254, 274, 20.0, 26.0, mats["cabinet_black"], col_ramps, bevel=0.5, physics=False)
    b.add_box("RightRamp_MidBridgeRim", 287, 313, 255, 273, 25.8, 27.0, mats["gunmetal"], col_ramps, physics=False)
    b.add_tube_along_points(
        "RightRamp_OuterChevronPink",
        [Vector((318, 220, 25.5)), Vector((336, 256, 25.5)), Vector((322, 294, 25.5))],
        1.7, mats["neon_pink"], col_ramps, sides=6,
    )
    b.add_tube_along_points(
        "RightRamp_OuterChevronBlue",
        [Vector((315, 224, 24.5)), Vector((331, 256, 24.5)), Vector((319, 290, 24.5))],
        1.2, mats["neon_cyan"], col_ramps, sides=6,
    )

    # Wireform superior derecho (banco apilado pegado al flanco -> barrido curvo al INLANE DERECHO x=308, y=534)
    wf_right_top = [
        (332.0, 178.0, 56.0),
        (352.0, 228.0, 49.0),
        (356.0, 318.0, 40.0),
        (356.0, 418.0, 30.0),
        (352.0, 476.0, 22.0),
        (328.0, 508.0, 16.0),
        (308.0, 536.0, 12.0),
    ]
    build_sleek_wireform(
        b, "R3_RightStackTop_ToInlane", wf_right_top,
        rail_mat=mats["chrome"], guard_mat=mats["chrome"], hoop_mat=mats["steel"],
        col=col_rails, samples=8, hoop_step=8, stanchion_indices=[12, 28],
    )

    # Segundo wireform inferior paralelo/apilado en el flanco derecho (termina limpio en x=308, y=534)
    wf_right_low = [
        (328.0, 240.0, 36.0),
        (344.0, 296.0, 31.0),
        (346.0, 386.0, 24.0),
        (342.0, 464.0, 19.0),
        (324.0, 502.0, 15.0),
        (308.0, 534.0, 11.5),
    ]
    build_sleek_wireform(
        b, "R4_RightStackLow_ToInlane", wf_right_low,
        rail_mat=mats["steel"], guard_mat=mats["chrome"], hoop_mat=mats["gunmetal"],
        col=col_rails, samples=7, hoop_step=8, stanchion_indices=[14],
    )

    b.add_sphere("Pinball_UTurnApex", 238.0, 52.0, 81.0, 10.0, mats["chrome"], col_ramps, segments=18, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_05_nocturna.py", niveles={"rampa_u": 72.0, "domo": 56.0, "manifold": 58.0, "azotea_hotel": 81.0})

    col_base = get_or_create_collection("01_Gabinete_y_Delantal")
    col_sky = get_or_create_collection("02_Skyline_y_Galeria")
    col_art = get_or_create_collection("03_Tablero_y_Medallon")
    col_walls = get_or_create_collection("04_Paredes_y_Carril")
    col_mechs = get_or_create_collection("05_Mecanismos_3D")
    col_ramps = get_or_create_collection("06_Rampas_y_Domo")
    col_rails = get_or_create_collection("07_Wireforms_Habitrails")
    col_play = get_or_create_collection("08_Flippers_y_Bolas")
    col_studio = get_or_create_collection("09_Camara_y_Luces")

    build_cabinet_and_apron(b, mats, col_base)
    build_skyline_and_upper_gallery(b, mats, col_sky)
    build_playfield_art_and_inserts(b, mats, col_art)
    build_walls_and_lower_playfield(b, mats, col_walls, col_play)
    build_iconic_mechs_and_targets(b, mats, col_walls, col_mechs)
    build_ramps_and_wireforms(b, mats, col_ramps, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#ffffff", fill_hex="#d8ecff", rim_hex="#b0ffee")

    bundle = b.export_map_bundle(SCRIPT_DIR, "mapa_05_nocturna")

    # Agregar contrato de zonas interactivas al _fisica.json (retrocompatible con exportar_fisica.py!)
    import json
    with open(bundle["json"], "r", encoding="utf-8") as f:
        datos = json.load(f)
    datos["zonas_interactivas"] = [
        {
            "id": "hotel_lobby_elevador",
            "tipo": "elevator_portal",
            "entrada": {"x": 257.0, "y": 194.0, "z": 0.0, "r": 13.5},
            "salida": {"x": 328.0, "y": 168.0, "z": 60.0},
            "curva": "R5_HotelElevator_ToRoofExit",
            "encadena_con": ["R2_CrossDiagonal_ToLeftInlane", "R3_RightStackTop_ToInlane"],
            "mallas_animables": ["Hotel_Door_Left", "Hotel_Door_Right", "Hotel_ElevatorCar_Disk", "Hotel_ElevatorCar_Glow", "Hotel_RoofHatch_N", "Hotel_RoofHatch_S"],
            "descripcion": "Bola entra por las puertas del lobby, sube visiblemente por el elevador panoramico de cristal y sale por la azotea del edificio al riel dorado hacia el manifold derecho.",
        },
        {
            "id": "subway_vuk_galeria_roja",
            "tipo": "subway_vuk",
            "entrada": {"x": 148.0, "y": 226.0, "z": 0.0, "r": 13.0},
            "salida": {"x": 94.0, "y": 108.0, "z": 12.0},
            "curva": "R6_SubwayVUK_ToRedChute",
            "mallas_animables": ["Subway_VUK_NeonRing", "UpperGallery_RedRing_2"],
            "descripcion": "Tunel subterraneo en el callejon carmesi: traga la bola y la lanza arriba saliendo por el aro rojo central de la galeria hacia el chute metalico y disco espiral.",
        },
        {
            "id": "armory_crate_vault",
            "tipo": "drop_targets_and_lock",
            "blancos_retractiles": ["Hazard_R1", "Hazard_R2", "Hazard_R3"],
            "desplazamiento_drop_z": -18.0,
            "entrada_lock": {"x": 280.0, "y": 444.0, "z": 0.0, "r": 14.0},
            "curva_lock": "R8_CrateVault_LockKickout",
            "mallas_animables": ["Hazard_R1_Body", "Hazard_R2_Body", "Hazard_R3_Body", "Crate_HingedLid_Panel", "Crate_HingedLid_Slat_1", "Crate_HingedLid_Slat_2", "Crate_HingedLid_Slat_3", "Crate_HingedLid_Slat_4", "Crate_HingedLid_Slat_5", "Crate_VaultLockLED_1", "Crate_VaultLockLED_2", "Crate_VaultLockLED_3"],
            "descripcion": "Los 3 blancos cian son drop targets retractiles: al tumbar los 3 se hunden en el piso (Z=-18), abren la tapa articulada con pistones hidraulicos y habilitan el lock de Multiball dentro de la boveda.",
        },
        {
            "id": "bank4_retractable_shortcut",
            "tipo": "drop_targets_shortcut",
            "blancos_retractiles": ["Hazard_L1", "Hazard_L2", "Hazard_L3", "Hazard_L4"],
            "desplazamiento_drop_z": -18.0,
            "pasaje_oculto": {"x": 106.0, "y": 186.0, "r": 16.0},
            "mallas_animables": ["Hazard_L1_Body", "Hazard_L2_Body", "Hazard_L3_Body", "Hazard_L4_Body", "Bank4_HiddenPass_Floor"],
            "descripcion": "Banco de 4 drop targets inclinados junto al disco espiral: al tumbar los 4 se retraen al piso y desbloquean el atajo iluminado y multiplicador x2.",
        },
        {
            "id": "car_hydraulic_lift_tunnel",
            "tipo": "lift_bash_tunnel",
            "blancos_activacion": ["Chest_Center_1", "Chest_Center_2"],
            "golpes_para_elevar": 3,
            "altura_elevacion_z": 16.0,
            "entrada_tunel": {"x": 212.0, "y": 222.0, "z": 0.0, "r": 14.0},
            "curva_tunel": "R7_CarUnderground_ToGarage",
            "mallas_animables": ["Car_BashBody_LiftFrame", "Car_BashBody_Chassis", "Car_BashBody_Hood", "Car_BashBody_Roof", "Car_BashBody_HeadlightL", "Car_BashBody_HeadlightR", "Car_LiftPillar_Rod_1", "Car_LiftPillar_Rod_2", "Car_LiftPillar_Rod_3", "Car_LiftPillar_Rod_4"],
            "descripcion": "Auto deportivo sobre 4 columnas hidraulicas: 3 impactos levantan el chasis (+16 px en Z) destapando la rampa subterranea secreta hacia el tunel de garaje y erupcion por la galeria roja.",
        },
        {
            "id": "left_medallion_cannon",
            "tipo": "rotating_cannon",
            "pivote": {"x": 48.0, "y": 434.0, "z": 25.0},
            "carga_desde_curva": "R1_LeftDome_ToInlane",
            "curva_carga": "R9_LeftMedallion_CannonFeed",
            "angulo_min_deg": -58.0,
            "angulo_max_deg": -12.0,
            "velocidad_disparo": 1350.0,
            "mallas_animables": ["LeftMedallion_Cannon_TurretBase", "LeftMedallion_Cannon_OuterRim", "LeftMedallion_Cannon_RailL", "LeftMedallion_Cannon_RailR", "LeftMedallion_Cannon_Muzzle", "LeftMedallion_Cannon_AimBeam", "LeftMedallion_Cannon_Plunger"],
            "descripcion": "El medallon plateado izquierdo rota como torreta de canon: al activar modo canon, la bola del domo cae a la recamara, el canon barre el tablero con mira laser y el jugador dispara con Espacio hacia el Hotel o blancos.",
        },
        {
            "id": "center_popup_save_post",
            "tipo": "retractable_post",
            "centro": {"x": 191.0, "y": 686.0, "r": 5.6},
            "altura_activo_z": 19.2,
            "altura_retraido_z": -19.0,
            "duracion_ball_save_s": 10.0,
            "mallas_animables": ["CenterPost_PopUp_Shaft", "CenterPost_PopUp_Rubber", "CenterPost_PopUp_GlowCap", "CenterPost_PopUp_Pin"],
            "descripcion": "Poste salvador retractil centrado en el medallon SHOOT AGAIN entre los flippers: emerge fisicamente durante Ball Save (10 s) impidiendo drenaje central y se hunde bajo el tablero al terminar.",
        },
        {
            "id": "red_disc_turntable",
            "tipo": "spinning_disc",
            "centro": {"x": 148.0, "y": 136.0, "r": 22.0},
            "mallas_animables": ["RedDisc_Rotor_CapBase", "RedDisc_Rotor_SpinBar", "RedDisc_Rotor_CenterMag"],
            "descripcion": "Disco espiral magnetico giratorio que acelera y desvia la bola lateralmente hacia el banco de 4 blancos o hacia la galeria superior.",
        },
        {
            "id": "manifold_diverter_gate",
            "tipo": "diverter_gate",
            "centro": {"x": 327.0, "y": 166.0, "z": 60.0},
            "rutas": ["R2_CrossDiagonal_ToLeftInlane", "R3_RightStackTop_ToInlane"],
            "mallas_animables": ["Manifold_DiverterArm", "Manifold_RouteLED_Left", "Manifold_RouteLED_Right"],
            "descripcion": "Brazo desviador articulado en el manifold derecho: alterna retornos entre el wireform diagonal cruzado (inlane izq) y la pila derecha (inlane der).",
        },
        {
            "id": "left_outlane_kickback",
            "tipo": "kickback",
            "entrada": {"x": 41.0, "y": 588.0, "z": 0.0, "r": 12.0},
            "mallas_animables": ["LeftOutlane_KickbackPlunger", "LeftOutlane_KickbackArrow"],
            "descripcion": "Kickback laser en el outlane izquierdo que devuelve la bola hacia arriba cuando esta encendido.",
        },
    ]
    with open(bundle["json"], "w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print(f"ZONAS_INTERACTIVAS: {len(datos['zonas_interactivas'])} zonas guardadas en {bundle['json']}")


if __name__ == "__main__":
    main()
