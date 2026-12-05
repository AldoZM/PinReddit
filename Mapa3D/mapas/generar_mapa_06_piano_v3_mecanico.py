"""
Mapa 06 — OPCION 3 PRO: INTERIOR DEL GRAN PIANO / ARPA, MARTILLOS Y METRONOMO PRO (PinReddit)
Version Pro de alta densidad (~950+ mallas, 4 rampas curvas completas + espiral helicoidal 3D
corkscrew + 5 wireforms en triple cascada derecha + monumentos 3D + plasticos lutier + 10 domos
flasher) inspirada en Ref 2:

  - Tablero = INTERIOR REAL DE UN GRAN PIANO ABIERTO: tabla armonica de madera abeto/caoba,
    12 cuerdas diagonales de bronce/acero, 2 rosetones acusticos dorados, fila esculpida de
    10 martillos de fieltro rojo con macillos y clavijero dorado de 16 clavijas cromadas atras!
  - 4 Rampas Completas Jugables (emparejadas 1:1 en mesaAGY.js) + 5 Wireforms (incluyendo
    corkscrew helicoidal 3D izquierdo y triple cascada derecha!):
      * R1_CorkscrewTuningRamp (izq): sube sobre madera/fieltro esmeralda hasta el Balcon del
        Diapason Dorado gigante sup-izq (Z=52..98) -> Espiral Helicoidal 3D Corkscrew (W1) en
        laton descendiendo por el flanco izquierdo -> Inlane Izq.
      * R2_DiagonalHarpBridgeRamp (centro-izq): cruza sobre los 10 martillos de fieltro hacia el
        Gran Metronomo Piramidal Monumental sup-der (Z=32..118) con pendulo oscilante y campana ->
        Puente Wireform Diagonal Alto (W2) con Lira Dorada 3D suspendida -> Inlane Izq.
      * R3_PinblockSkyRamp (centro-der): rodea los 3 bumpers de martillo hacia la Pasarela Alta
        del Clavijero (Z=66) -> Manifold Dorado de 5 dedos -> Wireform Medio Derecho (W3) -> Inlane Der.
      * R4_SoundboardKeyboardRamp (flanco der): rampa lutier con teclas marfil/ebano -> Wireform
        Exterior Cromado (W4) + 3er riel de cobre W5 (triple pila derecha estilo Ref 2!) -> Inlane Der.
  - Arena Gong Izquierda (Bumper_ResonatorGong rodeado de 5 LEDs armonicos + escudo esmeralda),
    escalera central ascendente de 7 peldanos de Tempo (LENTO->PRESTO) flanqueada por columnas de
    combo, arco curvo de 11 teclas de piano sobre los flippers, 2 spinners, scoop de resonancia,
    escudos plasticos sobre postes cromados y 10 domos flasher!
"""

import json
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
from piano_pro_kit import (
    CX_PLAY, add_ring_flat, add_oriented_box, add_diamond_insert, add_tall_triangle_insert,
    add_circle_insert, add_shot_insert_trail, add_music_note_3d, add_flasher_dome,
    add_plastic_shield, add_manifold_hub, build_pro_ramp, build_pro_wireform,
    make_helix_points, build_standard_lower_playfield,
)


def build_materials():
    return {
        "spruce_base": make_mat("M_SpruceBase", E32["mahogany"], metallic=0.05, roughness=0.44),
        "spruce_plank": make_mat("M_SprucePlank", E32["wood"], metallic=0.05, roughness=0.42),
        "spruce_light": make_mat("M_SpruceLight", E32["sand"], metallic=0.04, roughness=0.46),
        "mahogany": make_mat("M_Mahogany", E32["plum"], metallic=0.08, roughness=0.38),
        "ebony_gloss": make_mat("M_EbonyGloss", E32["void"], metallic=0.16, roughness=0.26),
        "lane_floor": make_mat("M_LaneFloor", "#140f18", metallic=0.10, roughness=0.42),
        "drain": make_mat("M_Drain", "#080710", metallic=0.08, roughness=0.70),

        "felt_emerald": make_mat("M_FeltEmerald", E32["darkgreen"], metallic=0.03, roughness=0.66),
        "felt_green": make_mat("M_FeltGreen", E32["emerald"], metallic=0.04, roughness=0.56, emission_hex=E32["emerald"], emission_strength=0.24),
        "felt_crimson": make_mat("M_FeltCrimson", E32["crimson"], metallic=0.04, roughness=0.52, emission_hex=E32["crimson"], emission_strength=0.34),
        "felt_red": make_mat("M_FeltRed", E32["red"], metallic=0.05, roughness=0.46, emission_hex=E32["red"], emission_strength=0.28),

        "ivory_key": make_mat("M_IvoryKey", E32["white"], metallic=0.04, roughness=0.20, emission_hex=E32["cream"], emission_strength=0.14),
        "ivory_cream": make_mat("M_IvoryCream", E32["cream"], metallic=0.04, roughness=0.28),

        "brass_gold": make_mat("M_BrassGold", E32["amber"], metallic=0.58, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.20),
        "brass_bright": make_mat("M_BrassBright", E32["yellow"], metallic=0.54, roughness=0.18, emission_hex=E32["amber"], emission_strength=0.30),
        "copper": make_mat("M_Copper", E32["terracotta"], metallic=0.54, roughness=0.26),
        "bronze_dark": make_mat("M_BronzeDark", E32["rust"], metallic=0.50, roughness=0.32),
        "steel": make_mat("M_Steel", E32["chrome"], metallic=0.52, roughness=0.22),
        "chrome": make_mat("M_Chrome", E32["white"], metallic=0.60, roughness=0.12),
        "dark_iron": make_mat("M_DarkIron", E32["navy"], metallic=0.54, roughness=0.36),

        "flipper_body": make_mat("M_FlipperIvory", E32["cream"], metallic=0.05, roughness=0.20, emission_hex=E32["cream"], emission_strength=0.20),
        "flipper_rubber": make_mat("M_FlipperRubber", E32["void"], metallic=0.04, roughness=0.58),
        "plunger_knob": make_mat("M_PlungerEmerald", E32["emerald"], metallic=0.12, roughness=0.24, emission_hex=E32["green"], emission_strength=0.52),

        "glow_emerald": make_mat("M_GlowEmerald", E32["emerald"], metallic=0.05, roughness=0.20, emission_hex=E32["green"], emission_strength=0.96),
        "glow_gold": make_mat("M_GlowGold", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.92),
        "glow_yellow": make_mat("M_GlowYellow", E32["amber"], metallic=0.05, roughness=0.20, emission_hex=E32["yellow"], emission_strength=0.94),
        "glow_orange": make_mat("M_GlowOrange", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["orange"], emission_strength=0.94),
        "glow_red": make_mat("M_GlowRed", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["red"], emission_strength=0.92),
        "glow_cyan": make_mat("M_GlowCyan", E32["blue"], metallic=0.05, roughness=0.20, emission_hex=E32["cyan"], emission_strength=0.95),
        "glow_white": make_mat("M_GlowWhite", E32["chrome"], metallic=0.04, roughness=0.18, emission_hex=E32["white"], emission_strength=0.96),

        "bumper_skirt": make_mat("M_BumperSkirt", E32["cream"], metallic=0.08, roughness=0.26),
        "bumper_cap_felt": make_mat("M_BumperCapFelt", E32["crimson"], metallic=0.12, roughness=0.30, emission_hex=E32["red"], emission_strength=0.28),
        "bumper_cap_brass": make_mat("M_BumperCapBrass", E32["amber"], metallic=0.56, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.26),
    }


def build_cabinet_and_apron(b, mats, col_base):
    b.add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, mats["spruce_base"], col_base, physics=False)
    b.add_box("LaunchLane_Floor", 364, 397, 80, 725, -0.2, 0.5, mats["lane_floor"], col_base, physics=False)
    b.add_box("Drain_Pit", 20, 362, 695, 760, -2.5, 0.3, mats["drain"], col_base, physics=False)

    b.add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 48, mats["mahogany"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 48, mats["mahogany"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 68, mats["mahogany"], col_base, bevel=1.6, physics=False)
    b.add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, mats["mahogany"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, mats["ebony_gloss"], col_base, physics=False)

    b.add_box("Cabinet_SideRail_L", -3, 15, -18, 772, 48, 52, mats["ebony_gloss"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_SideRail_R", 403, 421, -18, 772, 48, 52, mats["ebony_gloss"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_LockdownBar", -8, 426, 764, 792, 22, 35, mats["ebony_gloss"], col_base, bevel=2.2, physics=False)
    b.add_box("Cabinet_LockdownTrim", 6, 412, 768, 788, 34.5, 36.2, mats["copper"], col_base, bevel=0.4, physics=False)

    b.add_cylinder("Lockdown_ActionBezel", 209.0, 778.0, 35.5, 38.5, 11.6, mats["brass_gold"], col_base, segments=22, physics=False)
    b.add_cylinder("Lockdown_ActionRing", 209.0, 778.0, 37.5, 40.5, 9.0, mats["glow_emerald"], col_base, segments=22, physics=False)
    b.add_sphere("Lockdown_ActionDome", 209.0, 778.0, 39.0, 7.2, mats["glow_emerald"], col_base, segments=18, rings=10, physics=False)

    # 4 Lamparas lutier de bronce sobre los muros laterales
    for cy in (196.0, 492.0):
        for tag, cx in [("L", 16.0), ("R", 402.0)]:
            add_flasher_dome(b, f"LuthierLamp_{tag}_{int(cy)}", cx, cy, 38.0, 4.4, mats["brass_gold"], mats["glow_emerald"], col_base)

    for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
        bm_b = bmesh.new()
        rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        bmesh.ops.create_cone(bm_b, cap_ends=True, segments=16, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S, matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, mats["brass_gold"], col_base, smooth=True)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(bm_k, cap_ends=True, segments=16, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S, matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, mats["glow_emerald"], col_base, smooth=True)

    arch_pts, inner_steel_pts = [], []
    segs = 38
    acx, acy, arx, ary = 209.0, 128.0, 189.0, 122.0
    for i in range(segs + 1):
        ang = math.pi + (math.pi * i / segs)
        arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
        inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 4.5), acy + math.sin(ang) * (ary - 4.5), 11.0)))
    b.add_polyline_wall("UpperArch_Wall", arch_pts, 0, 36, 7.5, mats["ebony_gloss"], col_base, physics=True)
    b.add_polyline_wall("UpperArch_TopRail", arch_pts, 36, 39.4, 4.4, mats["felt_crimson"], col_base, physics=False)
    b.add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.6, mats["brass_gold"], col_base, sides=8)

    sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 128)]
    b.add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 30, mats["mahogany"], col_base, physics=False)
    sp_r = [(209, -8), (400, -8), (400, 128)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
    b.add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 30, mats["mahogany"], col_base, physics=False)

    apron_l = [(20, 646), (146, 718), (146, 758), (20, 758)]
    apron_r = [(362, 646), (362, 758), (236, 758), (236, 718)]
    b.add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 23, mats["mahogany"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 23, mats["mahogany"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_CenterBridge", [(142, 716), (191, 738), (240, 716), (240, 758), (142, 758)], 18.5, 23.0, mats["felt_emerald"], col_base, physics=False)
    b.add_tube_along_points("Apron_BrassBorder", [Vector((24, 650, 24.0)), Vector((191, 738, 24.0)), Vector((358, 650, 24.0)), Vector((358, 754, 24.0)), Vector((24, 754, 24.0)), Vector((24, 650, 24.0))], 1.9, mats["brass_gold"], col_base, sides=6)

    b.add_box("Apron_LuthierPlaque", 32, 130, 708, 748, 22.8, 24.6, mats["brass_gold"], col_base, physics=False)
    b.add_box("Apron_LuthierInner", 35, 127, 711, 745, 23.2, 25.0, mats["felt_emerald"], col_base, physics=False)
    for k in range(5):
        b.add_box(f"Apron_HarpBar_{k}", 44 + k * 16, 48 + k * 16, 716, 740, 25.0, 26.2, mats["brass_bright"], col_base, physics=False)
    for pidx, px in enumerate((171.0, 191.0, 211.0)):
        b.add_box(f"Apron_BrassPedalShaft_{pidx+1}", px - 3.0, px + 3.0, 732, 748, 24.4, 26.4, mats["brass_gold"], col_base, bevel=0.3, physics=False)
        b.add_cylinder(f"Apron_BrassPedalTip_{pidx+1}", px, 748.5, 24.4, 26.8, 4.4, mats["brass_bright"], col_base, segments=14, physics=False)
    b.add_box("Apron_RightPlaque", 252, 348, 708, 748, 22.8, 24.6, mats["brass_gold"], col_base, physics=False)
    b.add_box("Apron_RightFelt", 255, 345, 711, 745, 23.2, 25.0, mats["felt_crimson"], col_base, physics=False)
    for rx in (274.0, 300.0, 326.0):
        add_ring_flat(f"Apron_Rose_{int(rx)}", rx, 728.0, 5.0, 9.5, 25.0, 26.5, mats["brass_bright"], col_base, segs=16)


def build_pinblock_backdrop(b, mats, col_back):
    b.add_box("Pinblock_BackFrame", 18, 398, -28, -6, 30, 88, mats["ebony_gloss"], col_back, physics=False)
    b.add_box("Pinblock_CastIronPlate", 30, 386, -20, -2, 36, 80, mats["brass_gold"], col_back, bevel=1.2, physics=False)
    b.add_box("Pinblock_RedFeltStrip", 34, 382, -2, 4, 42, 52, mats["felt_crimson"], col_back, physics=False)
    # 16 clavijas cromadas en 2 hileras + 4 costillas fundidas de arpa
    for i in range(16):
        px = 46.0 + i * 21.5
        pz = 60.0 if (i % 2 == 0) else 72.0
        b.add_cylinder(f"Pinblock_TuningPeg_{i+1}", px, -1.0, pz - 3.5, pz + 3.5, 4.2, mats["chrome"], col_back, segments=12, physics=False)
        b.add_cylinder(f"Pinblock_PegCore_{i+1}", px, 3.0, pz - 2.0, pz + 2.0, 2.5, mats["dark_iron"], col_back, segments=8, physics=False)
    for tag, sx in [("Left", 28.0), ("Right", 386.0)]:
        b.add_box(f"Pinblock_Pillar_{tag}", sx - 11.0, sx + 11.0, -26, 20, 30, 102, mats["mahogany"], col_back, bevel=1.2, physics=False)
        b.add_box(f"Pinblock_PillarCap_{tag}", sx - 13.0, sx + 13.0, -28, 22, 100, 106, mats["brass_bright"], col_back, bevel=0.6, physics=False)
    for fx in (88.0, 168.0, 248.0, 328.0):
        add_flasher_dome(b, f"Pinblock_Lamp_{int(fx)}", fx, -2.0, 80.0, 4.2, mats["brass_gold"], mats["glow_yellow"], col_back)

    # Deflector curvo sup-izq + escudo esmeralda + flasher
    arch_feed_pts = [(88.0, 38.0), (112.0, 25.0), (140.0, 18.0), (128.0, 48.0), (102.0, 56.0)]
    b.add_extruded_polygon("UpperArch_BumperFeed", arch_feed_pts, 0.0, 24.0, mats["ebony_gloss"], col_back, bevel=0.6, physics=True)
    add_plastic_shield(b, "UpperArch_FeedShield", arch_feed_pts, 24.0, mats["felt_emerald"], mats["brass_gold"], mats["chrome"], col_back, post_indices=[], dome_xy=(116.0, 36.0), dome_mat=mats["glow_emerald"])

    # 3 Carriles Superiores
    for idx, dx in enumerate([173.0, 209.0]):
        b.add_wall_segment(f"UpperLane_Divider_{idx+1}", dx, 46.0, dx, 72.0, 0.0, 21.0, 5.2, mats["brass_gold"], col_back, cap_posts=True, cap_mat=mats["felt_red"], physics=True)
    for idx, (lx, lmat) in enumerate([(155.0, mats["glow_emerald"]), (191.0, mats["glow_yellow"]), (227.0, mats["glow_red"])]):
        add_circle_insert(b, f"UpperLane_Insert_{idx+1}", lx, 59.0, 6.4, lmat, mats["ebony_gloss"], col_back)


def build_soundboard_playfield_art_dense(b, mats, col_art):
    bm_floor = bmesh.new()
    for tx in range(28, 354, 22):
        if ((tx - 28) // 22) % 2 == 0:
            x0, x1, y0, y1 = tx, min(tx + 20, 356), 128, 646
            v = [bm_floor.verts.new(p2b(x0, y0, 0.0)), bm_floor.verts.new(p2b(x1, y0, 0.0)), bm_floor.verts.new(p2b(x1, y1, 0.0)), bm_floor.verts.new(p2b(x0, y1, 0.0)), bm_floor.verts.new(p2b(x0, y0, 0.4)), bm_floor.verts.new(p2b(x1, y0, 0.4)), bm_floor.verts.new(p2b(x1, y1, 0.4)), bm_floor.verts.new(p2b(x0, y1, 0.4))]
            bm_floor.faces.new((v[4], v[5], v[6], v[7]))
            for a, c, d, e in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm_floor.faces.new((v[a], v[c], v[d], v[e]))
    create_mesh_obj("Soundboard_SprucePlanks", bm_floor, mats["spruce_plank"], col_art)

    # 12 Cuerdas diagonales de bronce/acero + 2 puentes transversales dorados de arpa!
    for si in range(12):
        x_top = 62.0 + si * 23.0
        x_bot = 52.0 + si * 25.0
        b.add_tube_along_points(f"Soundboard_String_{si+1}", [Vector((x_top, 165.0, 0.9)), Vector((x_bot, 535.0, 0.9))], 0.85, mats["brass_bright"] if si < 6 else mats["chrome"], col_art, sides=5)
    b.add_tube_along_points("Soundboard_HarpBridgeUpper", [Vector((52, 336, 1.3)), Vector((336, 364, 1.3))], 2.0, mats["brass_gold"], col_art, sides=6)

    # 2 Rosetones acusticos dorados ornamentados flanqueando la escalera central de Tempo
    for ridx, (rx, ry, rrad) in enumerate([(132.0, 424.0, 21.0), (250.0, 424.0, 21.0)]):
        b.add_cylinder(f"Soundhole_Dark_{ridx+1}", rx, ry, 0.4, 1.0, rrad, mats["ebony_gloss"], col_art, segments=22, physics=False)
        add_ring_flat(f"Soundhole_GoldRim_{ridx+1}", rx, ry, rrad - 3.8, rrad + 1.8, 0.8, 1.75, mats["brass_gold"], col_art, segs=22)
        add_ring_flat(f"Soundhole_InnerRing_{ridx+1}", rx, ry, rrad * 0.42, rrad * 0.56, 0.9, 1.5, mats["copper"], col_art, segs=18)

    # ESCALERA CENTRAL ASCENDENTE DE 7 PELDANOS DE TEMPO (Ref 2!) + columnas laterales de combo!
    tempo_mats = [mats["glow_emerald"], mats["glow_emerald"], mats["glow_cyan"], mats["glow_yellow"], mats["glow_gold"], mats["glow_orange"], mats["glow_red"]]
    for i, tmat in enumerate(tempo_mats):
        ty = 508.0 - i * 24.0
        tw = 32.0 - i * 1.9
        b.add_box(f"TempoLadder_Bezel_{i+1}", CX_PLAY - tw, CX_PLAY + tw, ty - 7.0, ty + 7.0, 0.5, 1.35, mats["ebony_gloss"], col_art, physics=False)
        b.add_box(f"TempoLadder_Glow_{i+1}", CX_PLAY - tw + 3.0, CX_PLAY + tw - 3.0, ty - 4.6, ty + 4.6, 0.8, 1.95, tmat, col_art, physics=False)
    for side_s, sx in [("L", 142.0), ("R", 240.0)]:
        add_shot_insert_trail(b, f"TempleSideLED_{side_s}", [(sx, 496.0), (sx, 476.0), (sx, 456.0)], 4.6, [mats["glow_emerald"], mats["glow_gold"], mats["glow_red"]], mats["ebony_gloss"], col_art, style="circle")

    # ARCO CURVO DE 11 TECLAS DE PIANO SOBRE LOS FLIPPERS (Ref 2!) + tira de fieltro carmesi
    arc_cx, arc_cy = CX_PLAY, 624.0
    for i in range(11):
        ang = math.radians(206.0 + 128.0 * i / 10.0)
        kx, ky = arc_cx + math.cos(ang) * 96.0, arc_cy + math.sin(ang) * 84.0
        is_black = (i % 2 == 1)
        add_oriented_box(b, f"KeyArch_Key_{i+1}", kx, ky, 13.5, 24.0 if not is_black else 17.0, 0.5, 1.75, ang + math.pi * 0.5, mats["ebony_gloss"] if is_black else mats["ivory_key"], col_art, bevel=0.2)
        b.add_cylinder(f"KeyArch_LED_{i+1}", kx, ky, 1.5, 2.25, 3.6, mats["glow_gold"] if is_black else mats["glow_emerald"], col_art, segments=12, physics=False)
    b.add_tube_along_points("KeyArch_RedFeltTrim", [Vector((arc_cx + math.cos(math.radians(202 + 136 * k / 18)) * 110, arc_cy + math.sin(math.radians(202 + 136 * k / 18)) * 96, 1.45)) for k in range(19)], 1.8, mats["felt_crimson"], col_art, sides=6)

    # Constelaciones de flechas de tiro hacia las 4 rampas y el Gong!
    add_shot_insert_trail(b, "Trail_R1", [(96.0, 360.0), (92.0, 338.0), (88.0, 318.0)], 7.2, [mats["glow_emerald"], mats["glow_gold"], mats["glow_emerald"]], mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R2", [(168.0, 342.0), (164.0, 320.0), (160.0, 302.0)], 7.4, [mats["glow_red"], mats["glow_gold"], mats["glow_yellow"]], mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R3", [(226.0, 342.0), (230.0, 320.0), (234.0, 304.0)], 7.4, [mats["glow_gold"], mats["glow_orange"], mats["glow_yellow"]], mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R4", [(278.0, 412.0), (284.0, 390.0), (290.0, 370.0)], 7.2, [mats["glow_orange"], mats["glow_yellow"], mats["glow_emerald"]], mats["ebony_gloss"], col_art, style="arrow")
    add_tall_triangle_insert("ShotArrow_Gong", 96.0, 412.0, 22.0, 8.2, math.radians(-172), mats["glow_gold"], mats["ebony_gloss"], col_art)
    add_tall_triangle_insert("ShotArrow_RightBank", 296.0, 456.0, 22.0, 8.2, math.radians(-20), mats["glow_emerald"], mats["ebony_gloss"], col_art)

    add_ring_flat("Encore_OuterRing", CX_PLAY, 686.0, 12.0, 16.5, 0.35, 1.4, mats["brass_gold"], col_art, segs=24)
    b.add_cylinder("Encore_CoreGlow", CX_PLAY, 686.0, 0.4, 1.65, 12.0, mats["glow_emerald"], col_art, segments=22, physics=False)


def build_monuments_hammers_gong_and_targets(b, mats, col_walls, col_mechs):
    # === 1) GRAN METRONOMO PIRAMIDAL MONUMENTAL SUP-DER (Ref 2!) (Z=32..118) ===
    mcx, mcy = 304.0, 78.0
    b.add_box("Metronome_Pedestal", mcx - 36.0, mcx + 36.0, mcy - 30.0, mcy + 34.0, 32.0, 45.0, mats["ebony_gloss"], col_mechs, bevel=1.0, physics=False)
    b.add_box("Metronome_PedestalTrim", mcx - 38.0, mcx + 38.0, mcy - 32.0, mcy + 36.0, 44.0, 48.0, mats["brass_gold"], col_mechs, bevel=0.5, physics=False)
    bm = bmesh.new()
    bot_pts = [(mcx - 30, mcy - 22), (mcx + 30, mcy - 22), (mcx + 30, mcy + 26), (mcx - 30, mcy + 26)]
    top_pts = [(mcx - 14, mcy - 10), (mcx + 14, mcy - 10), (mcx + 14, mcy + 12), (mcx - 14, mcy + 12)]
    vb, vt = [bm.verts.new(p2b(x, y, 48.0)) for (x, y) in bot_pts], [bm.verts.new(p2b(x, y, 108.0)) for (x, y) in top_pts]
    bm.faces.new(vb[::-1])
    bm.faces.new(vt)
    for i in range(4):
        bm.faces.new((vb[i], vb[(i + 1) % 4], vt[(i + 1) % 4], vt[i]))
    create_mesh_obj("Metronome_PyramidBody", bm, mats["mahogany"], col_mechs, smooth=False)
    b.add_box("Metronome_ScalePlate", mcx - 12.5, mcx + 12.5, mcy + 14.0, mcy + 22.0, 52.0, 98.0, mats["ivory_cream"], col_mechs, bevel=0.3, physics=False)
    for tz in range(58, 96, 7):
        b.add_box(f"Metronome_ScaleTick_{tz}", mcx - 9.5, mcx + 9.5, mcy + 21.5, mcy + 23.2, tz, tz + 1.8, mats["ebony_gloss"], col_mechs, physics=False)
    b.add_tube_along_points("Metronome_PendulumRod", [Vector((mcx, mcy + 24.5, 50.0)), Vector((mcx - 19.0, mcy + 24.5, 102.0))], 1.9, mats["brass_bright"], col_mechs, sides=8)
    b.add_box("Metronome_PendulumWeight", mcx - 20.0, mcx - 6.0, mcy + 22.0, mcy + 28.0, 76.0, 86.0, mats["glow_gold"], col_mechs, bevel=0.6, physics=False)
    b.add_cone_frustum("Metronome_TopBell", mcx, mcy, 108.0, 118.0, 15.0, 6.0, mats["brass_bright"], col_mechs, segments=18, physics=False)
    b.add_sphere("Metronome_TopFinial", mcx, mcy, 120.0, 5.2, mats["glow_yellow"], col_mechs, segments=12, rings=8, physics=False)

    # === 2) BALCON DEL DIAPASON GIGANTE SUP-IZQ (Z=42..100) + PASARELA CLAVIJERO + MANIFOLD ===
    balc_pts = [(36.0, 88.0), (66.0, 68.0), (108.0, 80.0), (112.0, 128.0), (86.0, 148.0), (40.0, 136.0)]
    b.add_extruded_polygon("TuningFork_BalconyDeck", balc_pts, 40.0, 44.5, mats["felt_emerald"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("TuningFork_BalconyRail", [Vector((x, y, 48.0)) for (x, y) in balc_pts] + [Vector((balc_pts[0][0], balc_pts[0][1], 48.0))], 1.3, mats["brass_gold"], col_mechs, sides=6)
    fx, fy = 74.0, 110.0
    b.add_cylinder("TuningFork_Pedestal", fx, fy, 44.5, 54.0, 14.0, mats["ebony_gloss"], col_mechs, segments=18, physics=False)
    add_ring_flat("TuningFork_GlowHalo", fx, fy, 12.0, 16.5, 52.0, 55.0, mats["glow_emerald"], col_mechs, segs=18)
    b.add_cylinder("TuningFork_Stem", fx, fy, 54.0, 70.0, 3.2, mats["brass_gold"], col_mechs, segments=12, physics=False)
    b.add_tube_along_points("TuningFork_Prongs", [Vector((fx - 12, fy, 100)), Vector((fx - 12, fy, 76)), Vector((fx, fy, 70)), Vector((fx + 12, fy, 76)), Vector((fx + 12, fy, 100))], 3.0, mats["brass_bright"], col_mechs, sides=8)

    # Pasarela alta del Clavijero (Z=64 frente al clavijero) + Manifold derecho + Lira flotante sobre el puente!
    b.add_box("PinblockLoft_Deck", 164.0, 266.0, 52.0, 76.0, 61.0, 65.5, mats["mahogany"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("PinblockLoft_Rail", [Vector((164, 76, 71)), Vector((266, 76, 71))], 1.3, mats["brass_bright"], col_mechs, sides=6)
    add_manifold_hub(b, "LuthierRight_Manifold", 336.0, 148.0, 54.0, mats["ebony_gloss"], mats["brass_gold"], mats["glow_emerald"], mats["glow_gold"], col_mechs, angle_deg=-8.0)
    # Lira / Nota dorada 3D suspendida sobre el cruce diagonal (guino al biplano sobre la rampa de Ref 2!)
    add_music_note_3d(b, "SkyBridge_FloatingLyre", 180.0, 214.0, 68.0, 1.85, math.radians(-18), mats["glow_yellow"], col_mechs, double_beam=True)

    # === 3) 3 POP BUMPERS MARTILLO DE FIELTRO + DISCO GONG DE RESONANCIA IZQ (Ref 2!) ===
    for bname, bx, by, gmat, cmat in [("Bumper_HammerTreble", 156.0, 122.0, mats["glow_emerald"], mats["bumper_cap_felt"]), ("Bumper_HammerAlto", 226.0, 116.0, mats["glow_gold"], mats["bumper_cap_brass"]), ("Bumper_HammerBass", 190.0, 182.0, mats["glow_red"], mats["bumper_cap_felt"])]:
        b.build_pop_bumper(bname, bx, by, mats["bumper_skirt"], gmat, cmat, mats["brass_bright"], col_mechs, radius=16.0)
        add_ring_flat(f"{bname}_FeltRing", bx, by, 10.0, 14.0, 24.4, 25.8, mats["felt_crimson"], col_mechs, segs=18)

    # Arena Gong en centro-izquierda (70, 412, r=14.8 -> 31.7 px libres al muro izq!) rodeada de 5 LEDs armonicos!
    gx, gy = 70.0, 412.0
    b.build_pop_bumper("Bumper_ResonatorGong", gx, gy, mats["brass_gold"], mats["glow_gold"], mats["bumper_cap_brass"], mats["chrome"], col_mechs, radius=14.8)
    add_ring_flat("ResonatorGong_TargetRing", gx, gy, 8.0, 12.5, 24.6, 26.2, mats["felt_crimson"], col_mechs, segs=20)
    for gi in range(5):
        ga = math.radians(-62.0 + gi * 31.0)
        add_circle_insert(b, f"GongDial_LED_{gi+1}", gx + math.cos(ga) * 24.5, gy + math.sin(ga) * 24.5, 3.8, mats["glow_emerald"] if gi % 2 == 0 else mats["glow_gold"], mats["ebony_gloss"], col_mechs)

    # === 4) BANCO ESCULPIDO DE 10 MARTILLOS DE FIELTRO ROJO (mecanismo de piano visible bajo las rampas!) ===
    for hi in range(10):
        hx, hy = 132.0 + hi * 14.5, 316.0 - hi * 3.5
        b.add_box(f"PianoAction_Shank_{hi+1}", hx - 1.4, hx + 1.4, hy - 10.0, hy + 8.0, 0.8, 3.2, mats["spruce_light"], col_mechs, physics=False)
        b.add_box(f"PianoAction_HammerFelt_{hi+1}", hx - 4.2, hx + 4.2, hy - 14.0, hy - 7.0, 1.0, 5.4, mats["ivory_cream"], col_mechs, bevel=0.3, physics=False)
        b.add_box(f"PianoAction_HammerCore_{hi+1}", hx - 2.6, hx + 2.6, hy - 12.5, hy - 8.5, 5.0, 6.4, mats["felt_red"], col_mechs, physics=False)

    # === 5) BANCOS LATERALES FLUSH CON ESCUDOS LUTIER + FLASHERS (cero bolsas!) ===
    left_bank = [(23.5, 224.0), (38.0, 248.0), (38.0, 326.0), (23.5, 348.0)]
    b.add_extruded_polygon("LeftDamperBank_Case", left_bank, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "LeftDamperBank_Shield", left_bank, 21.2, mats["felt_emerald"], mats["brass_gold"], mats["chrome"], col_mechs, post_indices=[1, 2], dome_xy=(30.0, 286.0), dome_mat=mats["glow_gold"])
    for tname, ty, bmat, gmat in [("Hazard_L1", 258.0, mats["ivory_key"], mats["glow_emerald"]), ("Hazard_L2", 286.0, mats["felt_crimson"], mats["glow_gold"]), ("Hazard_L3", 314.0, mats["ivory_key"], mats["glow_emerald"])]:
        b.build_target_box(tname, 40.5, ty, 7.0, 17.5, 0.0, bmat, gmat, col_mechs, h=19.0)

    right_bank = [(359.0, 404.0), (359.0, 498.0), (332.0, 482.0), (326.0, 420.0)]
    b.add_extruded_polygon("RightDamperBank_Case", right_bank, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.6, physics=True)
    add_plastic_shield(b, "RightDamperBank_Shield", [(357.5, 408.0), (357.5, 494.0), (334.0, 479.0), (328.0, 422.0)], 21.2, mats["felt_emerald"], mats["brass_gold"], mats["chrome"], col_mechs, accent_mat=mats["felt_crimson"], post_indices=[2, 3], dome_xy=(346.0, 452.0), dome_mat=mats["glow_emerald"])
    for tname, tx, ty, bmat, gmat in [("Hazard_R1", 324.0, 430.0, mats["ivory_key"], mats["glow_gold"]), ("Hazard_R2", 326.5, 452.0, mats["felt_crimson"], mats["glow_emerald"]), ("Hazard_R3", 329.0, 474.0, mats["ivory_key"], mats["glow_gold"])]:
        b.build_target_box(tname, tx, ty, 7.5, 15.5, math.radians(6.0), bmat, gmat, col_mechs, h=19.0)

    # 2 Hombros adicionales flush + Chest_Center_1..2 + flashers
    right_up = [(359.0, 224.0), (359.0, 318.0), (344.0, 306.0), (346.0, 240.0)]
    b.add_extruded_polygon("RightUpper_BridgeBlock", right_up, 0.0, 22.0, mats["ebony_gloss"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "RightUpper_Shield", right_up, 22.2, mats["felt_crimson"], mats["brass_gold"], mats["chrome"], col_mechs, post_indices=[2, 3], dome_xy=(352.0, 272.0), dome_mat=mats["glow_yellow"])
    b.build_target_box("Chest_Center_1", 342.0, 274.0, 7.0, 18.0, math.radians(5.0), mats["brass_gold"], mats["glow_yellow"], col_mechs, h=19.5)

    left_low = [(23.5, 456.0), (40.0, 474.0), (40.0, 504.0), (23.5, 520.0)]
    b.add_extruded_polygon("LeftLower_SoundBlock", left_low, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "LeftLower_Shield", left_low, 21.2, mats["felt_crimson"], mats["brass_gold"], mats["chrome"], col_mechs, post_indices=[1, 2], dome_xy=(31.0, 488.0), dome_mat=mats["glow_gold"])
    b.build_target_box("Chest_Center_2", 42.5, 488.0, 7.0, 17.0, 0.0, mats["brass_gold"], mats["glow_emerald"], col_mechs, h=19.5)

    # 2 Spinners + Scoop de Resonancia
    b.add_mechanical_spinner("Spinner_HammerRail", 124.0, 246.0, 22.0, 22.0, math.radians(6.0), mats["brass_gold"], mats["felt_red"], col_mechs)
    b.add_mechanical_spinner("Spinner_TempoFeed", 198.0, 246.0, 22.0, 22.0, math.radians(-4.0), mats["brass_gold"], mats["felt_green"], col_mechs)
    b.add_cone_frustum("Kickout_OuterRing", 124.0, 214.0, 0.4, 3.0, 14.0, 11.8, mats["brass_gold"], col_mechs, segments=22, physics=True)
    b.add_cylinder("Kickout_Hole", 124.0, 214.0, -8.0, 2.0, 10.2, mats["drain"], col_mechs, segments=20, physics=False)
    add_ring_flat("SoundholeScoop_GlowRing", 124.0, 214.0, 10.4, 13.4, 2.4, 3.8, mats["glow_emerald"], col_mechs, segs=22)


def build_4_ramps_corkscrew_and_triple_stack(b, mats, col_ramps, col_rails):
    # === 1) R1: RAMPA ESPIRAL DEL DIAPASON -> CORKSCREW HELICOIDAL 3D (1.25 VUELTAS!) -> INLANE IZQ ===
    r1_ramp = [(86.0, 304.0, 2.0), (80.0, 232.0, 26.0), (76.0, 166.0, 44.0), (74.0, 110.0, 54.0)]
    build_pro_ramp(
        b, "R1_CorkscrewTuningRamp", r1_ramp, mats["felt_emerald"], mats["ebony_gloss"], mats["brass_bright"], mats["glow_emerald"],
        col_ramps, half_width=11.8, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
        style="slats", slat_mat=mats["spruce_light"],
    )
    # Espiral helicoidal 3D real (corkscrew) alrededor de (54, 178) descendiendo de Z=53 a Z=30, luego al inlane izq!
    helix_pts = make_helix_points(54.0, 178.0, 21.0, 53.0, 32.0, start_deg=-75.0, turns=1.15, steps=12)
    r1_wire = [(64.0, 118.0, 53.5)] + helix_pts + [(36.0, 286.0, 28.0), (34.0, 408.0, 22.0), (44.0, 482.0, 16.5), (75.0, 536.0, 11.0)]
    build_pro_wireform(b, "R1_HelixCorkscrewWire", r1_wire, mats["brass_gold"], mats["brass_bright"], mats["copper"], col_rails, samples=6, hoop_step=7, stanchion_indices=[16, 36])

    # === 2) R2: RAMPA PUENTE DE MARTILLOS (Centro-Izq) -> METRONOMO (290,98) -> PUENTE DIAGONAL CRUZADO ===
    r2_ramp = [(160.0, 286.0, 2.0), (186.0, 218.0, 26.0), (226.0, 160.0, 46.0), (266.0, 118.0, 58.0), (290.0, 98.0, 60.0)]
    build_pro_ramp(
        b, "R2_DiagonalHarpBridgeRamp", r2_ramp, mats["felt_crimson"], mats["mahogany"], mats["brass_gold"], mats["glow_gold"],
        col_ramps, half_width=11.8, wall_h=10.5, pillar_indices=[16, 26], pillar_mat=mats["brass_gold"],
        style="slats", slat_mat=mats["ivory_cream"],
    )
    r2_wire = [(282.0, 106.0, 60.0), (246.0, 166.0, 56.0), (190.0, 218.0, 52.0), (126.0, 256.0, 46.0), (70.0, 296.0, 41.0), (50.0, 360.0, 35.0), (50.0, 440.0, 27.0), (75.0, 512.0, 17.5)]
    build_pro_wireform(b, "R2_HighCrossHarpWire", r2_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[20, 42])

    # === 3) R3: RAMPA PASARELA DEL CLAVIJERO (Centro-Der) -> PUENTE ALTO (212,66) -> WIREFORM MEDIO DER ===
    r3_ramp = [(234.0, 288.0, 2.0), (254.0, 220.0, 27.0), (268.0, 148.0, 48.0), (256.0, 82.0, 62.0), (212.0, 66.0, 66.0)]
    build_pro_ramp(
        b, "R3_PinblockSkyRamp", r3_ramp, mats["spruce_light"], mats["ebony_gloss"], mats["brass_bright"], mats["glow_yellow"],
        col_ramps, half_width=11.5, wall_h=10.5, pillar_indices=[14, 24], pillar_mat=mats["brass_gold"],
        style="strings", string_mat=mats["brass_gold"],
    )
    r3_wire = [(222.0, 66.0, 66.0), (288.0, 72.0, 64.0), (336.0, 134.0, 60.0), (344.0, 226.0, 50.0), (344.0, 344.0, 38.0), (342.0, 452.0, 26.0), (320.0, 496.0, 20.0), (307.0, 514.0, 17.5)]
    build_pro_wireform(b, "R3_RightMidBrassWire", r3_wire, mats["brass_gold"], mats["brass_bright"], mats["copper"], col_rails, stanchion_indices=[18, 36])

    # === 4) R4: RAMPA-TECLADO LUTIER DERECHA -> TRIPLE CASCADA DERECHA (W4 + W3 + W5 estilo Ref 2!) ===
    r4_ramp = [(294.0, 348.0, 2.0), (308.0, 276.0, 26.0), (324.0, 206.0, 44.0), (338.0, 146.0, 54.0)]
    build_pro_ramp(
        b, "R4_SoundboardKeyboardRamp", r4_ramp, mats["ebony_gloss"], mats["mahogany"], mats["brass_gold"], mats["glow_orange"],
        col_ramps, half_width=12.5, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
        style="keyboard", key_white_mat=mats["ivory_key"], key_black_mat=mats["ebony_gloss"],
    )
    r4_wire = [(346.0, 152.0, 54.0), (355.0, 224.0, 46.0), (356.0, 326.0, 36.0), (354.0, 424.0, 26.0), (344.0, 478.0, 19.0), (322.0, 510.0, 14.0), (307.0, 536.0, 11.0)]
    build_pro_wireform(b, "R4_RightOuterChromeWire", r4_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[14, 30])

    # 5o wireform inferior paralelo (triple pila derecha!)
    vuk_pts = [(124.0, 214.0, 2.0), (124.0, 160.0, -10.0), (294.0, 116.0, 48.0), (336.0, 222.0, 32.0), (338.0, 356.0, 24.0), (334.0, 458.0, 18.5), (307.0, 502.0, 15.0)]
    b.record_curve("R5_ResonanceVUK_ToRightInlane", vuk_pts)
    build_pro_wireform(b, "R5_RightSubStackVisual", vuk_pts[3:], mats["copper"], mats["brass_gold"], mats["bronze_dark"], col_rails, samples=7, hoop_step=8, record=False)

    b.add_sphere("Pinball_BridgeHammer", 242.0, 142.0, 55.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_HelixDrop", 54.0, 199.0, 42.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_RightKeys", 316.0, 238.0, 39.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_06_piano_v3_mecanico.py", niveles={"pasarela_clavijero": 66.0, "puente_martillos": 60.0, "rampa_teclado": 54.0, "espiral_diapason": 54.0, "metronomo": 118.0})

    col_base = get_or_create_collection("01_Gabinete_Lutier")
    col_back = get_or_create_collection("02_Clavijero_y_Carriles")
    col_art = get_or_create_collection("03_TablaArmonica_y_ArcoTeclado")
    col_walls = get_or_create_collection("04_Paredes_y_Carril")
    col_mechs = get_or_create_collection("05_Metronomo_Martillos_y_Gong")
    col_ramps = get_or_create_collection("06_4_Rampas_Lutier")
    col_rails = get_or_create_collection("07_Corkscrew_y_TriplePila")
    col_play = get_or_create_collection("08_Flippers_y_Bolas")
    col_studio = get_or_create_collection("09_Camara_y_Luces")

    build_cabinet_and_apron(b, mats, col_base)
    build_pinblock_backdrop(b, mats, col_back)
    build_soundboard_playfield_art_dense(b, mats, col_art)
    theme_lower = {
        "wall": mats["ebony_gloss"], "rail_l": mats["brass_gold"], "rail_r": mats["brass_gold"],
        "divider": mats["mahogany"], "skill_led": mats["glow_emerald"], "chrome": mats["chrome"],
        "plunger_plate": mats["copper"], "plunger_knob": mats["plunger_knob"], "spring": mats["brass_bright"],
        "out_led": mats["glow_red"], "in_led": mats["glow_emerald"], "bezel": mats["ebony_gloss"],
        "sling_body": mats["felt_emerald"], "sling_plate": mats["felt_emerald"], "sling_accent": mats["felt_crimson"],
        "sling_dome": mats["glow_emerald"], "flipper_rubber": mats["flipper_rubber"], "flipper_body": mats["flipper_body"],
        "center_post": mats["felt_green"],
    }
    build_standard_lower_playfield(b, theme_lower, col_walls, col_play)
    build_monuments_hammers_gong_and_targets(b, mats, col_walls, col_mechs)
    build_4_ramps_corkscrew_and_triple_stack(b, mats, col_ramps, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#fff0d4", fill_hex="#ffe2b8", rim_hex="#c8ffd4")

    bundle = b.export_map_bundle(SCRIPT_DIR, "mapa_06_piano_v3_mecanico")
    with open(bundle["json"], "r", encoding="utf-8") as f:
        datos = json.load(f)
    datos["zonas_interactivas"] = [
        {"id": "metronome_pendulum_tempo", "tipo": "pendulum_monument", "centro": {"x": 304.0, "y": 78.0, "z": 78.0}, "curva": "R2_DiagonalHarpBridgeRamp", "mallas_animables": ["Metronome_PendulumRod", "Metronome_PendulumWeight", "Metronome_TopBell"], "descripcion": "Pendulo del Gran Metronomo: acelera con cada rampa hasta PRESTO Multiball."},
        {"id": "corkscrew_tuning_helix", "tipo": "corkscrew_spiral", "curva": "R1_CorkscrewTuningRamp", "curva_salida": "R1_HelixCorkscrewWire", "mallas_animables": ["TuningFork_GlowHalo", "TuningFork_Prongs"], "descripcion": "Espiral helicoidal 3D alrededor del diapason gigante: multiplica armonicos."},
        {"id": "pinblock_skybridge", "tipo": "skybridge_bonus", "curva": "R3_PinblockSkyRamp", "curva_salida": "R3_RightMidBrassWire", "mallas_animables": ["Pinblock_RedFeltStrip"], "descripcion": "Pasarela alta frente al clavijero de 16 clavijas -> triple cascada derecha."},
        {"id": "brass_resonator_gong", "tipo": "bash_gong", "centro": {"x": 70.0, "y": 412.0, "r": 14.8}, "mallas_animables": ["Bumper_ResonatorGong_GlowRing", "Bumper_ResonatorGong_CapBase"], "descripcion": "Gong acustico izquierdo rodeado de 5 LEDs armonicos."},
    ]
    with open(bundle["json"], "w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print(f"ZONAS_INTERACTIVAS [v3_mecanico Pro]: {len(datos['zonas_interactivas'])} zonas")


if __name__ == "__main__":
    main()
