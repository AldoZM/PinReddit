"""
Mapa 04: TEMPLO JUNGLA (PinReddit)
Inspiracion de layout: monumento/golem gigante en esquina arriba-derecha + puente de templo arriba-izq +
corkscrew izquierdo + riel diagonal largo cruzando al inlane derecho + arco solar central
(arquitectura tipo King Kong: Myth of Skull Island, tematica 100% original Endesga 32).

Uso:
  blender --background --factory-startup --python generar_mapa_04_templo.py
"""

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from mathutils import Vector
from pinball_base import (
    E32, MapBuilder, clear_scene, get_or_create_collection, make_mat,
)


def build_materials():
    return {
        "playfield": make_mat("T_Playfield", E32["darkteal"], metallic=0.05, roughness=0.58),
        "tile": make_mat("T_TileMoss", E32["darkgreen"], metallic=0.06, roughness=0.54),
        "lane_floor": make_mat("T_LaneFloor", "#102424", metallic=0.08, roughness=0.48),
        "drain": make_mat("T_Drain", "#0b1414", metallic=0.08, roughness=0.72),
        "cabinet_wood": make_mat("T_CabMahogany", E32["plum"], metallic=0.10, roughness=0.46),
        "cabinet_trim": make_mat("T_CabBronze", E32["mahogany"], metallic=0.50, roughness=0.38),
        "side_rail": make_mat("T_SideGold", E32["amber"], metallic=0.82, roughness=0.24),
        "wall_outer": make_mat("T_TempleStone", E32["mahogany"], metallic=0.12, roughness=0.56),
        "rail_top": make_mat("T_GoldTrim", E32["amber"], metallic=0.85, roughness=0.22),
        "dark_iron": make_mat("T_Obsidian", E32["void"], metallic=0.35, roughness=0.44),
        "steel": make_mat("T_AgedBronze", E32["wood"], metallic=0.72, roughness=0.32),
        "chrome": make_mat("T_Chrome", E32["chrome"], metallic=0.95, roughness=0.12),
        "copper": make_mat("T_Copper", E32["terracotta"], metallic=0.82, roughness=0.26),
        "stone_golem": make_mat("T_GolemStone", E32["slate"], metallic=0.18, roughness=0.52),
        "stone_sand": make_mat("T_Sandstone", E32["sand"], metallic=0.08, roughness=0.56),
        "moss_green": make_mat("T_Moss", E32["emerald"], metallic=0.05, roughness=0.62),
        "ramp_deck": make_mat("T_RampStone", E32["wood"], metallic=0.18, roughness=0.46),
        "ramp_wall": make_mat("T_RampVine", E32["darkgreen"], metallic=0.14, roughness=0.48),
        "amber_glow": make_mat("T_AmberGlow", E32["amber"], metallic=0.1, roughness=0.2, emission_hex=E32["amber"], emission_strength=2.5),
        "yellow_glow": make_mat("T_SunGlow", E32["yellow"], metallic=0.1, roughness=0.2, emission_hex=E32["yellow"], emission_strength=2.6),
        "green_glow": make_mat("T_EmeraldGlow", E32["green"], metallic=0.1, roughness=0.2, emission_hex=E32["green"], emission_strength=2.6),
        "fire_glow": make_mat("T_FireGlow", E32["orange"], metallic=0.1, roughness=0.2, emission_hex=E32["orange"], emission_strength=3.0),
        "red_glow": make_mat("T_RubyGlow", E32["red"], metallic=0.1, roughness=0.2, emission_hex=E32["red"], emission_strength=2.6),
        "cyan_glow": make_mat("T_RelicCyan", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.4),
        "led_glow": make_mat("T_LedGold", E32["yellow"], metallic=0.1, roughness=0.2, emission_hex=E32["yellow"], emission_strength=2.4),
        "inlane_glow": make_mat("T_Inlane", E32["green"], metallic=0.1, roughness=0.2, emission_hex=E32["green"], emission_strength=2.2),
        "outlane_glow": make_mat("T_Outlane", E32["red"], metallic=0.1, roughness=0.2, emission_hex=E32["red"], emission_strength=2.2),
        "slingshot_body": make_mat("T_Sling", E32["mahogany"], metallic=0.18, roughness=0.44),
        "flipper_rubber": make_mat("T_FlipRubber", E32["orange"], metallic=0.1, roughness=0.34),
        "flipper_body": make_mat("T_FlipCore", E32["cream"], metallic=0.12, roughness=0.26),
        "plunger_knob": make_mat("T_Plunger", E32["amber"], metallic=0.35, roughness=0.24),
        "bumper_skirt": make_mat("T_TikiSkirt", E32["wood"], metallic=0.22, roughness=0.42),
        "bumper_cap": make_mat("T_TikiCap", E32["plum"], metallic=0.20, roughness=0.38),
        "target_body": make_mat("T_TotemBody", E32["mahogany"], metallic=0.18, roughness=0.45),
    }


def build_temple_backboard(b, mats, col):
    """Piramide escalonada de jungla + enredaderas esmeralda + braseros de fuego."""
    b.add_box("Backboard_TempleBase", 12, 406, -30, -10, 42, 72, mats["wall_outer"], col, bevel=0.8, physics=False)
    # Escalones piramidales centrales
    b.add_box("Ziggurat_Tier1", 72, 346, -29, -11, 72, 86, mats["stone_sand"], col, bevel=0.6, physics=False)
    b.add_box("Ziggurat_Tier2", 124, 294, -28, -12, 86, 100, mats["wall_outer"], col, bevel=0.6, physics=False)
    b.add_box("Ziggurat_Apex", 168, 250, -27, -13, 100, 112, mats["side_rail"], col, bevel=0.6, physics=False)
    # Portal luminoso esmeralda en el centro del templo
    b.add_box("Temple_PortalFrame", 184, 234, -13, -7, 48, 82, mats["side_rail"], col, physics=False)
    b.add_box("Temple_PortalGlow", 192, 226, -11, -6, 52, 76, mats["green_glow"], col, physics=False)
    # Tiras de musgo colgando de la piramide
    for mx in (48, 96, 152, 266, 318, 368):
        b.add_box(f"Temple_Moss_{mx}", mx - 7, mx + 7, -11, -7, 54, 78, mats["moss_green"], col, physics=False)
    # Dos pilares de esquina con llamas vivas
    for tag, tx in [("Left", 22), ("Right", 396)]:
        b.add_box(f"TemplePillar_{tag}", tx - 12, tx + 12, -28, -8, 44, 88, mats["stone_sand"], col, bevel=0.8, physics=False)
        b.add_cone_frustum(f"TempleBrazier_{tag}", tx, -18, 88, 96, 7.0, 11.5, mats["side_rail"], col, segments=10, physics=False)
        b.add_cone_frustum(f"TempleFlame_{tag}", tx, -18, 95, 114, 8.5, 1.5, mats["fire_glow"], col, segments=10, physics=False)
        b.add_sphere(f"TempleFlameCore_{tag}", tx, -18, 99, 5.5, mats["yellow_glow"], col, segments=10, rings=6, physics=False)


def build_golem_boss_sculpt(b, mats, col):
    """
    Escultura 3D monumental del Golem Guardian en la esquina arriba-derecha (estilo Kong),
    con corona dorada, ojos de fuego y altar de blancos debajo de sus punos.
    """
    gx, gy = 302.0, 108.0
    # Base rocosa / pedestal del golem (solida para fisica)
    b.add_box("Golem_Pedestal", gx - 34, gx + 34, gy - 26, gy + 26, 0, 26, mats["stone_golem"], col, bevel=1.5, physics=True)
    b.add_roof("Golem_PedestalRoof", gx - 34, gx + 34, gy - 26, mats["stone_golem"], col, h=26.0)  # its flat top held the ball
    # Torso ancho y hombros inclinados hacia el tablero (elevado sobre la base)
    b.add_box("Golem_Torso", gx - 30, gx + 30, gy - 20, gy + 18, 26, 72, mats["stone_golem"], col, bevel=2.0, physics=False)
    b.add_box("Golem_ChestRune", gx - 14, gx + 14, gy + 16, gy + 22, 38, 58, mats["green_glow"], col, physics=False)
    # Hombros con musgo y hombreras doradas
    b.add_box("Golem_ShoulderL", gx - 42, gx - 24, gy - 16, gy + 18, 50, 76, mats["stone_golem"], col, bevel=1.6, physics=False)
    b.add_box("Golem_ShoulderR", gx + 24, gx + 42, gy - 16, gy + 18, 50, 76, mats["stone_golem"], col, bevel=1.6, physics=False)
    b.add_box("Golem_MossL", gx - 40, gx - 24, gy - 12, gy + 14, 74, 80, mats["moss_green"], col, physics=False)
    b.add_box("Golem_MossR", gx + 24, gx + 40, gy - 12, gy + 14, 74, 80, mats["moss_green"], col, physics=False)
    # Cabeza tallada + mandibula + ojos ardientes + corona dorada
    b.add_box("Golem_Head", gx - 20, gx + 20, gy - 12, gy + 24, 70, 102, mats["stone_golem"], col, bevel=1.8, physics=False)
    b.add_box("Golem_Brow", gx - 22, gx + 22, gy + 18, gy + 27, 88, 95, mats["dark_iron"], col, physics=False)
    b.add_box("Golem_EyeL", gx - 12, gx - 4, gy + 22, gy + 27, 82, 88, mats["fire_glow"], col, physics=False)
    b.add_box("Golem_EyeR", gx + 4, gx + 12, gy + 22, gy + 27, 82, 88, mats["fire_glow"], col, physics=False)
    b.add_box("Golem_Mouth", gx - 12, gx + 12, gy + 22, gy + 26, 73, 78, mats["amber_glow"], col, physics=False)
    b.add_box("Golem_Crown", gx - 18, gx + 18, gy - 8, gy + 22, 102, 110, mats["side_rail"], col, bevel=0.8, physics=False)
    # Dos punos de piedra al frente flanqueando el altar
    b.add_box("Golem_FistL", gx - 42, gx - 22, gy + 18, gy + 40, 18, 42, mats["stone_golem"], col, bevel=1.4, physics=True)
    b.add_box("Golem_FistR", gx + 22, gx + 42, gy + 18, gy + 40, 18, 42, mats["stone_golem"], col, bevel=1.4, physics=True)

    # 3 Blancos del Altar justo debajo de los punos del Golem (Chest_Center_1..3)
    for idx, tx in enumerate((gx - 14, gx, gx + 14)):
        b.build_target_box(f"Chest_Center_{idx+1}", tx, gy + 36, 11.5, 8.0, 0.0, mats["target_body"], mats["amber_glow"], col, h=19.0)


def build_temple_inserts(b, mats, col):
    """Medallon Solar + Portal del Templo + abanico de runas arriba de los flippers."""
    cx, cy = 200.0, 502.0
    b.add_cylinder("SunWheel_Outer", cx, cy, 0.2, 1.3, 46.0, mats["side_rail"], col, segments=28, physics=False)
    b.add_cylinder("SunWheel_Bed", cx, cy, 0.3, 1.6, 40.0, mats["playfield"], col, segments=28, physics=False)
    b.add_cylinder("SunWheel_Core", cx, cy, 0.5, 2.0, 18.0, mats["amber_glow"], col, segments=20, physics=False)
    # 7 gemas en abanico alrededor del arco solar (guino al arco de 7 circulos de Kong!)
    for k in range(7):
        ang = math.pi + (k / 6.0) * math.pi  # semicirculo mirando hacia arriba (-Y)
        gx = cx + math.cos(ang) * 56.0
        gy = cy + math.sin(ang) * 44.0
        gmat = mats["yellow_glow"] if k % 2 == 0 else mats["green_glow"]
        b.add_cylinder(f"TempleArc_GemBezel_{k+1}", gx, gy, 0.6, 1.8, 6.2, mats["side_rail"], col, segments=12, physics=False)
        b.add_cylinder(f"TempleArc_Gem_{k+1}", gx, gy, 0.8, 2.5, 4.4, gmat, col, segments=12, physics=False)

    # 5 tiros con flechas runicas
    shots = [
        ("LeftBridge", 98, 412, -math.pi * 0.56, mats["green_glow"]),
        ("CenterTiki", 158, 392, -math.pi * 0.52, mats["amber_glow"]),
        ("AltarRamp", 216, 390, -math.pi * 0.47, mats["yellow_glow"]),
        ("GolemBash", 268, 404, -math.pi * 0.43, mats["fire_glow"]),
        ("RightOrbit", 314, 430, -math.pi * 0.39, mats["cyan_glow"]),
    ]
    for tag, sx, sy, ang, gmat in shots:
        for step in range(2):
            px = sx + math.cos(ang) * (step * 22.0)
            py = sy + math.sin(ang) * (step * 22.0)
            b.add_arrow_insert(f"TempleShot_{tag}_{step+1}", px, py, ang, 10.5 - step * 1.2, gmat, mats["dark_iron"], col)


def build_temple_features(b, mats, col_walls, col_targets, col_levels, col_rails):
    # --- 1) Monumento Golem Guardian arriba-derecha ---
    build_golem_boss_sculpt(b, mats, col_targets)

    # --- 2) 3 Pop Bumpers Tiki arriba-centro-izquierda (separados >=68 px entre centros!) ---
    b.build_pop_bumper("Bumper_Tiki1", 136, 146, mats["bumper_skirt"], mats["green_glow"], mats["bumper_cap"], mats["side_rail"], col_targets, radius=18.0)
    b.build_pop_bumper("Bumper_Tiki2", 206, 138, mats["bumper_skirt"], mats["amber_glow"], mats["bumper_cap"], mats["side_rail"], col_targets, radius=18.0)
    b.build_pop_bumper("Bumper_Tiki3", 174, 206, mats["bumper_skirt"], mats["fire_glow"], mats["bumper_cap"], mats["side_rail"], col_targets, radius=18.0)

    # --- 3) Pilastra Totem del Corkscrew izquierdo + Spinner + Kickout Volcanico ---
    # Pilar totem en el centro de la espiral (elevado o rodeado limpio)
    b.add_cylinder("Totem_SpiralCore", 88, 286, 0.0, 68.0, 11.0, mats["stone_sand"], col_targets, segments=12, smooth=False, physics=True)
    b.add_cylinder("Totem_RingGlow", 88, 286, 54.0, 62.0, 12.2, mats["green_glow"], col_targets, segments=12, smooth=False, physics=False)
    b.add_cone_frustum("Totem_Cap", 88, 286, 68.0, 80.0, 13.0, 3.0, mats["side_rail"], col_targets, segments=10, smooth=False, physics=False)

    # Spinner del portal central-izquierdo
    b.add_mechanical_spinner("Spinner_TempleGate", 148, 308, 21.0, 24.0, 0.12, mats["side_rail"], mats["amber_glow"], col_targets)

    # Kickout Volcanico izquierdo-medio (accesible y despejado!)
    kx, ky = 78.0, 442.0
    b.add_cone_frustum("Kickout_OuterRing", kx, ky, 0.4, 3.2, 16.0, 13.5, mats["fire_glow"], col_targets, segments=20, physics=True)
    b.add_cylinder("Kickout_Hole", kx, ky, 0.2, 2.2, 11.0, mats["drain"], col_targets, segments=18, physics=False)

    # Blancos laterales Totem (Hazard_L1..3 y Hazard_R1..3)
    for idx, hy in enumerate((484, 510, 536)):
        b.build_target_box(f"Hazard_L{idx+1}", 30, hy, 9.0, 15.0, 0.0, mats["target_body"], mats["green_glow"], col_targets, h=18.0)
    for idx, hy in enumerate((382, 410, 438)):
        b.build_target_box(f"Hazard_R{idx+1}", 338, hy, 9.0, 16.0, 0.0, mats["target_body"], mats["amber_glow"], col_targets, h=18.0)
    # wedges over both banks: a ball falling on them slides back into play (was resting on the top target)
    b.add_bank_cap("Hazard_L_Cap", 23.5, 34.5, 476.5, mats["wall_outer"], col_walls)
    b.add_bank_cap("Hazard_R_Cap", 359.0, 333.5, 374.0, mats["wall_outer"], col_walls)

    # --- 4) RAMPA #1 (Puente Colgante de Jungla izq -> Arco superior -> Corkscrew izq -> Inlane Izq!) ---
    ramp_bridge_ctrl = [
        (104.0, 358.0, 2.0),
        (78.0, 248.0, 32.0),
        (76.0, 128.0, 62.0),
        (124.0, 68.0, 68.0),
        (192.0, 74.0, 66.0),
    ]
    b.build_elevated_ramp(
        "R1_TempleBridgeRamp", ramp_bridge_ctrl,
        deck_mat=mats["ramp_deck"], wall_mat=mats["ramp_wall"], trim_mat=mats["side_rail"], glow_mat=mats["green_glow"],
        col=col_levels, half_width=13.5, wall_h=11.0, pillar_indices=[14, 24, 32], pillar_mat=mats["stone_sand"],
    )
    # Traviesas de madera sobre el puente colgante norte (detalle visual caracteristico!)
    bridge_pts = b.catmull_rom_3d(ramp_bridge_ctrl[2:], samples_per_seg=6)
    for idx in range(1, len(bridge_pts), 2):
        p = bridge_pts[idx]
        b.add_box(f"Bridge_Plank_{idx}", p.x - 10, p.x + 10, p.y - 3.0, p.y + 3.0, p.z + 0.2, p.z + 1.4, mats["wall_outer"], col_levels, physics=False)

    # Return wire of the bridge: a hairpin behind the bridge, along the top arch and down the left wall to the
    # left inlane. It used to spiral around the Totem through the middle of the table; now nothing crosses the
    # center. Always downhill in rail energy (y toward the back costs 980/px, z gives 0.3 * G_NORMAL/px)
    cork_pts = [
        (192.0, 74.0, 65.0),
        (208.0, 62.0, 60.0),
        (200.0, 44.0, 53.0),
        (160.0, 34.0, 49.0),
        (110.0, 42.0, 46.0),
        (70.0, 66.0, 43.0),
        (46.0, 104.0, 40.0),
        (38.0, 160.0, 37.0),
        (38.0, 240.0, 33.0),
        (42.0, 320.0, 29.0),
        (46.0, 392.0, 26.0),
        (50.0, 475.0, 20.0),
        (75.0, 522.0, 16.0),
        (78.0, 560.0, 13.0),
    ]
    b.build_wireform_habitrail(
        "R1_JungleCorkscrew_ToInlane", cork_pts,
        rail_mat=mats["copper"], guard_mat=mats["side_rail"], hoop_mat=mats["steel"],
        col=col_rails, samples=5, hoop_step=6, stanchion_indices=[36, 48], stanchion_mat=mats["steel"],
    )

    # --- 5) RAMPA #2 (Rampa del Altar central-der -> curva suave -> RIEL DIAGONAL LARGO -> Inlane Der!) ---
    ramp_altar_ctrl = [
        (228.0, 348.0, 2.0),
        (246.0, 272.0, 28.0),
        (254.0, 206.0, 52.0),
        (236.0, 174.0, 59.0),
    ]
    b.build_elevated_ramp(
        "R2_GolemAltarRamp", ramp_altar_ctrl,
        deck_mat=mats["stone_sand"], wall_mat=mats["wall_outer"], trim_mat=mats["amber_glow"], glow_mat=mats["amber_glow"],
        col=col_levels, half_width=13.0, wall_h=11.0, pillar_indices=[12], pillar_mat=mats["stone_sand"],
    )

    # Return wire of the altar ramp: a falling hairpin at the top of the ramp, between Tiki bumper 2 and the
    # golem, that passes low and well in front of the altar targets (so the camera still sees them), then down
    # the right wall to the right inlane. It used to cross the middle of the table diagonally. Always downhill in rail energy
    diag_wf = [
        (236.0, 174.0, 58.0),
        (231.0, 160.0, 52.0),
        (240.0, 150.0, 47.0),
        (252.0, 164.0, 42.0),
        (266.0, 182.0, 34.0),
        (304.0, 186.0, 28.0),
        (324.0, 204.0, 26.0),
        (329.0, 250.0, 25.0),
        (331.0, 320.0, 23.0),
        (338.0, 400.0, 21.0),
        (336.0, 470.0, 18.0),
        (326.0, 520.0, 15.0),
        (322.0, 558.0, 13.0),
    ]
    b.build_wireform_habitrail(
        "R2_DiagonalCrossing_ToRightInlane", diag_wf,
        rail_mat=mats["chrome"], guard_mat=mats["amber_glow"], hoop_mat=mats["copper"],
        col=col_rails, samples=7, hoop_step=6, stanchion_indices=[42, 56], stanchion_mat=mats["steel"],
    )

    # Bola de muestra recorriendo el puente superior
    b.add_sphere("Pinball_BridgeRun", 142.0, 70.0, 77.0, 10.0, mats["chrome"], col_levels, segments=18, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_04_templo.py", niveles={"puente": 68.0, "altar": 60.0})

    col_base = get_or_create_collection("01_Gabinete_y_Piramide")
    col_inserts = get_or_create_collection("02_Inserts_ArcoSolar")
    col_walls = get_or_create_collection("03_Paredes_y_Carril")
    col_targets = get_or_create_collection("04_Golem_Tikis_y_Totem")
    col_levels = get_or_create_collection("05_Puente_y_RampaAltar")
    col_rails = get_or_create_collection("06_Corkscrew_y_RielDiagonal")
    col_play = get_or_create_collection("07_Flippers_y_Bolas")
    col_studio = get_or_create_collection("08_Camara_y_Luces")

    b.build_standard_cabinet_shell(mats, col_base)
    build_temple_backboard(b, mats, col_base)
    build_temple_inserts(b, mats, col_inserts)
    b.build_standard_walls_and_lower_playfield(mats, col_walls, col_play)
    build_temple_features(b, mats, col_walls, col_targets, col_levels, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#fff0cf", fill_hex="#a8ffbb", rim_hex="#ffbb88")

    b.export_map_bundle(SCRIPT_DIR, "mapa_04_templo")


if __name__ == "__main__":
    main()
