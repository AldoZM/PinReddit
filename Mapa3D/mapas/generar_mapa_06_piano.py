"""
Mapa 06 — OPCION 1 PRO: GRAN SALA SINFONICA / GRAN PIANO DE CONCIERTO (PinReddit)
Version Pro de alta densidad (~950+ mallas, 4 rampas curvas completas + 5 wireforms apilados
+ 2 plataformas/balcones de 2o nivel + plasticos ilustrados sobre postes + 8 domos flasher):

  - Respaldo monumental: Organo catedralicio de 21 tubos + balcon superior elevado del coro +
    telones laterales de terciopelo carmesi con cordones dorados y 4 candelabros laterales.
  - 4 Rampas Completas Jugables (todas alcanzables y emparejadas 1:1 en mesaAGY.js) + 5 Wireforms:
      * R1_TrebleSpiralRamp (izq): envuelve Balcon Mezzanine del Conservatorio (Z=50) con Domo
        Gramofono Dorado y mini atril -> Wireform Espiral Izquierdo (W1) -> Inlane Izq.
      * R2_GrandHarpCenterRamp (centro-izq): rampa carmesi con cuerdas doradas cruzando bajo la
        tapa abierta del Gran Piano Monumental sup-der (Z=62) -> Wireform Diagonal Cruzado (W2)
        apilado sobre W1 -> Inlane Izq.
      * R3_OrganLoftArchRamp (centro-der): sube detras de los 3 bumpers hacia el Puente Aereo
        Horizontal del Coro frente al Organo (Z=66) -> Wireform Interno Derecho (W3) -> Inlane Der.
      * R4_KeyboardFlankRamp (flanco der): gran rampa-teclado de piano 3D (2 octavas completas de
        teclas marfil/ebano con arco marquesina de focos) -> Wireform Exterior Derecho (W4) +
        riel inferior W5 (triple cascada derecha!) -> Inlane Der.
  - Hardware Pro sin espacios vacios: escudos de plastico multicapa sobre postes cromados en
    flancos, esquinas, slingshots y bolsillo de bumpers; 8 domos flasher rubi/oro/cian; 2 spinners
    mecanicos; scoop de resonancia; 4 blancos de teclas izq + 3 pedales der + 2 blancos superiores
    flush; silueta de Gran Piano incrustada + constelaciones de inserts de tiro en los 4 carriles +
    arco de 8 notas + abanico crescendo 2X-5X + delantal con 3 pedales, partitura y teclado!

Exporta mapa_06_piano.* y mapa_06_piano_v1_sinfonico.* (.fbx, .blend, .glb, _fisica.json).
"""

import json
import math
import os
import shutil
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
    add_plastic_shield, add_manifold_hub, build_piano_keyboard_strip, build_pro_ramp,
    build_pro_wireform, build_standard_lower_playfield,
)


def build_materials():
    return {
        "stage_void": make_mat("P_StageVoid", E32["void"], metallic=0.08, roughness=0.46),
        "stage_navy": make_mat("P_StageNavy", E32["navy"], metallic=0.08, roughness=0.40),
        "stage_slate": make_mat("P_StageSlate", E32["slate"], metallic=0.12, roughness=0.38),
        "stage_cobalt": make_mat("P_StageCobalt", E32["cobalt"], metallic=0.10, roughness=0.36),
        "lane_floor": make_mat("P_LaneFloor", "#100e1c", metallic=0.10, roughness=0.40),
        "drain": make_mat("P_Drain", "#080710", metallic=0.08, roughness=0.70),

        "ebony_gloss": make_mat("P_EbonyGloss", E32["void"], metallic=0.18, roughness=0.22),
        "cabinet_ebony": make_mat("P_CabinetEbony", E32["void"], metallic=0.14, roughness=0.44),
        "cabinet_plum": make_mat("P_CabinetPlum", E32["plum"], metallic=0.14, roughness=0.40),
        "mahogany": make_mat("P_Mahogany", E32["mahogany"], metallic=0.08, roughness=0.34),
        "walnut": make_mat("P_Walnut", E32["wood"], metallic=0.06, roughness=0.42),
        "velvet_crimson": make_mat("P_VelvetCrimson", E32["crimson"], metallic=0.04, roughness=0.50, emission_hex=E32["crimson"], emission_strength=0.34),
        "velvet_red": make_mat("P_VelvetRed", E32["red"], metallic=0.06, roughness=0.44, emission_hex=E32["red"], emission_strength=0.28),
        "royal_purple": make_mat("P_RoyalPurple", E32["purple"], metallic=0.12, roughness=0.34, emission_hex=E32["purple"], emission_strength=0.18),
        "ramp_magenta": make_mat("P_RampMagenta", E32["magenta"], metallic=0.10, roughness=0.34, emission_hex=E32["magenta"], emission_strength=0.22),

        "ivory_key": make_mat("P_IvoryKey", E32["white"], metallic=0.04, roughness=0.20, emission_hex=E32["cream"], emission_strength=0.22),
        "ivory_cream": make_mat("P_IvoryCream", E32["cream"], metallic=0.04, roughness=0.28),

        "brass_gold": make_mat("P_BrassGold", E32["amber"], metallic=0.58, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.20),
        "brass_bright": make_mat("P_BrassBright", E32["yellow"], metallic=0.54, roughness=0.18, emission_hex=E32["amber"], emission_strength=0.30),
        "bronze": make_mat("P_Bronze", E32["terracotta"], metallic=0.52, roughness=0.28),
        "dark_iron": make_mat("P_DarkIron", E32["navy"], metallic=0.55, roughness=0.36),
        "steel": make_mat("P_BrushedSteel", E32["chrome"], metallic=0.50, roughness=0.22),
        "chrome": make_mat("P_Chrome", E32["white"], metallic=0.60, roughness=0.12),

        "flipper_body": make_mat("P_FlipperIvory", E32["white"], metallic=0.05, roughness=0.18, emission_hex=E32["white"], emission_strength=0.22),
        "flipper_rubber": make_mat("P_FlipperEbonyRubber", E32["void"], metallic=0.04, roughness=0.58),
        "plunger_knob": make_mat("P_PlungerBrass", E32["amber"], metallic=0.58, roughness=0.18),

        "glow_gold": make_mat("P_GlowGold", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.92),
        "glow_yellow": make_mat("P_GlowYellow", E32["amber"], metallic=0.05, roughness=0.20, emission_hex=E32["yellow"], emission_strength=0.94),
        "glow_orange": make_mat("P_GlowOrange", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["orange"], emission_strength=0.94),
        "glow_red": make_mat("P_GlowRed", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["red"], emission_strength=0.92),
        "glow_pink": make_mat("P_GlowPink", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["hotpink"], emission_strength=0.92),
        "glow_cyan": make_mat("P_GlowCyan", E32["blue"], metallic=0.05, roughness=0.20, emission_hex=E32["cyan"], emission_strength=0.96),
        "glow_blue": make_mat("P_GlowBlue", E32["cobalt"], metallic=0.05, roughness=0.22, emission_hex=E32["blue"], emission_strength=0.94),
        "glow_green": make_mat("P_GlowGreen", E32["emerald"], metallic=0.05, roughness=0.20, emission_hex=E32["green"], emission_strength=0.96),
        "glow_white": make_mat("P_GlowWhite", E32["chrome"], metallic=0.04, roughness=0.18, emission_hex=E32["white"], emission_strength=0.96),

        "bumper_skirt": make_mat("P_BumperSkirt", E32["white"], metallic=0.08, roughness=0.26),
        "bumper_cap_gold": make_mat("P_BumperCapGold", E32["amber"], metallic=0.45, roughness=0.22, emission_hex=E32["amber"], emission_strength=0.30),
        "bumper_cap_red": make_mat("P_BumperCapCrimson", E32["crimson"], metallic=0.18, roughness=0.26, emission_hex=E32["red"], emission_strength=0.24),
    }


def build_cabinet_and_apron(b, mats, col_base):
    b.add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, mats["stage_navy"], col_base, physics=False)
    b.add_box("LaunchLane_Floor", 364, 397, 80, 725, -0.2, 0.5, mats["lane_floor"], col_base, physics=False)
    b.add_box("Drain_Pit", 20, 362, 695, 760, -2.5, 0.3, mats["drain"], col_base, physics=False)

    b.add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 48, mats["cabinet_ebony"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 48, mats["cabinet_ebony"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 68, mats["cabinet_ebony"], col_base, bevel=1.6, physics=False)
    b.add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, mats["cabinet_ebony"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, mats["cabinet_plum"], col_base, physics=False)
    b.add_box("Cabinet_MahoganyTrim_L", -7, -5, -18, 772, 16, 38, mats["mahogany"], col_base, physics=False)
    b.add_box("Cabinet_MahoganyTrim_R", 423, 425, -18, 772, 16, 38, mats["mahogany"], col_base, physics=False)

    b.add_box("Cabinet_SideRail_L", -3, 15, -18, 772, 48, 52, mats["cabinet_plum"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_SideRail_R", 403, 421, -18, 772, 48, 52, mats["cabinet_plum"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_LockdownBar", -8, 426, 764, 792, 22, 35, mats["ebony_gloss"], col_base, bevel=2.2, physics=False)
    b.add_box("Cabinet_LockdownTrim", 6, 412, 768, 788, 34.5, 36.2, mats["brass_gold"], col_base, bevel=0.4, physics=False)

    b.add_cylinder("Lockdown_ActionBezel", 209.0, 778.0, 35.5, 38.5, 11.6, mats["brass_gold"], col_base, segments=22, physics=False)
    b.add_cylinder("Lockdown_ActionRing", 209.0, 778.0, 37.5, 40.5, 9.0, mats["glow_gold"], col_base, segments=22, physics=False)
    b.add_sphere("Lockdown_ActionDome", 209.0, 778.0, 39.0, 7.2, mats["glow_yellow"], col_base, segments=18, rings=10, physics=False)

    for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
        bm_b = bmesh.new()
        rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        bmesh.ops.create_cone(bm_b, cap_ends=True, segments=16, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S, matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, mats["brass_gold"], col_base, smooth=True)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(bm_k, cap_ends=True, segments=16, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S, matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, mats["ivory_key"], col_base, smooth=True)

    # 4 Candelabros dorados montados sobre los muros laterales interiores (Z=38..54 -> decoracion sin estorbar!)
    for cy in (200.0, 490.0):
        for tag, cx in [("L", 16.0), ("R", 402.0)]:
            b.add_cylinder(f"WallSconce_Base_{tag}_{int(cy)}", cx, cy, 37.5, 44.0, 3.6, mats["brass_gold"], col_base, segments=12, physics=False)
            b.add_sphere(f"WallSconce_Bulb_{tag}_{int(cy)}", cx, cy, 46.5, 4.2, mats["glow_yellow"], col_base, segments=12, rings=8, physics=False)

    # Arco superior + enjutas
    arch_pts, inner_steel_pts = [], []
    segs = 38
    acx, acy, arx, ary = 209.0, 128.0, 189.0, 122.0
    for i in range(segs + 1):
        ang = math.pi + (math.pi * i / segs)
        arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
        inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 4.5), acy + math.sin(ang) * (ary - 4.5), 11.0)))
    b.add_polyline_wall("UpperArch_Wall", arch_pts, 0, 36, 7.5, mats["mahogany"], col_base, physics=True)
    b.add_polyline_wall("UpperArch_TopRail", arch_pts, 36, 39.4, 4.4, mats["brass_gold"], col_base, physics=False)
    b.add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.6, mats["chrome"], col_base, sides=8)

    sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 128)]
    b.add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 30, mats["cabinet_ebony"], col_base, physics=False)
    sp_r = [(209, -8), (400, -8), (400, 128)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
    b.add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 30, mats["cabinet_ebony"], col_base, physics=False)

    # Delantal sinfonico con 3 pedales de laton, partitura y teclado
    apron_l = [(20, 646), (146, 718), (146, 758), (20, 758)]
    apron_r = [(362, 646), (362, 758), (236, 758), (236, 718)]
    b.add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 23, mats["ebony_gloss"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 23, mats["ebony_gloss"], col_base, bevel=0.8, physics=True)
    apron_bridge = [(142, 716), (191, 738), (240, 716), (240, 758), (142, 758)]
    b.add_extruded_polygon("Apron_CenterBridge", apron_bridge, 18.5, 23.0, mats["mahogany"], col_base, physics=False)

    apron_outline = [
        Vector((24, 650, 24.0)), Vector((191, 738, 24.0)), Vector((358, 650, 24.0)),
        Vector((358, 754, 24.0)), Vector((24, 754, 24.0)), Vector((24, 650, 24.0)),
    ]
    b.add_tube_along_points("Apron_GoldBorder", apron_outline, 1.9, mats["brass_gold"], col_base, sides=6)
    b.add_tube_along_points("Apron_IvoryV", [Vector((28, 656, 24.3)), Vector((191, 734, 24.3)), Vector((354, 656, 24.3))], 1.0, mats["ivory_cream"], col_base, sides=6)

    b.add_box("Apron_ScoreFrame", 32, 128, 708, 748, 22.8, 24.5, mats["brass_gold"], col_base, physics=False)
    b.add_box("Apron_ScorePaper", 35, 125, 711, 745, 23.2, 25.0, mats["ivory_cream"], col_base, physics=False)
    for ly in (717, 722, 727, 732, 737):
        b.add_box(f"Apron_StaffLine_{ly}", 40, 120, ly, ly + 1.2, 24.8, 25.5, mats["ebony_gloss"], col_base, physics=False)
    for nx, ny in [(54, 724), (72, 729), (90, 720), (108, 727)]:
        b.add_cylinder(f"Apron_ScoreNote_{nx}", nx, ny, 25.0, 26.2, 2.3, mats["velvet_crimson"], col_base, segments=10, physics=False)
    b.add_extruded_polygon("Apron_LeftVelvet", [(32, 664), (104, 702), (32, 702)], 22.8, 24.6, mats["velvet_crimson"], col_base, physics=False)

    b.add_box("Apron_PedalLyreBox", 156, 226, 734, 752, 23.0, 24.6, mats["velvet_crimson"], col_base, physics=False)
    for pidx, px in enumerate((171.0, 191.0, 211.0)):
        b.add_box(f"Apron_BrassPedalShaft_{pidx+1}", px - 3.0, px + 3.0, 732, 748, 24.4, 26.4, mats["brass_gold"], col_base, bevel=0.3, physics=False)
        b.add_cylinder(f"Apron_BrassPedalTip_{pidx+1}", px, 748.5, 24.4, 26.8, 4.4, mats["brass_bright"], col_base, segments=14, physics=False)

    b.add_box("Apron_KeyboardFrame", 252, 348, 708, 748, 22.8, 24.6, mats["brass_gold"], col_base, physics=False)
    build_piano_keyboard_strip(b, "Apron_MiniKeys", 256.0, 712.0, 8, 11.0, 32.0, 23.2, 25.2, 27.2, mats["ivory_key"], mats["ebony_gloss"], col_base)
    b.add_extruded_polygon("Apron_RightVelvet", [(350, 664), (350, 702), (278, 702)], 22.8, 24.6, mats["velvet_crimson"], col_base, physics=False)
    b.add_cylinder("Apron_RightCrest", 326.0, 688.0, 24.4, 26.0, 9.5, mats["brass_gold"], col_base, segments=18, physics=False)


def build_concert_organ_backdrop(b, mats, col_back):
    b.add_box("Organ_BackPanel", 18, 398, -28, -8, 30, 94, mats["stage_void"], col_back, physics=False)
    b.add_box("Organ_Windchest", 24, 392, -24, -4, 30, 50, mats["mahogany"], col_back, bevel=1.0, physics=False)
    b.add_box("Organ_GoldFrieze", 26, 390, -5, -2, 44, 48, mats["brass_gold"], col_back, physics=False)

    # 21 tubos de organo + galerias de luces
    for i in range(21):
        t = i / 20.0
        px = 36.0 + t * 344.0
        dist_center = abs(t - 0.5) * 2.0
        edge_boost = max(0.0, (dist_center - 0.55) / 0.45) ** 1.4
        center_arch = max(0.0, 1.0 - (dist_center / 0.52) ** 1.6)
        pipe_h = 72.0 + 46.0 * center_arch + 38.0 * edge_boost
        rad = 4.6 + 2.0 * center_arch + 1.6 * edge_boost
        pmat = mats["brass_gold"] if (i % 2 == 0) else mats["chrome"]
        py = -14.0 + 4.0 * math.sin(t * math.pi)
        b.add_cone_frustum(f"Organ_PipeFoot_{i+1}", px, py, 48.0, 58.0, rad * 0.45, rad, mats["bronze"], col_back, segments=12, physics=False)
        b.add_cylinder(f"Organ_PipeBody_{i+1}", px, py, 58.0, pipe_h, rad, pmat, col_back, segments=14, physics=False)
        b.add_box(f"Organ_PipeMouth_{i+1}", px - rad * 0.55, px + rad * 0.55, py + rad * 0.65, py + rad + 1.2, 56.0, 63.0, mats["glow_gold"], col_back, physics=False)
        b.add_cylinder(f"Organ_PipeCap_{i+1}", px, py, pipe_h, pipe_h + 2.4, rad * 1.12, mats["brass_bright"], col_back, segments=12, physics=False)

    # Telones laterales carmesi + cenefa superior con 5 focos de escenario
    for tag, sx in [("Left", 28.0), ("Right", 386.0)]:
        b.add_box(f"Stage_CurtainPillar_{tag}", sx - 11.0, sx + 11.0, -26, 24, 30, 108, mats["velvet_crimson"], col_back, bevel=1.2, physics=False)
        b.add_box(f"Stage_CurtainGoldCap_{tag}", sx - 13.0, sx + 13.0, -28, 26, 106, 112, mats["brass_gold"], col_back, bevel=0.6, physics=False)
        for k in (-6, 0, 6):
            b.add_cylinder(f"Stage_CurtainFold_{tag}_{k}", sx + k, 24.0, 32.0, 105.0, 2.8, mats["velvet_red"], col_back, segments=10, physics=False)
    for fi, fx in enumerate((80.0, 144.0, 208.0, 272.0, 336.0)):
        add_flasher_dome(b, f"Organ_StageSpot_{fi+1}", fx, -4.0, 48.0, 4.4, mats["brass_gold"], mats["glow_yellow"], col_back)

    crown_pts = [Vector((208.0 + math.cos(math.pi + math.pi * k / 16.0) * 150.0, -10.0, 92.0 - math.sin(math.pi + math.pi * k / 16.0) * 34.0)) for k in range(17)]
    b.add_tube_along_points("Organ_CrownArch", crown_pts, 2.8, mats["brass_bright"], col_back, sides=8)

    # Deflector curvo sup-izq (UpperArch_BumperFeed) + domo flasher encima
    arch_feed_pts = [(88.0, 38.0), (112.0, 25.0), (140.0, 18.0), (128.0, 48.0), (102.0, 56.0)]
    b.add_extruded_polygon("UpperArch_BumperFeed", arch_feed_pts, 0.0, 24.0, mats["mahogany"], col_back, bevel=0.6, physics=True)
    add_plastic_shield(
        b, "UpperArch_FeedShield", arch_feed_pts, 24.0, mats["velvet_crimson"], mats["brass_gold"], mats["chrome"], col_back,
        post_indices=[], dome_xy=(116.0, 36.0), dome_mat=mats["glow_gold"],
    )

    # 3 Carriles Superiores DO-MI-SOL
    for idx, dx in enumerate([173.0, 209.0]):
        b.add_wall_segment(f"UpperLane_Divider_{idx+1}", dx, 46.0, dx, 72.0, 0.0, 21.0, 5.2, mats["brass_gold"], col_back, cap_posts=True, cap_mat=mats["ivory_key"], physics=True)
    for idx, (lx, lmat) in enumerate([(155.0, mats["glow_cyan"]), (191.0, mats["glow_gold"]), (227.0, mats["glow_pink"])]):
        add_circle_insert(b, f"UpperLane_Insert_{idx+1}", lx, 59.0, 6.4, lmat, mats["ebony_gloss"], col_back)


def build_playfield_piano_art_dense(b, mats, col_art):
    # Duelas oscuras + bandas de escenario
    bm_floor = bmesh.new()
    for tx in range(28, 354, 24):
        if ((tx - 28) // 24) % 2 == 0:
            x0, x1, y0, y1 = tx, min(tx + 22, 356), 128, 646
            v = [
                bm_floor.verts.new(p2b(x0, y0, 0.0)), bm_floor.verts.new(p2b(x1, y0, 0.0)),
                bm_floor.verts.new(p2b(x1, y1, 0.0)), bm_floor.verts.new(p2b(x0, y1, 0.0)),
                bm_floor.verts.new(p2b(x0, y0, 0.35)), bm_floor.verts.new(p2b(x1, y0, 0.35)),
                bm_floor.verts.new(p2b(x1, y1, 0.35)), bm_floor.verts.new(p2b(x0, y1, 0.35)),
            ]
            bm_floor.faces.new((v[4], v[5], v[6], v[7]))
            for a, c, d, e in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm_floor.faces.new((v[a], v[c], v[d], v[e]))
    create_mesh_obj("Playfield_StagePlanks", bm_floor, mats["stage_void"], col_art)

    # Doble pentagrama dorado/pizarra cruzando el tablero
    for sy in (340, 350, 360, 370, 380, 496, 504):
        b.add_box(f"Playfield_StaffLine_{sy}", 34, 348, sy - 0.8, sy + 0.8, 0.3, 0.78, mats["stage_slate"], col_art, physics=False)

    # Silueta curva de Gran Piano incrustada (mas grande y rica!)
    piano_silhouette = [
        (126, 350), (176, 342), (222, 354), (248, 384),
        (238, 418), (252, 450), (260, 480), (260, 504),
        (122, 504), (122, 414),
    ]
    b.add_extruded_polygon("CenterArt_GrandPianoSilhouette", piano_silhouette, 0.35, 0.95, mats["ebony_gloss"], col_art, physics=False)
    b.add_tube_along_points("CenterArt_GrandPianoGoldRim", [Vector((x, y, 1.15)) for (x, y) in piano_silhouette] + [Vector((piano_silhouette[0][0], piano_silhouette[0][1], 1.15))], 1.55, mats["brass_gold"], col_art, sides=6)
    for si in range(8):
        b.add_tube_along_points(f"CenterArt_HarpString_{si+1}", [Vector((134.0 + si * 14.5, 472.0, 1.25)), Vector((138.0 + si * 12.8, 360.0 + (si * 4.0 if si > 3 else 0.0), 1.25))], 0.78, mats["brass_bright"], col_art, sides=5)
    build_piano_keyboard_strip(b, "CenterArt_InlaidKeys", 126.0, 474.0, 11, 11.8, 28.0, 0.6, 1.35, 1.75, mats["ivory_key"], mats["ebony_gloss"], col_art)

    # Medallon luminoso central de Clave / Doble Corchea
    mcx, mcy = CX_PLAY, 418.0
    add_ring_flat("CenterMedallion_GoldRing", mcx, mcy, 25.0, 31.0, 0.8, 1.85, mats["glow_gold"], col_art, segs=32)
    b.add_cylinder("CenterMedallion_VelvetCore", mcx, mcy, 0.6, 1.45, 25.0, mats["velvet_crimson"], col_art, segments=28, physics=False)
    add_music_note_3d(b, "CenterMedallion_Note", mcx - 5.5, mcy + 6.5, 1.4, 1.4, 0.0, mats["glow_yellow"], col_art, double_beam=True)

    # Arco semicircular de 8 notas luminosas (DO..DO) sobre los flippers
    octave_mats = [mats["glow_red"], mats["glow_orange"], mats["glow_gold"], mats["glow_yellow"], mats["glow_green"], mats["glow_cyan"], mats["glow_blue"], mats["glow_pink"]]
    for i, omat in enumerate(octave_mats):
        ang = math.radians(206.0 + (128.0 * i / 7.0))
        ox = CX_PLAY + math.cos(ang) * 86.0
        oy = 598.0 + math.sin(ang) * 70.0
        add_circle_insert(b, f"OctaveArc_Note_{i+1}", ox, oy, 7.2, omat, mats["ebony_gloss"], col_art)

    # Abanico crescendo de multiplicadores (2X..5X)
    for idx, (my, mw, mmat) in enumerate([(622.0, 14.0, mats["glow_gold"]), (600.0, 17.5, mats["glow_orange"]), (578.0, 21.0, mats["glow_red"]), (556.0, 24.5, mats["glow_pink"])]):
        add_diamond_insert(f"Crescendo_Mult_{idx+2}X", CX_PLAY, my, mw * 0.65, 8.2, 0.0, mmat, mats["ebony_gloss"], col_art, z_top=1.9)

    # Constelaciones de pistas de tiro hacia LAS 4 RAMPAS y ambos bancos (llenan el centro superior con ritmo!)
    add_shot_insert_trail(b, "Trail_R1", [(96.0, 358.0), (92.0, 336.0), (88.0, 318.0)], 7.2, [mats["glow_cyan"]] * 3, mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R2", [(168.0, 342.0), (165.0, 320.0), (162.0, 302.0)], 7.4, [mats["glow_red"]] * 3, mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R3", [(226.0, 342.0), (230.0, 320.0), (234.0, 304.0)], 7.4, [mats["glow_pink"]] * 3, mats["ebony_gloss"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R4", [(278.0, 412.0), (284.0, 390.0), (290.0, 370.0)], 7.2, [mats["glow_gold"]] * 3, mats["ebony_gloss"], col_art, style="arrow")
    # Inserts apuntando a los bancos laterales
    add_tall_triangle_insert("ShotArrow_LeftBank", 86.0, 412.0, 22.0, 8.0, math.radians(-165), mats["glow_cyan"], mats["ebony_gloss"], col_art)
    add_tall_triangle_insert("ShotArrow_RightBank", 2 * CX_PLAY - 86.0, 456.0, 22.0, 8.0, math.radians(-15), mats["glow_pink"], mats["ebony_gloss"], col_art)

    add_ring_flat("Encore_OuterRing", CX_PLAY, 686.0, 12.0, 16.5, 0.35, 1.4, mats["brass_gold"], col_art, segs=24)
    b.add_cylinder("Encore_CoreGlow", CX_PLAY, 686.0, 0.4, 1.65, 12.0, mats["glow_red"], col_art, segments=22, physics=False)


def build_palco_lateral(b, mats, col_mechs):
    # === PALCO (second floor): a theater side box on the left wall, half way down the table ===
    # R1's wire and R2's wire end in its lock (36, 318, z 42); open top so the game camera sees the ball and lamps
    deck = [(20.0, 286.0), (48.0, 286.0), (54.0, 292.0), (54.0, 398.0), (48.0, 404.0), (20.0, 404.0)]
    b.add_extruded_polygon("Palco_Deck", deck, 37.0, 40.0, mats["velvet_crimson"], col_mechs, bevel=0.6, physics=False)
    b.add_tube_along_points("Palco_DeckTrim", [Vector((x, y, 40.4)) for (x, y) in deck] + [Vector((deck[0][0], deck[0][1], 40.4))], 1.1, mats["glow_gold"], col_mechs, sides=6)
    # parapet facing the playfield with the 3 lamps the game lights one per visit (SYMPHONY on the third)
    b.add_box("Palco_Parapet", 51.0, 55.0, 292.0, 398.0, 40.0, 46.0, mats["mahogany"], col_mechs, bevel=0.5, physics=False)
    b.add_tube_along_points("Palco_ParapetRail", [Vector((53.0, 290.0, 46.6)), Vector((53.0, 400.0, 46.6))], 1.4, mats["brass_gold"], col_mechs, sides=8)
    for li, ly in enumerate((316.0, 344.0, 372.0)):
        add_flasher_dome(b, f"Palco_Lamp_{li + 1}", 53.0, ly, 46.6, 6.0, mats["brass_gold"], mats["glow_gold"], col_mechs)
    # gold posts and a crimson curtain with a gold valance on the back edge (no roof)
    for pi, (px, py) in enumerate(((52.0, 289.0), (52.0, 401.0))):
        b.add_cylinder(f"Palco_Post_{pi}", px, py, 40.0, 76.0, 1.8, mats["brass_bright"], col_mechs, segments=10, physics=False)
        b.add_sphere(f"Palco_PostCap_{pi}", px, py, 77.5, 2.6, mats["glow_gold"], col_mechs, segments=12, rings=8, physics=False)
    b.add_box("Palco_Curtain", 20.0, 52.0, 281.0, 286.0, 40.0, 74.0, mats["velvet_crimson"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("Palco_CurtainValance", [Vector((20.0, 284.0, 75.0)), Vector((52.0, 284.0, 75.0))], 2.0, mats["glow_gold"], col_mechs, sides=8)
    add_music_note_3d(b, "Palco_CrestNote", 36.0, 284.0, 82.0, 1.5, 0.0, mats["glow_yellow"], col_mechs, double_beam=True)
    add_ring_flat("Palco_LockRing", 36.0, 318.0, 8.0, 11.0, 40.0, 41.2, mats["glow_red"], col_mechs, segs=22)


def build_grand_piano_and_conservatory_balconies(b, mats, col_mechs):
    # === 1) MONUMENTO GRAN PIANO ABIERTO SUP-DER (Z=32..102 -> R2 entra limpio por debajo de la tapa!) ===
    body_pts = [
        (264.0, 118.0), (262.0, 86.0), (266.0, 58.0), (278.0, 42.0),
        (298.0, 36.0), (318.0, 38.0), (334.0, 48.0), (342.0, 64.0),
        (336.0, 82.0), (334.0, 96.0), (346.0, 110.0), (348.0, 122.0), (266.0, 122.0),
    ]
    b.add_extruded_polygon("GrandPiano_CaseBody", body_pts, 32.0, 49.0, mats["ebony_gloss"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("GrandPiano_CaseGoldTrim", [Vector((x, y, 49.6)) for (x, y) in body_pts] + [Vector((body_pts[0][0], body_pts[0][1], 49.6))], 1.45, mats["brass_gold"], col_mechs, sides=6)
    inner_rim = [(x * 0.88 + 305.0 * 0.12, y * 0.88 + 80.0 * 0.12) for (x, y) in body_pts]
    b.add_extruded_polygon("GrandPiano_InnerMahogany", inner_rim, 48.6, 51.0, mats["mahogany"], col_mechs, physics=False)
    harp_pts = [(x * 0.82 + 304.0 * 0.18, y * 0.82 + 78.0 * 0.18) for (x, y) in body_pts]
    b.add_extruded_polygon("GrandPiano_GoldenHarp", harp_pts, 50.6, 52.8, mats["brass_gold"], col_mechs, physics=False)
    for si in range(8):
        b.add_tube_along_points(f"GrandPiano_String_{si+1}", [Vector((274.0 + si * 7.8, 108.0, 53.5)), Vector((272.0 + si * 7.0, 52.0 + si * 3.4, 53.5))], 0.68, mats["chrome"], col_mechs, sides=5)
    b.add_box("GrandPiano_Keybed", 262.0, 350.0, 114.0, 130.0, 38.0, 46.5, mats["mahogany"], col_mechs, bevel=0.6, physics=False)
    build_piano_keyboard_strip(b, "GrandPiano_Keys", 266.0, 116.0, 11, 7.2, 13.5, 46.0, 48.8, 51.4, mats["ivory_key"], mats["ebony_gloss"], col_mechs)
    # low music desk: a tall one hid the harp from the game camera and clipped R2's wire
    b.add_box("GrandPiano_MusicDesk", 286.0, 326.0, 109.0, 113.0, 50.0, 52.0, mats["ivory_cream"], col_mechs, bevel=0.3, physics=False)

    # Open lid over the curved rear only (y <= 70) so the harp, strings and keys read from the game camera;
    # hinged at y = 70 and tilted up toward the back, light mahogany with a thick gold edge
    lid_pts = [(264.0, 70.0), (266.0, 58.0), (278.0, 42.0), (298.0, 36.0), (318.0, 38.0), (334.0, 48.0), (342.0, 64.0), (340.0, 70.0)]

    def lid_z(ly):
        return 74.0 + (70.0 - ly) * 0.55

    bm_lid = bmesh.new()
    lb, lt = [], []
    for (lx, ly) in lid_pts:
        lb.append(bm_lid.verts.new(p2b(lx, ly, lid_z(ly))))
        lt.append(bm_lid.verts.new(p2b(lx, ly, lid_z(ly) + 2.5)))
    bm_lid.faces.new(lb[::-1])
    bm_lid.faces.new(lt)
    for i in range(len(lid_pts)):
        j = (i + 1) % len(lid_pts)
        bm_lid.faces.new((lb[i], lb[j], lt[j], lt[i]))
    create_mesh_obj("GrandPiano_Lid_Panel", bm_lid, mats["mahogany"], col_mechs, smooth=False)
    lid_rim = [Vector((lx, ly, lid_z(ly) + 2.8)) for (lx, ly) in lid_pts]
    lid_rim.append(lid_rim[0])
    b.add_tube_along_points("GrandPiano_Lid_GoldTrim", lid_rim, 2.4, mats["glow_gold"], col_mechs, sides=6)
    b.add_tube_along_points("GrandPiano_Lid_PropStick", [Vector((334.0, 66.0, 49.0)), Vector((334.0, 66.0, lid_z(66.0)))], 1.5, mats["brass_bright"], col_mechs, sides=8)
    add_music_note_3d(b, "GrandPiano_FloatingNote", 300.0, 52.0, lid_z(52.0) + 8.0, 1.55, math.radians(-10), mats["glow_yellow"], col_mechs, double_beam=True)

    # === 2) BALCON MEZZANINE DEL CONSERVATORIO SUP-IZQ (Z=44..72) + DOMO GRAMOFONO + MINI PIANO ===
    balc_pts = [(36.0, 92.0), (64.0, 72.0), (104.0, 82.0), (112.0, 128.0), (88.0, 152.0), (42.0, 140.0)]
    b.add_extruded_polygon("Conservatory_BalconyDeck", balc_pts, 40.0, 44.5, mats["mahogany"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("Conservatory_BalconyRail", [Vector((x, y, 50.0)) for (x, y) in balc_pts] + [Vector((balc_pts[0][0], balc_pts[0][1], 50.0))], 1.2, mats["brass_gold"], col_mechs, sides=6)
    for pi, (px, py) in enumerate([(44, 134), (96, 86), (104, 126)]):
        b.add_cylinder(f"Conservatory_BalconyCol_{pi}", px, py, 0.0, 40.0, 2.0, mats["bronze"], col_mechs, segments=10, physics=False)
    # Domo Gramofono Dorado sobre el balcon
    cx, cy, cz, rad = 72.0, 110.0, 45.0, 26.0
    bm = bmesh.new()
    rings = []
    for iv in range(11):
        phi = (math.pi * 0.50) * (iv / 10.0)
        rr, zr = rad * math.cos(phi), cz + rad * 0.65 * math.sin(phi)
        rings.append([bm.verts.new(p2b(cx + math.cos(2 * math.pi * iu / 24) * rr, cy + math.sin(2 * math.pi * iu / 24) * rr, zr)) for iu in range(24)])
    for iv in range(10):
        for iu in range(24):
            bm.faces.new((rings[iv][iu], rings[iv][(iu + 1) % 24], rings[iv + 1][(iu + 1) % 24], rings[iv + 1][iu]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=2.2 * S)
    create_mesh_obj("TrebleDome_BrassHood", bm, mats["brass_gold"], col_mechs, smooth=True)
    add_ring_flat("TrebleDome_BaseRing", cx, cy, rad - 3.0, rad + 2.8, cz - 1.5, cz + 1.8, mats["glow_gold"], col_mechs, segs=26)
    add_music_note_3d(b, "TrebleDome_CrestNote", cx - 4.0, cy + 5.0, cz + rad * 0.72, 1.45, 0.0, mats["glow_cyan"], col_mechs, double_beam=False)

    # === 3) BALCON ELEVADO DEL CORO / ORGAN LOFT (Z=64 frente al organo, donde culmina R3!) ===
    b.add_box("OrganLoft_BridgeDeck", 162.0, 268.0, 52.0, 78.0, 61.0, 65.5, mats["velvet_crimson"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("OrganLoft_FrontRail", [Vector((162, 78, 71)), Vector((268, 78, 71))], 1.3, mats["brass_bright"], col_mechs, sides=6)
    for bx in (176.0, 215.0, 254.0):
        add_flasher_dome(b, f"OrganLoft_Lamp_{int(bx)}", bx, 56.0, 65.5, 4.2, mats["brass_gold"], mats["glow_cyan"], col_mechs)

    # === 4) MANIFOLD DESVIADOR DORADO DERECHO (336, 152, Z=56) ===
    add_manifold_hub(b, "RightSymphony_Manifold", 336.0, 152.0, 54.0, mats["dark_iron"], mats["brass_gold"], mats["glow_cyan"], mats["glow_pink"], col_mechs, angle_deg=-10.0)


def build_mechs_bumpers_plastics_and_targets(b, mats, col_walls, col_mechs):
    build_grand_piano_and_conservatory_balconies(b, mats, col_mechs)
    build_palco_lateral(b, mats, col_mechs)

    # 3 Pop Bumpers de Martillo, left of the R2 ramp so no ramp covers them from the game camera (>= 68 px apart)
    for bname, bx, by, gmat, cmat in [
        ("Bumper_Treble", 128.0, 121.0, mats["glow_gold"], mats["bumper_cap_gold"]),
        ("Bumper_Alto", 198.0, 114.0, mats["glow_pink"], mats["bumper_cap_red"]),
        ("Bumper_Bass", 166.0, 182.0, mats["glow_cyan"], mats["bumper_cap_gold"]),
    ]:
        b.build_pop_bumper(bname, bx, by, mats["bumper_skirt"], gmat, cmat, mats["chrome"], col_mechs, radius=16.0)
        add_ring_flat(f"{bname}_PianoHalo", bx, by, 10.0, 14.0, 24.4, 25.8, mats["ebony_gloss"], col_mechs, segs=18)

    # Banco Izquierdo de 4 Teclas de Piano (Hazard_L1..4) FLUSH + Escudo Plastico ilustrado + Flasher!
    left_bank = [(23.5, 342.0), (52.0, 368.0), (60.0, 456.0), (23.5, 488.0)]
    b.add_extruded_polygon("LeftKeyBank_MahoganyCase", left_bank, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.6, physics=True)
    add_plastic_shield(
        b, "LeftKeyBank_Shield", [(24.5, 346.0), (50.0, 370.0), (57.5, 454.0), (24.5, 484.0)],
        21.2, mats["velvet_crimson"], mats["brass_gold"], mats["chrome"], col_mechs,
        accent_mat=mats["royal_purple"], post_indices=[1, 2], dome_xy=(38.0, 412.0), dome_mat=mats["glow_cyan"],
    )
    for tidx, (tname, tx, ty, bmat, gmat) in enumerate([
        ("Hazard_L1", 57.5, 378.0, mats["ivory_key"], mats["glow_cyan"]),
        ("Hazard_L2", 59.5, 400.0, mats["ebony_gloss"], mats["glow_gold"]),
        ("Hazard_L3", 61.5, 422.0, mats["ivory_key"], mats["glow_cyan"]),
        ("Hazard_L4", 63.5, 444.0, mats["ebony_gloss"], mats["glow_gold"]),
    ]):
        b.build_target_box(tname, tx, ty, 7.5, 15.5, math.radians(-5.0), bmat, gmat, col_mechs, h=19.0)

    # Banco Derecho de 3 Pedales/Teclas (Hazard_R1..3) FLUSH debajo de R4 + Escudo Plastico + 3 Pedales + Flasher!
    right_bank = [(359.0, 404.0), (359.0, 498.0), (332.0, 482.0), (326.0, 420.0)]
    b.add_extruded_polygon("RightPedalBank_MahoganyCase", right_bank, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.6, physics=True)
    add_plastic_shield(
        b, "RightPedalBank_Shield", [(357.5, 408.0), (357.5, 494.0), (334.0, 479.0), (328.0, 422.0)],
        21.2, mats["velvet_crimson"], mats["brass_gold"], mats["chrome"], col_mechs,
        post_indices=[2, 3], dome_xy=(346.0, 452.0), dome_mat=mats["glow_pink"],
    )
    for pidx, py in enumerate((426.0, 450.0, 474.0)):
        b.add_box(f"RightPedalBank_DecoPedal_{pidx+1}", 338.0, 354.0, py - 3.8, py + 3.8, 24.0, 27.2, mats["brass_gold"], col_mechs, bevel=0.3, physics=False)
    for tname, tx, ty, bmat, gmat in [
        ("Hazard_R1", 324.0, 430.0, mats["ebony_gloss"], mats["glow_pink"]),
        ("Hazard_R2", 326.5, 452.0, mats["ivory_key"], mats["glow_yellow"]),
        ("Hazard_R3", 329.0, 474.0, mats["ebony_gloss"], mats["glow_pink"]),
    ]:
        b.build_target_box(tname, tx, ty, 7.5, 15.5, math.radians(6.0), bmat, gmat, col_mechs, h=19.0)

    # Hombros superiores flush con escudos plasticos + flashers + Chest_Center_1..2 (cero bolsas!)
    left_sh = [(23.5, 224.0), (38.0, 250.0), (38.0, 286.0), (23.5, 312.0)]
    b.add_extruded_polygon("LeftUpper_Shoulder", left_sh, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "LeftUpper_Shield", left_sh, 21.2, mats["stage_cobalt"], mats["brass_gold"], mats["chrome"], col_mechs, post_indices=[1, 2], dome_xy=(30.0, 268.0), dome_mat=mats["glow_gold"])
    b.build_target_box("Chest_Center_2", 40.5, 268.0, 7.0, 18.0, 0.0, mats["ivory_key"], mats["glow_cyan"], col_mechs, h=19.5)

    right_sh = [(359.0, 226.0), (359.0, 318.0), (344.0, 306.0), (346.0, 242.0)]
    b.add_extruded_polygon("RightUpper_Shoulder", right_sh, 0.0, 21.0, mats["mahogany"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "RightUpper_Shield", right_sh, 21.2, mats["velvet_crimson"], mats["brass_gold"], mats["chrome"], col_mechs, post_indices=[2, 3], dome_xy=(352.0, 272.0), dome_mat=mats["glow_yellow"])
    b.build_target_box("Chest_Center_1", 342.0, 250.0, 7.0, 18.0, math.radians(5.0), mats["ivory_key"], mats["glow_gold"], col_mechs, h=19.5)

    # 2 Spinners mecanicos (Corredor Izq-Centro + Corredor Centro-Der!) + Scoop de Resonancia
    b.add_mechanical_spinner("Spinner_Metronome", 124.0, 246.0, 22.0, 22.0, math.radians(6.0), mats["brass_gold"], mats["ivory_key"], col_mechs)
    b.add_mechanical_spinner("Spinner_BumperFeed", 198.0, 246.0, 22.0, 22.0, math.radians(-4.0), mats["brass_gold"], mats["velvet_red"], col_mechs)

    b.add_cone_frustum("Kickout_OuterRing", 124.0, 214.0, 0.4, 3.0, 14.0, 11.8, mats["brass_gold"], col_mechs, segments=22, physics=True)
    b.add_cylinder("Kickout_Hole", 124.0, 214.0, -8.0, 2.0, 10.2, mats["drain"], col_mechs, segments=20, physics=False)
    add_ring_flat("ResonanceScoop_GlowRing", 124.0, 214.0, 10.4, 13.4, 2.4, 3.8, mats["glow_cyan"], col_mechs, segs=22)


def build_4_ramps_and_5_wireforms(b, mats, col_ramps, col_rails):
    # === 1) R1: RAMPA ESPIRAL CONSERVATORIO (Izq) -> BALCON/DOMO (72,110) -> WIREFORM IZQ (W1) ===
    r1_ramp = [(86.0, 304.0, 2.0), (80.0, 232.0, 26.0), (76.0, 166.0, 44.0), (72.0, 110.0, 52.0)]
    build_pro_ramp(
        b, "R1_TrebleSpiralRamp", r1_ramp, mats["stage_cobalt"], mats["mahogany"], mats["brass_gold"], mats["glow_cyan"],
        col_ramps, half_width=11.8, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
    )
    # R1's wire runs down the left wall into the side balcony lock, then on to the left inlane (drawn once)
    palco_lock = (36.0, 318.0, 42.0)
    # after the lock it stays above the balcony floor (top z 40) to its front edge (y 404), then drops
    r1_wire = [(60.0, 118.0, 51.0), (36.0, 184.0, 47.0), (34.0, 250.0, 44.5), palco_lock,
               (35.0, 362.0, 41.8), (34.0, 406.0, 41.4), (34.0, 446.0, 27.0), (42.0, 484.0, 17.5), (66.0, 512.0, 13.5), (75.0, 536.0, 11.0)]
    b.record_curve("R1_LeftStaffWireform", r1_wire[:4])
    b.record_curve("Palco_ToLeftInlane", r1_wire[3:])
    build_pro_wireform(b, "R1_LeftStaffWireform", r1_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[12, 40], record=False)

    # === 2) R2: RAMPA ARPA CARMESI (Centro-Izq) -> BAJO TAPA GRAN PIANO (290,96) -> WIREFORM DIAGONAL CRUZADO (W2) ===
    r2_ramp = [(160.0, 286.0, 2.0), (186.0, 218.0, 26.0), (226.0, 160.0, 46.0), (266.0, 118.0, 58.0), (290.0, 96.0, 60.0)]
    build_pro_ramp(
        b, "R2_GrandHarpCenterRamp", r2_ramp, mats["velvet_crimson"], mats["ebony_gloss"], mats["brass_bright"], mats["glow_red"],
        col_ramps, half_width=11.8, wall_h=10.5, pillar_indices=[16, 26], pillar_mat=mats["brass_gold"],
        style="strings", string_mat=mats["brass_bright"],
    )
    # R2 crosses under the piano lid, then its wire drops under the organ bridge and behind R3 and the bumpers
    # (rails pay for every px toward the back, so it loses height first) into the treble dome, where it shares
    # R1's wire down to the side balcony lock
    r4_wire = [(346.0, 152.0, 54.0), (355.0, 224.0, 46.0), (356.0, 326.0, 36.0), (354.0, 424.0, 26.0), (344.0, 478.0, 19.0), (322.0, 510.0, 14.0), (307.0, 536.0, 11.0)]
    r2_own = [(290.0, 96.0, 60.0), (274.0, 82.0, 52.0), (250.0, 62.0, 45.0), (220.0, 56.0, 43.0), (180.0, 58.0, 42.5),
              (140.0, 62.0, 42.5), (104.0, 78.0, 47.0), (78.0, 100.0, 49.0), r1_wire[0]]
    b.record_curve("R2_ToPalcoWire", r2_own + r1_wire[1:4])
    build_pro_wireform(b, "R2_ToPalcoWire", r2_own, mats["brass_gold"], mats["brass_bright"], mats["bronze"], col_rails, samples=6, stanchion_indices=[14, 30], record=False)

    # === 3) R3: RAMPA ARCO DEL CORO (Centro-Der) -> PUENTE HORIZONTAL DEL ORGANO (212,66, Z=66) -> WIREFORM INTERNO DER (W3) ===
    r3_ramp = [(234.0, 288.0, 2.0), (254.0, 220.0, 27.0), (268.0, 148.0, 48.0), (256.0, 82.0, 62.0), (212.0, 66.0, 66.0)]
    build_pro_ramp(
        b, "R3_OrganLoftArchRamp", r3_ramp, mats["ramp_magenta"], mats["mahogany"], mats["brass_bright"], mats["glow_pink"],
        col_ramps, half_width=11.5, wall_h=10.5, pillar_indices=[14, 24], pillar_mat=mats["brass_gold"],
        style="slats", slat_mat=mats["brass_gold"],
    )
    # R3 leaves the organ bridge behind the piano keys (y < 108) to the right manifold, then shares R4's wire
    r3_own = [(222.0, 66.0, 66.0), (288.0, 72.0, 64.0), (324.0, 100.0, 58.0), (350.0, 132.0, 55.0), (346.0, 152.0, 54.0)]
    b.record_curve("R3_OrganLoftToRightWire", r3_own + r4_wire[1:])
    build_pro_wireform(b, "R3_OrganLoftToRightWire", r3_own, mats["brass_bright"], mats["brass_gold"], mats["bronze"], col_rails, samples=6, stanchion_indices=[10], record=False)

    # === 4) R4: GRAN RAMPA-TECLADO DE PIANO 3D (Flanco Der, 2 Octavas!) -> WIREFORM EXTERIOR DER (W4) + W5 ===
    r4_ramp = [(294.0, 348.0, 2.0), (308.0, 276.0, 26.0), (324.0, 206.0, 44.0), (338.0, 146.0, 54.0)]
    build_pro_ramp(
        b, "R4_KeyboardFlankRamp", r4_ramp, mats["ebony_gloss"], mats["brass_gold"], mats["brass_gold"], mats["glow_gold"],
        col_ramps, half_width=12.5, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
        style="keyboard", key_white_mat=mats["ivory_key"], key_black_mat=mats["ebony_gloss"],
    )
    build_pro_wireform(b, "R4_RightKeyboardWireform", r4_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[14, 30])

    # VUK return: scoop -> under the piano -> manifold, then R4's wire (no extra visual wire)
    vuk_pts = [(124.0, 214.0, 2.0), (124.0, 160.0, -10.0), (294.0, 116.0, 48.0)] + r4_wire
    b.record_curve("R5_ResonanceVUK_ToRightInlane", vuk_pts)

    # Bolas de muestra en las rampas
    b.add_sphere("Pinball_HarpShowcase", 246.0, 138.0, 55.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_KeyboardRamp", 316.0, 238.0, 39.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_OrganLoft", 240.0, 68.0, 68.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder(
        "generar_mapa_06_piano.py",
        niveles={"coro_organo": 66.0, "rampa_arpa": 60.0, "rampa_teclado": 54.0, "balcon_izq": 52.0, "tapa_piano": 100.0},
    )

    col_base = get_or_create_collection("01_Gabinete_y_Delantal")
    col_back = get_or_create_collection("02_Organo_y_Carriles")
    col_art = get_or_create_collection("03_Tablero_Piano_e_Inserts")
    col_walls = get_or_create_collection("04_Paredes_y_Carril")
    col_mechs = get_or_create_collection("05_GranPiano_Balcones_y_Mecanismos")
    col_ramps = get_or_create_collection("06_4_Rampas_Musicales")
    col_rails = get_or_create_collection("07_5_Wireforms_Apilados")
    col_play = get_or_create_collection("08_Flippers_y_Bolas")
    col_studio = get_or_create_collection("09_Camara_y_Luces")

    build_cabinet_and_apron(b, mats, col_base)
    build_concert_organ_backdrop(b, mats, col_back)
    build_playfield_piano_art_dense(b, mats, col_art)
    theme_lower = {
        "wall": mats["mahogany"], "rail_l": mats["brass_gold"], "rail_r": mats["brass_gold"],
        "divider": mats["mahogany"], "skill_led": mats["glow_gold"], "chrome": mats["chrome"],
        "plunger_plate": mats["brass_gold"], "plunger_knob": mats["plunger_knob"], "spring": mats["brass_bright"],
        "out_led": mats["glow_red"], "in_led": mats["glow_gold"], "bezel": mats["ebony_gloss"],
        "sling_body": mats["ebony_gloss"], "sling_plate": mats["velvet_crimson"], "sling_accent": mats["royal_purple"],
        "sling_dome": mats["glow_gold"], "flipper_rubber": mats["flipper_rubber"], "flipper_body": mats["flipper_body"],
        "center_post": mats["ivory_key"],
    }
    build_standard_lower_playfield(b, theme_lower, col_walls, col_play)
    build_mechs_bumpers_plastics_and_targets(b, mats, col_walls, col_mechs)
    build_4_ramps_and_5_wireforms(b, mats, col_ramps, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#fff4dc", fill_hex="#d4e6ff", rim_hex="#ffe2b0")

    bundle = b.export_map_bundle(SCRIPT_DIR, "mapa_06_piano")
    with open(bundle["json"], "r", encoding="utf-8") as f:
        datos = json.load(f)
    datos["zonas_interactivas"] = [
        {"id": "grand_piano_symphony_lock", "tipo": "piano_lid_lock", "entrada": {"x": 290.0, "y": 96.0, "z": 60.0, "r": 14.0}, "curva_entrada": "R2_GrandHarpCenterRamp", "curva_salida": "R2_ToPalcoWire", "mallas_animables": ["GrandPiano_Lid_Panel", "GrandPiano_Lid_GoldTrim"], "descripcion": "Rampa del Arpa bajo la tapa del Gran Piano: pulsa la tapa y sigue por el alambre bajo el puente del organo hasta el palco lateral."},
        {"id": "palco_lateral", "tipo": "palco_lock", "entrada": {"x": 36.0, "y": 318.0, "z": 42.0, "r": 14.0}, "curvas_entrada": ["R1_LeftStaffWireform", "R2_ToPalcoWire"], "curvas_salida": ["Palco_ToLeftInlane"], "mallas_animables": ["Palco_Lamp_1_Dome", "Palco_Lamp_2_Dome", "Palco_Lamp_3_Dome"], "descripcion": "Palco de teatro en el muro izquierdo (segundo piso): R1 y R2 terminan en su lock; cada llegada prende una de 3 lamparas, la tercera da SYMPHONY; la bola baja al carril izquierdo."},
        {"id": "organ_loft_skybridge", "tipo": "skybridge_bonus", "curva": "R3_OrganLoftArchRamp", "curva_salida": "R3_OrganLoftToRightWire", "mallas_animables": ["OrganLoft_Lamp_176_Dome", "OrganLoft_Lamp_215_Dome", "OrganLoft_Lamp_254_Dome"], "descripcion": "Puente aereo frente al organo de 21 tubos: enciende luces del coro y baja por la derecha compartiendo el alambre de R4."},
        {"id": "keyboard_ramp_glissando", "tipo": "glissando_ramp", "curva": "R4_KeyboardFlankRamp", "curva_salida": "R4_RightKeyboardWireform", "mallas_animables": [f"R4_KeyboardFlankRamp_WhiteKey_{i}" for i in range(13)], "descripcion": "Rampa-teclado de 2 octavas: dispara glissando ascendente iluminando teclas."},
        {"id": "conservatory_balcony_loop", "tipo": "balcony_dome", "curva": "R1_TrebleSpiralRamp", "curva_salida": "R1_LeftStaffWireform", "mallas_animables": ["TrebleDome_BaseRing"], "descripcion": "Balcon superior izquierdo del conservatorio: activa modo Soloist."},
        {"id": "resonance_scoop_vuk", "tipo": "subway_vuk", "entrada": {"x": 124.0, "y": 214.0, "z": 0.0, "r": 12.5}, "curva": "R5_ResonanceVUK_ToRightInlane", "mallas_animables": ["ResonanceScoop_GlowRing"], "descripcion": "Scoop acustico central -> Gran Piano -> retorno por 3er riel derecho."},
    ]
    with open(bundle["json"], "w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)

    # Sincronizar copia nombrada mapa_06_piano_v1_sinfonico.*
    for ext in (".blend", ".glb", ".fbx", "_fisica.json"):
        shutil.copyfile(os.path.join(SCRIPT_DIR, f"mapa_06_piano{ext}"), os.path.join(SCRIPT_DIR, f"mapa_06_piano_v1_sinfonico{ext}"))
    print("SYNCED mapa_06_piano -> mapa_06_piano_v1_sinfonico")


if __name__ == "__main__":
    main()
