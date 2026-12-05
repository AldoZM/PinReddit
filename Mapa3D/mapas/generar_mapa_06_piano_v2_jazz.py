"""
Mapa 06 — OPCION 2 PRO: JAZZ CLUB NEON / PIANO ELECTRICO PRO (PinReddit)
Version Pro de alta densidad (~900+ mallas, 4 rampas completas + 5 wireforms apilados +
2 plataformas elevadas + plasticos neon sobre postes + 10 domos flasher) inspirada en Ref 1:

  - 4 Rampas Completas Jugables (emparejadas 1:1 en mesaAGY.js) + 5 Wireforms:
      * R1_ChromeVinylSpiralRamp (izq): rampa ancha de acero cepillado envolviendo la Cabina
        Elevada de Vinilo & DJ Jazz (Z=46) -> Wireform Sinuoso Zig-Zag Cromado (W1) -> Inlane Izq.
      * R2_JazzSkyLoopRamp (centro-izq): sube por arco neon hacia el Puente Aereo Superior frente
        al letrero 3D "JAZZ" (Z=66) -> baja por Wireform Diagonal Dorado Cruzado (W2) -> Inlane Izq.
      * R3_CymbalArenaChute (centro-der): serpentea alrededor de los 3 Bumpers Cimbales hacia el
        Escenario Elevado de Piano Vertical Jazz sup-der (Z=62) -> Wireform Interno Der (W3) -> Inlane Der.
      * R4_GiantKeyboardBladeRamp (flanco der): rampa-teclado vertical ultra-larga de 2.5 octavas
        (16 teclas blancas marfil + 11 negras ebano, borde neon magenta/cian, clavijero dorado
        superior) -> Wireform Exterior Derecho (W4) + riel inferior W5 (triple cascada!) -> Inlane Der.
  - Hardware Pro completo: plasticos neon en capas sobre postes cromados en flancos, slingshots,
    esquinas y arena de bumpers; 10 domos flasher cian/magenta/amarillo; 2 spinners; scoop central;
    teclados cruzados en X + gran vinilo central + 24 inserts luminosos de tiro + diamantes 2X-5X
    en V + delantal con ecualizador EQ, vinilo y teclado sintetizador!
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
    add_plastic_shield, add_manifold_hub, build_piano_keyboard_strip, build_pro_ramp,
    build_pro_wireform, build_standard_lower_playfield,
)


def build_materials():
    return {
        "stage_void": make_mat("J_StageVoid", E32["void"], metallic=0.08, roughness=0.46),
        "stage_navy": make_mat("J_StageNavy", E32["navy"], metallic=0.10, roughness=0.38),
        "stage_cobalt": make_mat("J_StageCobalt", E32["cobalt"], metallic=0.10, roughness=0.36),
        "stage_purple": make_mat("J_StagePurple", E32["purple"], metallic=0.12, roughness=0.34, emission_hex=E32["purple"], emission_strength=0.18),
        "lane_floor": make_mat("J_LaneFloor", "#100e1c", metallic=0.10, roughness=0.40),
        "drain": make_mat("J_Drain", "#080710", metallic=0.08, roughness=0.70),

        "cabinet_black": make_mat("J_CabinetBlack", E32["void"], metallic=0.16, roughness=0.44),
        "cabinet_slate": make_mat("J_CabinetSlate", E32["navy"], metallic=0.22, roughness=0.40),
        "vinyl_black": make_mat("J_VinylBlack", E32["void"], metallic=0.24, roughness=0.18),

        "ivory_key": make_mat("J_IvoryKey", E32["white"], metallic=0.04, roughness=0.18, emission_hex=E32["white"], emission_strength=0.16),
        "ebony_key": make_mat("J_EbonyKey", E32["void"], metallic=0.18, roughness=0.22),

        "brass_gold": make_mat("J_BrassGold", E32["amber"], metallic=0.58, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.22),
        "brass_bright": make_mat("J_BrassBright", E32["yellow"], metallic=0.54, roughness=0.18, emission_hex=E32["amber"], emission_strength=0.30),
        "gunmetal": make_mat("J_Gunmetal", E32["steel"], metallic=0.52, roughness=0.26),
        "steel": make_mat("J_BrushedSteel", E32["chrome"], metallic=0.52, roughness=0.20),
        "chrome": make_mat("J_Chrome", E32["white"], metallic=0.60, roughness=0.12),

        "flipper_body": make_mat("J_FlipperBody", E32["yellow"], metallic=0.06, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.25),
        "flipper_rubber": make_mat("J_FlipperRubber", E32["void"], metallic=0.04, roughness=0.58),
        "plunger_knob": make_mat("J_PlungerKnob", E32["hotpink"], metallic=0.14, roughness=0.22, emission_hex=E32["hotpink"], emission_strength=0.55),

        "neon_cyan": make_mat("J_NeonCyan", E32["blue"], metallic=0.05, roughness=0.20, emission_hex=E32["cyan"], emission_strength=0.95),
        "neon_blue": make_mat("J_NeonBlue", E32["cobalt"], metallic=0.05, roughness=0.22, emission_hex=E32["blue"], emission_strength=0.92),
        "neon_pink": make_mat("J_NeonPink", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["hotpink"], emission_strength=0.94),
        "neon_magenta": make_mat("J_NeonMagenta", E32["purple"], metallic=0.05, roughness=0.22, emission_hex=E32["magenta"], emission_strength=0.88),
        "neon_red": make_mat("J_NeonRed", E32["crimson"], metallic=0.05, roughness=0.20, emission_hex=E32["red"], emission_strength=0.92),
        "neon_gold": make_mat("J_NeonGold", E32["orange"], metallic=0.05, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.92),
        "neon_yellow": make_mat("J_NeonYellow", E32["amber"], metallic=0.05, roughness=0.20, emission_hex=E32["yellow"], emission_strength=0.94),
        "neon_green": make_mat("J_NeonGreen", E32["emerald"], metallic=0.05, roughness=0.20, emission_hex=E32["green"], emission_strength=0.96),
        "neon_white": make_mat("J_NeonWhite", E32["chrome"], metallic=0.04, roughness=0.18, emission_hex=E32["white"], emission_strength=0.96),

        "bumper_skirt": make_mat("J_BumperSkirt", E32["white"], metallic=0.10, roughness=0.24),
        "bumper_cap_gold": make_mat("J_BumperCapGold", E32["amber"], metallic=0.52, roughness=0.20, emission_hex=E32["amber"], emission_strength=0.26),
        "bumper_cap_pink": make_mat("J_BumperCapPink", E32["crimson"], metallic=0.20, roughness=0.24, emission_hex=E32["hotpink"], emission_strength=0.36),
    }


def build_neon_word_3d(b, prefix, word, cx, y_pos, z_base, px_size, mat, col):
    GLYPHS = {"J": ["1111", "0010", "0010", "1010", "0100"], "A": ["0110", "1001", "1111", "1001", "1001"], "Z": ["1111", "0010", "0100", "1000", "1111"]}
    bm = bmesh.new()
    char_w = 5 * px_size
    x_start = cx - (len(word) * char_w - px_size) * 0.5
    for ci, ch in enumerate(word):
        for ri, row in enumerate(GLYPHS.get(ch, [])):
            z0 = z_base + (4 - ri) * px_size
            z1 = z0 + px_size * 0.92
            for col_i, bit in enumerate(row):
                if bit != "1":
                    continue
                x0, x1 = x_start + ci * char_w + col_i * px_size, x_start + ci * char_w + (col_i + 0.92) * px_size
                y0, y1 = y_pos - 3.0, y_pos + 3.0
                v = [bm.verts.new(p2b(x0, y0, z0)), bm.verts.new(p2b(x1, y0, z0)), bm.verts.new(p2b(x1, y1, z0)), bm.verts.new(p2b(x0, y1, z0)), bm.verts.new(p2b(x0, y0, z1)), bm.verts.new(p2b(x1, y0, z1)), bm.verts.new(p2b(x1, y1, z1)), bm.verts.new(p2b(x0, y1, z1))]
                bm.faces.new((v[0], v[3], v[2], v[1]))
                bm.faces.new((v[4], v[5], v[6], v[7]))
                for a, c, d, e in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    bm.faces.new((v[a], v[c], v[d], v[e]))
    create_mesh_obj(prefix, bm, mat, col, smooth=False)


def build_cabinet_and_apron(b, mats, col_base):
    b.add_box("Playfield_Base", 16, 402, -12, 762, -20, 0, mats["stage_cobalt"], col_base, physics=False)
    b.add_box("LaunchLane_Floor", 364, 397, 80, 725, -0.2, 0.5, mats["lane_floor"], col_base, physics=False)
    b.add_box("Drain_Pit", 20, 362, 695, 760, -2.5, 0.3, mats["drain"], col_base, physics=False)

    b.add_box("Cabinet_LeftSide", -6, 18, -24, 778, -38, 48, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_RightSide", 400, 424, -24, 778, -38, 48, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_BackWall", -6, 424, -36, -8, -38, 68, mats["cabinet_black"], col_base, bevel=1.6, physics=False)
    b.add_box("Cabinet_FrontApronWall", -6, 424, 758, 780, -38, 28, mats["cabinet_black"], col_base, bevel=1.5, physics=False)
    b.add_box("Cabinet_UnderBase", -4, 422, -32, 776, -40, -20, mats["cabinet_slate"], col_base, physics=False)

    b.add_box("Cabinet_SideRail_L", -3, 15, -18, 772, 48, 52, mats["cabinet_slate"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_SideRail_R", 403, 421, -18, 772, 48, 52, mats["cabinet_slate"], col_base, bevel=0.7, physics=False)
    b.add_box("Cabinet_LockdownBar", -8, 426, 764, 792, 22, 35, mats["cabinet_black"], col_base, bevel=2.2, physics=False)
    b.add_box("Cabinet_LockdownTrim", 6, 412, 768, 788, 34.5, 36.2, mats["neon_cyan"], col_base, bevel=0.4, physics=False)

    b.add_cylinder("Lockdown_ActionBezel", 209.0, 778.0, 35.5, 38.5, 11.6, mats["chrome"], col_base, segments=22, physics=False)
    b.add_cylinder("Lockdown_ActionRing", 209.0, 778.0, 37.5, 40.5, 9.0, mats["neon_cyan"], col_base, segments=22, physics=False)
    b.add_sphere("Lockdown_ActionDome", 209.0, 778.0, 39.0, 7.2, mats["neon_white"], col_base, segments=18, rings=10, physics=False)

    # 4 Columnas de neones de club montadas en los muros laterales
    for cy, nmat in [(196.0, mats["neon_cyan"]), (492.0, mats["neon_pink"])]:
        for tag, cx in [("L", 16.0), ("R", 402.0)]:
            add_flasher_dome(b, f"ClubLamp_{tag}_{int(cy)}", cx, cy, 38.0, 4.4, mats["chrome"], nmat, col_base)

    for tag, bx in [("Left", -10.5), ("Right", 428.5)]:
        bm_b = bmesh.new()
        rot_y = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        bmesh.ops.create_cone(bm_b, cap_ends=True, segments=16, radius1=9.0 * S, radius2=9.0 * S, depth=4.0 * S, matrix=Matrix.Translation(p2b(bx + (2.5 if bx < 0 else -2.5), 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperBezel_{tag}", bm_b, mats["chrome"], col_base, smooth=True)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(bm_k, cap_ends=True, segments=16, radius1=6.8 * S, radius2=6.2 * S, depth=6.0 * S, matrix=Matrix.Translation(p2b(bx, 675, 18)) @ rot_y)
        create_mesh_obj(f"Cabinet_FlipperButton_{tag}", bm_k, mats["neon_pink"], col_base, smooth=True)

    arch_pts, inner_steel_pts = [], []
    segs = 38
    acx, acy, arx, ary = 209.0, 128.0, 189.0, 122.0
    for i in range(segs + 1):
        ang = math.pi + (math.pi * i / segs)
        arch_pts.append((acx + math.cos(ang) * arx, acy + math.sin(ang) * ary))
        inner_steel_pts.append(Vector((acx + math.cos(ang) * (arx - 4.5), acy + math.sin(ang) * (ary - 4.5), 11.0)))
    b.add_polyline_wall("UpperArch_Wall", arch_pts, 0, 36, 7.5, mats["stage_purple"], col_base, physics=True)
    b.add_polyline_wall("UpperArch_TopRail", arch_pts, 36, 39.4, 4.4, mats["neon_pink"], col_base, physics=False)
    b.add_tube_along_points("UpperArch_SteelBallGuide", inner_steel_pts, 1.6, mats["chrome"], col_base, sides=8)

    sp_l = [(18, -8), (209, -8), (209, 6)] + [p for p in arch_pts[: segs // 2 + 1][::-1] if p[0] <= 209] + [(18, 128)]
    b.add_extruded_polygon("Corner_Spandrel_Left", sp_l, 0, 30, mats["cabinet_black"], col_base, physics=False)
    sp_r = [(209, -8), (400, -8), (400, 128)] + [p for p in arch_pts[segs // 2 :][::-1] if p[0] >= 209]
    b.add_extruded_polygon("Corner_Spandrel_Right", sp_r, 0, 30, mats["cabinet_black"], col_base, physics=False)

    apron_l = [(20, 646), (146, 718), (146, 758), (20, 758)]
    apron_r = [(362, 646), (362, 758), (236, 758), (236, 718)]
    b.add_extruded_polygon("Apron_Wing_Left", apron_l, 0, 23, mats["stage_void"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_Wing_Right", apron_r, 0, 23, mats["stage_void"], col_base, bevel=0.8, physics=True)
    b.add_extruded_polygon("Apron_CenterBridge", [(142, 716), (191, 738), (240, 716), (240, 758), (142, 758)], 18.5, 23.0, mats["stage_purple"], col_base, physics=False)
    b.add_tube_along_points("Apron_NeonCyanBorder", [Vector((24, 650, 24.0)), Vector((191, 738, 24.0)), Vector((358, 650, 24.0)), Vector((358, 754, 24.0)), Vector((24, 754, 24.0)), Vector((24, 650, 24.0))], 1.9, mats["neon_cyan"], col_base, sides=6)

    b.add_box("Apron_EQFrame", 32, 130, 708, 748, 22.8, 24.5, mats["neon_pink"], col_base, physics=False)
    b.add_box("Apron_EQBg", 35, 127, 711, 745, 23.2, 24.8, mats["stage_void"], col_base, physics=False)
    for i, (eh, em) in enumerate(zip([16, 28, 22, 30, 18, 26, 14], [mats["neon_cyan"], mats["neon_cyan"], mats["neon_green"], mats["neon_yellow"], mats["neon_gold"], mats["neon_pink"], mats["neon_pink"]])):
        bx0 = 40.0 + i * 12.0
        b.add_box(f"Apron_EQBar_{i+1}", bx0, bx0 + 8.5, 743.0 - eh, 743.0, 24.6, 26.0, em, col_base, physics=False)

    b.add_cylinder("Apron_CenterVinyl", CX_PLAY, 742.0, 23.0, 25.4, 13.5, mats["vinyl_black"], col_base, segments=20, physics=False)
    b.add_cylinder("Apron_CenterVinylLabel", CX_PLAY, 742.0, 25.0, 26.2, 6.2, mats["neon_gold"], col_base, segments=16, physics=False)

    b.add_box("Apron_SynthFrame", 252, 348, 708, 748, 22.8, 24.6, mats["neon_gold"], col_base, physics=False)
    build_piano_keyboard_strip(b, "Apron_SynthKeys", 256.0, 712.0, 8, 11.0, 32.0, 23.2, 25.2, 27.2, mats["ivory_key"], mats["neon_pink"], col_base)


def build_jazz_stage_backdrop(b, mats, col_back):
    b.add_box("JazzStage_BackWall", 18, 398, -28, -8, 30, 96, mats["stage_void"], col_back, physics=False)
    b.add_box("JazzStage_NeonFrame", 104, 312, -18, -8, 44, 92, mats["stage_purple"], col_back, bevel=1.0, physics=False)
    b.add_tube_along_points("JazzStage_MarqueeNeonRim", [Vector((106, -7, 46)), Vector((310, -7, 46)), Vector((310, -7, 90)), Vector((106, -7, 90)), Vector((106, -7, 46))], 1.9, mats["neon_cyan"], col_back, sides=6)
    build_neon_word_3d(b, "JazzStage_Word_JAZZ", "JAZZ", 208.0, -5.0, 51.0, 7.2, mats["neon_yellow"], col_back)

    # Torres de luces + bocinas de laton + barra superior de focos de escenario
    for tag, sx, nmat in [("Left", 48.0, mats["neon_pink"]), ("Right", 368.0, mats["neon_cyan"])]:
        b.add_box(f"JazzStage_LightTower_{tag}", sx - 16.0, sx + 16.0, -24, 18, 32, 102, mats["cabinet_slate"], col_back, bevel=1.0, physics=False)
        for lz in (48.0, 66.0, 84.0):
            b.add_cylinder(f"JazzStage_Spot_{tag}_{int(lz)}", sx, 19.0, lz - 4.0, lz + 4.0, 6.2, nmat, col_back, segments=14, physics=False)
        b.add_cone_frustum(f"JazzStage_BrassHorn_{tag}", sx, 4.0, 102.0, 120.0, 5.0, 13.5, mats["brass_gold"], col_back, segments=16, physics=False)
    b.add_tube_along_points("JazzStage_LightRigBar", [Vector((58, -4, 98)), Vector((358, -4, 98))], 1.8, mats["chrome"], col_back, sides=6)
    for fi, (fx, fm) in enumerate([(110, mats["neon_cyan"]), (158, mats["neon_pink"]), (208, mats["neon_yellow"]), (258, mats["neon_pink"]), (306, mats["neon_cyan"])]):
        add_flasher_dome(b, f"JazzStage_RigSpot_{fi}", fx, -4.0, 94.0, 4.4, mats["chrome"], fm, col_back)

    # Deflector curvo sup-izq + escudo neon + flasher
    arch_feed_pts = [(108.0, 28.0), (136.0, 18.0), (164.0, 14.0), (152.0, 44.0), (122.0, 50.0)]
    b.add_extruded_polygon("UpperArch_BumperFeed", arch_feed_pts, 0.0, 24.0, mats["stage_purple"], col_back, bevel=0.6, physics=True)
    add_plastic_shield(b, "UpperArch_FeedShield", arch_feed_pts, 24.0, mats["stage_cobalt"], mats["neon_cyan"], mats["chrome"], col_back, post_indices=[], dome_xy=(136.0, 32.0), dome_mat=mats["neon_pink"])

    # 3 Carriles Superiores Acorde Jazz (A-C-E)
    for idx, dx in enumerate([202.0, 238.0]):
        b.add_wall_segment(f"UpperLane_Divider_{idx+1}", dx, 46.0, dx, 72.0, 0.0, 21.0, 5.2, mats["chrome"], col_back, cap_posts=True, cap_mat=mats["neon_pink"], physics=True)
    for idx, (lx, lmat) in enumerate([(184.0, mats["neon_cyan"]), (220.0, mats["neon_yellow"]), (256.0, mats["neon_pink"])]):
        add_circle_insert(b, f"UpperLane_Insert_{idx+1}", lx, 59.0, 6.4, lmat, mats["stage_void"], col_back)


def build_jazz_playfield_art_dense(b, mats, col_art):
    b.add_box("Playfield_CenterStageBg", 34, 348, 128, 636, 0.0, 0.35, mats["stage_navy"], col_art, physics=False)
    # Rejilla synthwave sutil de club nocturno en el piso
    for gy in range(320, 620, 32):
        b.add_box(f"Playfield_GridH_{gy}", 36, 346, gy - 0.7, gy + 0.7, 0.32, 0.65, mats["stage_cobalt"], col_art, physics=False)
    for gx in range(70, 330, 40):
        b.add_box(f"Playfield_GridV_{gx}", gx - 0.7, gx + 0.7, 320, 620, 0.32, 0.65, mats["stage_cobalt"], col_art, physics=False)

    # 2 TECLADOS CRUZADOS EN X GIGANTES + VINILO CENTRAL MULTIANILLO (homenaje armas cruzadas Ref 1!)
    for tag, ang_deg, rim_m in [("Left", -34.0, mats["neon_cyan"]), ("Right", 34.0, mats["neon_pink"])]:
        ang = math.radians(ang_deg)
        cx, cy = CX_PLAY, 434.0
        add_oriented_box(b, f"CenterArt_CrossKeyRim_{tag}", cx, cy, 154.0, 32.0, 0.35, 1.0, ang, rim_m, col_art, bevel=0.2)
        add_oriented_box(b, f"CenterArt_CrossKeyBase_{tag}", cx, cy, 148.0, 27.0, 0.5, 1.3, ang, mats["stage_void"], col_art, bevel=0.2)
        ca, sa = math.cos(ang), math.sin(ang)
        for ki in range(12):
            off = -60.5 + ki * 11.0
            kx, ky = cx + off * ca, cy + off * sa
            add_oriented_box(b, f"CenterArt_CrossW_{tag}_{ki}", kx, ky, 9.4, 23.0, 1.2, 1.7, ang, mats["ivory_key"], col_art, bevel=0.1)
            if (ki % 7) in {0, 1, 3, 4, 5} and ki < 11:
                bx, by = cx + (off + 5.5) * ca + 5.0 * sa, cy + (off + 5.5) * sa - 5.0 * ca
                add_oriented_box(b, f"CenterArt_CrossB_{tag}_{ki}", bx, by, 5.2, 12.5, 1.6, 2.1, ang, mats["ebony_key"], col_art, bevel=0.1)

    mcx, mcy = CX_PLAY, 434.0
    b.add_cylinder("CenterMedallion_Vinyl", mcx, mcy, 1.2, 2.2, 36.0, mats["vinyl_black"], col_art, segments=32, physics=False)
    add_ring_flat("CenterMedallion_NeonRing", mcx, mcy, 35.0, 39.5, 1.4, 2.6, mats["neon_gold"], col_art, segs=32)
    add_ring_flat("CenterMedallion_Groove", mcx, mcy, 21.0, 24.0, 2.1, 2.6, mats["neon_cyan"], col_art, segs=28)
    b.add_cylinder("CenterMedallion_Label", mcx, mcy, 2.0, 2.8, 15.0, mats["neon_pink"], col_art, segments=24, physics=False)
    b.add_cylinder("CenterMedallion_Spindle", mcx, mcy, 2.6, 3.4, 3.2, mats["chrome"], col_art, segments=12, physics=False)

    # 2X-5X en formacion V escalonada + arco de 7 luces de ecualizador jazz!
    for dname, dx, dy, dmat in [("Mult_2X", CX_PLAY, 622.0, mats["neon_yellow"]), ("Mult_3X", CX_PLAY - 30.0, 598.0, mats["neon_cyan"]), ("Mult_4X", CX_PLAY + 30.0, 598.0, mats["neon_cyan"]), ("Mult_5X", CX_PLAY, 574.0, mats["neon_pink"])]:
        add_diamond_insert(dname, dx, dy, 16.5, 9.2, 0.0, dmat, mats["stage_void"], col_art, z_top=1.9)
    eq_arc_mats = [mats["neon_pink"], mats["neon_cyan"], mats["neon_green"], mats["neon_yellow"], mats["neon_gold"], mats["neon_cyan"], mats["neon_pink"]]
    for i, emat in enumerate(eq_arc_mats):
        ang = math.radians(212.0 + 116.0 * i / 6.0)
        add_circle_insert(b, f"JazzArc_LED_{i+1}", CX_PLAY + math.cos(ang) * 86.0, 602.0 + math.sin(ang) * 68.0, 6.8, emat, mats["stage_void"], col_art)

    # Pistas densas de inserts luminosos guiando los 4 tiros de rampa + bancos!
    add_shot_insert_trail(b, "Trail_R1", [(96.0, 364.0), (92.0, 342.0), (88.0, 322.0)], 7.2, [mats["neon_cyan"], mats["neon_white"], mats["neon_cyan"]], mats["stage_void"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R2", [(166.0, 346.0), (163.0, 324.0), (160.0, 304.0)], 7.4, [mats["neon_gold"], mats["neon_yellow"], mats["neon_pink"]], mats["stage_void"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R3", [(228.0, 346.0), (232.0, 324.0), (236.0, 304.0)], 7.4, [mats["neon_cyan"], mats["neon_pink"], mats["neon_yellow"]], mats["stage_void"], col_art, style="arrow")
    add_shot_insert_trail(b, "Trail_R4", [(278.0, 426.0), (284.0, 404.0), (290.0, 382.0)], 7.2, [mats["neon_pink"], mats["neon_yellow"], mats["neon_cyan"]], mats["stage_void"], col_art, style="arrow")
    add_tall_triangle_insert("ShotArrow_LeftBank", 86.0, 412.0, 22.0, 8.0, math.radians(-165), mats["neon_cyan"], mats["stage_void"], col_art)
    add_tall_triangle_insert("ShotArrow_RightBank", 296.0, 464.0, 22.0, 8.0, math.radians(-20), mats["neon_green"], mats["stage_void"], col_art)

    add_ring_flat("Encore_OuterRing", CX_PLAY, 686.0, 12.0, 16.5, 0.35, 1.4, mats["neon_cyan"], col_art, segs=24)
    b.add_cylinder("Encore_CoreGlow", CX_PLAY, 686.0, 0.4, 1.65, 12.0, mats["neon_pink"], col_art, segments=22, physics=False)


def build_jazz_mechs_balconies_and_targets(b, mats, col_walls, col_mechs):
    # === 1) CABINA ELEVADA DE VINILO DJ SUP-IZQ (Z=42..64) ===
    dj_pts = [(36.0, 88.0), (68.0, 68.0), (112.0, 80.0), (114.0, 134.0), (84.0, 152.0), (40.0, 138.0)]
    b.add_extruded_polygon("DJBooth_BalconyDeck", dj_pts, 40.0, 44.5, mats["stage_purple"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("DJBooth_NeonRail", [Vector((x, y, 48.0)) for (x, y) in dj_pts] + [Vector((dj_pts[0][0], dj_pts[0][1], 48.0))], 1.35, mats["neon_cyan"], col_mechs, sides=6)
    vx, vy, vz = 74.0, 110.0, 44.5
    b.add_cylinder("VinylTurntable_Platter", vx, vy, vz, vz + 4.2, 28.0, mats["vinyl_black"], col_mechs, segments=28, physics=False)
    add_ring_flat("VinylTurntable_NeonRim", vx, vy, 26.5, 30.0, vz + 2.0, vz + 5.0, mats["neon_cyan"], col_mechs, segs=28)
    add_ring_flat("VinylTurntable_Groove", vx, vy, 15.0, 18.0, vz + 4.0, vz + 4.8, mats["neon_pink"], col_mechs, segs=24)
    b.add_cylinder("VinylTurntable_Label", vx, vy, vz + 4.0, vz + 5.8, 11.0, mats["neon_gold"], col_mechs, segments=20, physics=False)
    b.add_tube_along_points("VinylTurntable_ToneArm", [Vector((vx - 22, vy - 20, vz + 8.5)), Vector((vx - 14, vy + 4, vz + 8.5)), Vector((vx - 4, vy + 12, vz + 6.5))], 1.4, mats["chrome"], col_mechs, sides=6)
    add_flasher_dome(b, "DJBooth_Flasher", vx + 26.0, vy - 24.0, 44.5, 4.8, mats["chrome"], mats["neon_pink"], col_mechs)

    # === 2) ESCENARIO ELEVADO DE PIANO VERTICAL JAZZ SUP-DER (Z=42..86) + MANIFOLD ===
    b.add_box("JazzStageDeck_Base", 268.0, 348.0, 48.0, 122.0, 42.0, 47.0, mats["stage_purple"], col_mechs, bevel=0.8, physics=False)
    b.add_tube_along_points("JazzStageDeck_NeonTrim", [Vector((268, 48, 48)), Vector((348, 48, 48)), Vector((348, 122, 48)), Vector((268, 122, 48)), Vector((268, 48, 48))], 1.4, mats["neon_gold"], col_mechs, sides=6)
    # Piano vertical neon sobre la plataforma elevada mirando al centro!
    b.add_box("MiniUpright_Body", 274.0, 338.0, 52.0, 82.0, 47.0, 82.0, mats["ebony_key"], col_mechs, bevel=0.8, physics=False)
    b.add_box("MiniUpright_NeonFront", 278.0, 334.0, 80.5, 83.5, 62.0, 78.0, mats["neon_pink"], col_mechs, physics=False)
    b.add_box("MiniUpright_Keybed", 272.0, 340.0, 82.0, 98.0, 54.0, 62.0, mats["stage_cobalt"], col_mechs, bevel=0.5, physics=False)
    build_piano_keyboard_strip(b, "MiniUpright_Keys", 276.0, 84.0, 9, 6.8, 12.5, 61.5, 64.5, 67.0, mats["ivory_key"], mats["ebony_key"], col_mechs)
    add_music_note_3d(b, "MiniUpright_TopNote", 300.0, 68.0, 82.5, 1.45, math.radians(-8), mats["neon_cyan"], col_mechs, double_beam=True)
    add_manifold_hub(b, "JazzRight_Manifold", 336.0, 146.0, 54.0, mats["gunmetal"], mats["chrome"], mats["neon_cyan"], mats["neon_pink"], col_mechs, angle_deg=-8.0)

    # === 3) 3 POP BUMPERS CIMBALES JAZZ EN CUADRANTE SUP-CENTRO-DER (Ref 1!) ===
    for bname, bx, by, gmat, cmat in [
        ("Bumper_CymbalHi", 200.0, 120.0, mats["neon_cyan"], mats["bumper_cap_gold"]),
        ("Bumper_CymbalCrash", 270.0, 116.0, mats["neon_pink"], mats["bumper_cap_pink"]),
        ("Bumper_CymbalRide", 234.0, 180.0, mats["neon_yellow"], mats["bumper_cap_gold"]),
    ]:
        b.build_pop_bumper(bname, bx, by, mats["bumper_skirt"], gmat, cmat, mats["chrome"], col_mechs, radius=16.0)
        add_ring_flat(f"{bname}_RimRing", bx, by, 11.0, 15.0, 24.4, 25.8, mats["brass_bright"], col_mechs, segs=18)

    # === 4) BANCOS LATERALES FLUSH CON ESCUDOS PLASTICOS NEON + FLASHERS ===
    left_bank = [(23.5, 342.0), (52.0, 368.0), (60.0, 456.0), (23.5, 488.0)]
    b.add_extruded_polygon("LeftSynthBank_Case", left_bank, 0.0, 21.0, mats["stage_purple"], col_walls, bevel=0.6, physics=True)
    add_plastic_shield(b, "LeftSynthBank_Shield", [(24.5, 346.0), (50.0, 370.0), (57.5, 454.0), (24.5, 484.0)], 21.2, mats["stage_cobalt"], mats["neon_cyan"], mats["chrome"], col_mechs, accent_mat=mats["neon_magenta"], post_indices=[1, 2], dome_xy=(38.0, 412.0), dome_mat=mats["neon_cyan"])
    for tname, tx, ty, bmat, gmat in [("Hazard_L1", 57.5, 378.0, mats["ivory_key"], mats["neon_cyan"]), ("Hazard_L2", 59.5, 400.0, mats["ebony_key"], mats["neon_pink"]), ("Hazard_L3", 61.5, 422.0, mats["ivory_key"], mats["neon_cyan"]), ("Hazard_L4", 63.5, 444.0, mats["ebony_key"], mats["neon_pink"])]:
        b.build_target_box(tname, tx, ty, 7.5, 15.5, math.radians(-5.0), bmat, gmat, col_mechs, h=19.0)

    right_bank = [(359.0, 414.0), (359.0, 504.0), (332.0, 488.0), (326.0, 428.0)]
    b.add_extruded_polygon("RightJazzBank_Case", right_bank, 0.0, 21.0, mats["stage_purple"], col_walls, bevel=0.6, physics=True)
    add_plastic_shield(b, "RightJazzBank_Shield", [(357.5, 418.0), (357.5, 500.0), (334.0, 485.0), (328.0, 430.0)], 21.2, mats["stage_cobalt"], mats["neon_pink"], mats["chrome"], col_mechs, post_indices=[2, 3], dome_xy=(346.0, 460.0), dome_mat=mats["neon_yellow"])
    for tname, tx, ty, bmat, gmat in [("Hazard_R1", 324.0, 438.0, mats["ivory_key"], mats["neon_green"]), ("Hazard_R2", 326.5, 460.0, mats["ebony_key"], mats["neon_yellow"]), ("Hazard_R3", 329.0, 482.0, mats["ivory_key"], mats["neon_green"])]:
        b.build_target_box(tname, tx, ty, 7.5, 15.5, math.radians(6.0), bmat, gmat, col_mechs, h=19.0)

    # Hombros superiores flush + Chest_Center_1..2 + flashers
    left_sh = [(23.5, 224.0), (38.0, 250.0), (38.0, 286.0), (23.5, 312.0)]
    b.add_extruded_polygon("LeftUpper_JazzShoulder", left_sh, 0.0, 21.0, mats["cabinet_slate"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "LeftUpper_Shield", left_sh, 21.2, mats["stage_purple"], mats["neon_cyan"], mats["chrome"], col_mechs, post_indices=[1, 2], dome_xy=(30.0, 268.0), dome_mat=mats["neon_pink"])
    b.build_target_box("Chest_Center_2", 40.5, 268.0, 7.0, 18.0, 0.0, mats["ivory_key"], mats["neon_cyan"], col_mechs, h=19.5)

    right_sh = [(359.0, 226.0), (359.0, 318.0), (344.0, 306.0), (346.0, 242.0)]
    b.add_extruded_polygon("RightUpper_JazzShoulder", right_sh, 0.0, 21.0, mats["cabinet_slate"], col_walls, bevel=0.5, physics=True)
    add_plastic_shield(b, "RightUpper_Shield", right_sh, 21.2, mats["stage_purple"], mats["neon_pink"], mats["chrome"], col_mechs, post_indices=[2, 3], dome_xy=(352.0, 272.0), dome_mat=mats["neon_cyan"])
    b.build_target_box("Chest_Center_1", 342.0, 274.0, 7.0, 18.0, math.radians(5.0), mats["ivory_key"], mats["neon_gold"], col_mechs, h=19.5)

    # 2 Spinners + Scoop Jazz
    b.add_mechanical_spinner("Spinner_JazzSolo", 124.0, 248.0, 22.0, 22.0, math.radians(6.0), mats["chrome"], mats["neon_pink"], col_mechs)
    b.add_mechanical_spinner("Spinner_StageLoop", 198.0, 248.0, 22.0, 22.0, math.radians(-4.0), mats["chrome"], mats["neon_cyan"], col_mechs)
    b.add_cone_frustum("Kickout_OuterRing", 124.0, 216.0, 0.4, 3.0, 14.0, 11.8, mats["neon_gold"], col_mechs, segments=22, physics=True)
    b.add_cylinder("Kickout_Hole", 124.0, 216.0, -8.0, 2.0, 10.2, mats["drain"], col_mechs, segments=20, physics=False)
    add_ring_flat("JazzScoop_NeonRing", 124.0, 216.0, 10.4, 13.4, 2.4, 3.8, mats["neon_cyan"], col_mechs, segs=22)


def build_4_ramps_and_5_wireforms_jazz(b, mats, col_ramps, col_rails):
    # === 1) R1: RAMPA ESPIRAL CROMADA IZQUIERDA (Ref 1!) -> CABINA VINILO (74,110) -> WIREFORM S-ZIG-ZAG ===
    r1_ramp = [(86.0, 308.0, 2.0), (80.0, 232.0, 26.0), (76.0, 166.0, 44.0), (74.0, 110.0, 52.0)]
    build_pro_ramp(b, "R1_ChromeVinylSpiralRamp", r1_ramp, mats["steel"], mats["stage_purple"], mats["neon_cyan"], mats["neon_cyan"], col_ramps, half_width=12.0, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["chrome"])
    r1_wire = [(62.0, 118.0, 51.0), (38.0, 174.0, 44.0), (32.0, 256.0, 36.0), (46.0, 336.0, 28.0), (34.0, 420.0, 21.0), (48.0, 484.0, 16.0), (75.0, 536.0, 11.0)]
    build_pro_wireform(b, "R1_LeftZigZagWireform", r1_wire, mats["chrome"], mats["steel"], mats["neon_cyan"], col_rails, stanchion_indices=[14, 28])

    # === 2) R2: RAMPA PUENTE AEREO JAZZ (Centro-Izq) -> ARCO SUPERIOR FRENTE A "JAZZ" (212,66) -> WIREFORM CRUZADO IZQ ===
    r2_ramp = [(160.0, 290.0, 2.0), (156.0, 218.0, 27.0), (154.0, 142.0, 48.0), (166.0, 76.0, 62.0), (212.0, 66.0, 66.0)]
    build_pro_ramp(b, "R2_JazzSkyLoopRamp", r2_ramp, mats["stage_purple"], mats["cabinet_black"], mats["neon_gold"], mats["neon_yellow"], col_ramps, half_width=11.5, wall_h=10.5, pillar_indices=[16, 26], pillar_mat=mats["brass_gold"])
    r2_wire = [(222.0, 68.0, 66.0), (242.0, 118.0, 62.0), (194.0, 196.0, 55.0), (126.0, 252.0, 47.0), (66.0, 304.0, 40.0), (50.0, 376.0, 33.0), (52.0, 452.0, 25.0), (75.0, 512.0, 17.5)]
    build_pro_wireform(b, "R2_CrossNeonWireform", r2_wire, mats["brass_gold"], mats["neon_yellow"], mats["chrome"], col_rails, stanchion_indices=[20, 42])

    # === 3) R3: RAMPA ARENA CIMBALES (Centro-Der) -> ESCENARIO PIANO VERTICAL (292,102) -> WIREFORM INTERNO DER ===
    r3_ramp = [(236.0, 292.0, 2.0), (254.0, 224.0, 27.0), (272.0, 160.0, 46.0), (292.0, 102.0, 58.0)]
    build_pro_ramp(b, "R3_CymbalArenaChute", r3_ramp, mats["stage_cobalt"], mats["cabinet_black"], mats["neon_cyan"], mats["neon_cyan"], col_ramps, half_width=11.5, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["chrome"], style="slats", slat_mat=mats["neon_cyan"])
    r3_wire = [(302.0, 108.0, 58.0), (336.0, 156.0, 56.0), (344.0, 252.0, 46.0), (344.0, 368.0, 34.0), (342.0, 458.0, 24.0), (320.0, 496.0, 19.5), (307.0, 514.0, 17.5)]
    build_pro_wireform(b, "R3_InnerRightChromeWire", r3_wire, mats["neon_cyan"], mats["chrome"], mats["steel"], col_rails, stanchion_indices=[16, 32])

    # === 4) R4: GRAN RAMPA-TECLADO VERTICAL ULTRA-LARGA DERECHA (2.5 OCTAVAS — icono Ref 1!) ===
    r4_ramp = [(294.0, 370.0, 2.0), (308.0, 286.0, 26.0), (322.0, 206.0, 44.0), (336.0, 134.0, 56.0)]
    build_pro_ramp(
        b, "R4_GiantKeyboardBladeRamp", r4_ramp, mats["cabinet_black"], mats["stage_purple"], mats["neon_pink"], mats["neon_pink"],
        col_ramps, half_width=12.8, wall_h=10.5, pillar_indices=[14, 24], pillar_mat=mats["brass_gold"],
        style="keyboard", key_white_mat=mats["ivory_key"], key_black_mat=mats["ebony_key"],
    )
    b.add_box("KeyboardBlade_CrownGuard", 316.0, 354.0, 118.0, 130.0, 54.0, 62.0, mats["brass_gold"], col_ramps, bevel=0.8, physics=False)
    b.add_cylinder("KeyboardBlade_CrownHandle", 336.0, 96.0, 55.0, 66.0, 11.0, mats["ebony_key"], col_ramps, segments=16, physics=False)
    add_ring_flat("KeyboardBlade_CrownNeon", 336.0, 96.0, 8.2, 12.4, 65.0, 67.4, mats["neon_gold"], col_ramps, segs=18)

    r4_wire = [(344.0, 140.0, 56.0), (355.0, 218.0, 47.0), (356.0, 322.0, 37.0), (354.0, 422.0, 27.0), (344.0, 478.0, 19.5), (322.0, 510.0, 14.0), (307.0, 536.0, 11.0)]
    build_pro_wireform(b, "R4_OuterRightNeonWire", r4_wire, mats["chrome"], mats["neon_pink"], mats["steel"], col_rails, stanchion_indices=[14, 30])

    # 5o wireform visual/VUK completando triple cascada derecha
    vuk_pts = [(124.0, 216.0, 2.0), (124.0, 160.0, -10.0), (294.0, 116.0, 46.0), (336.0, 224.0, 32.0), (338.0, 356.0, 24.0), (334.0, 458.0, 18.5), (307.0, 502.0, 15.0)]
    b.record_curve("R5_JazzScoopVUK_ToRightInlane", vuk_pts)
    build_pro_wireform(b, "R5_RightSubStackVisual", vuk_pts[3:], mats["gunmetal"], mats["neon_gold"], mats["steel"], col_rails, samples=7, hoop_step=8, record=False)

    b.add_sphere("Pinball_BladeRamp", 316.0, 246.0, 39.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_VinylLoop", 80.0, 196.0, 40.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_SkyBridge", 184.0, 72.0, 66.0, 9.5, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_06_piano_v2_jazz.py", niveles={"puente_jazz": 66.0, "escenario_upright": 58.0, "hoja_teclado": 56.0, "cabina_vinilo": 52.0})

    col_base = get_or_create_collection("01_Gabinete_y_Delantal")
    col_back = get_or_create_collection("02_Escenario_Jazz_y_Carriles")
    col_art = get_or_create_collection("03_Teclados_Cruzados_y_Vinilo")
    col_walls = get_or_create_collection("04_Paredes_y_Carril")
    col_mechs = get_or_create_collection("05_CabinaVinilo_PianoVertical_y_Cimbales")
    col_ramps = get_or_create_collection("06_4_Rampas_Jazz")
    col_rails = get_or_create_collection("07_5_Wireforms_Cromo")
    col_play = get_or_create_collection("08_Flippers_y_Bolas")
    col_studio = get_or_create_collection("09_Camara_y_Luces")

    build_cabinet_and_apron(b, mats, col_base)
    build_jazz_stage_backdrop(b, mats, col_back)
    build_jazz_playfield_art_dense(b, mats, col_art)
    theme_lower = {
        "wall": mats["stage_purple"], "rail_l": mats["neon_cyan"], "rail_r": mats["neon_pink"],
        "divider": mats["gunmetal"], "skill_led": mats["neon_cyan"], "chrome": mats["chrome"],
        "plunger_plate": mats["gunmetal"], "plunger_knob": mats["plunger_knob"], "spring": mats["chrome"],
        "out_led": mats["neon_pink"], "in_led": mats["neon_cyan"], "bezel": mats["stage_void"],
        "sling_body": mats["stage_purple"], "sling_plate": mats["stage_cobalt"], "sling_accent": mats["neon_magenta"],
        "sling_dome": mats["neon_yellow"], "flipper_rubber": mats["flipper_rubber"], "flipper_body": mats["flipper_body"],
        "center_post": mats["neon_yellow"],
    }
    build_standard_lower_playfield(b, theme_lower, col_walls, col_play)
    build_jazz_mechs_balconies_and_targets(b, mats, col_walls, col_mechs)
    build_4_ramps_and_5_wireforms_jazz(b, mats, col_ramps, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#ffffff", fill_hex="#d6e8ff", rim_hex="#ffd0f0")

    bundle = b.export_map_bundle(SCRIPT_DIR, "mapa_06_piano_v2_jazz")
    with open(bundle["json"], "r", encoding="utf-8") as f:
        datos = json.load(f)
    datos["zonas_interactivas"] = [
        {"id": "giant_keyboard_blade_glissando", "tipo": "glissando_ramp", "curva": "R4_GiantKeyboardBladeRamp", "curva_salida": "R4_OuterRightNeonWire", "mallas_animables": [f"R4_GiantKeyboardBladeRamp_WhiteKey_{i}" for i in range(15)], "descripcion": "Rampa-teclado vertical de 2.5 octavas: dispara solo de jazz iluminando 15 teclas en secuencia."},
        {"id": "vinyl_dj_turntable", "tipo": "spinning_turntable", "centro": {"x": 74.0, "y": 110.0, "z": 48.0}, "curva": "R1_ChromeVinylSpiralRamp", "mallas_animables": ["VinylTurntable_Platter", "VinylTurntable_Groove", "VinylTurntable_Label"], "descripcion": "Cabina elevada de vinilo DJ: gira con pulso cian y suelta la bola por el wireform S-zig-zag."},
        {"id": "jazz_sky_marquee_loop", "tipo": "skybridge_bonus", "curva": "R2_JazzSkyLoopRamp", "curva_salida": "R2_CrossNeonWireform", "mallas_animables": ["JazzStage_Word_JAZZ"], "descripcion": "Puente aereo frente al letrero JAZZ: dispara destello de escenario y baja por el cruce dorado."},
        {"id": "upright_jazz_stage", "tipo": "stage_lock", "curva": "R3_CymbalArenaChute", "curva_salida": "R3_InnerRightChromeWire", "mallas_animables": ["MiniUpright_NeonFront"], "descripcion": "Escenario elevado del piano vertical sup-der: carga Jazz Jam Multiball."},
    ]
    with open(bundle["json"], "w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print(f"ZONAS_INTERACTIVAS [v2_jazz Pro]: {len(datos['zonas_interactivas'])} zonas")


if __name__ == "__main__":
    main()
