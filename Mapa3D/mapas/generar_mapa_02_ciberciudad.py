"""
Mapa 02: CIBER-CIUDAD NEON (PinReddit)
Inspiracion de layout: abanico radial limpio de 5 tiros + rampa metalica en U central +
rieles wireform apilados por el flanco derecho + skyline neon (arquitectura tipo John Wick,
tematica 100% original Endesga 32).

Uso:
  blender --background --factory-startup --python generar_mapa_02_ciberciudad.py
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
        "playfield": make_mat("C_Playfield", E32["void"], metallic=0.08, roughness=0.45),
        "tile": make_mat("C_Tile", E32["navy"], metallic=0.14, roughness=0.40),
        "lane_floor": make_mat("C_LaneFloor", "#100e1c", metallic=0.12, roughness=0.38),
        "drain": make_mat("C_Drain", "#090812", metallic=0.10, roughness=0.65),
        "cabinet_wood": make_mat("C_CabDark", E32["void"], metallic=0.22, roughness=0.34),
        "cabinet_trim": make_mat("C_CabTrim", E32["navy"], metallic=0.45, roughness=0.36),
        "side_rail": make_mat("C_SideRail", E32["cyan"], metallic=0.65, roughness=0.24, emission_hex=E32["blue"], emission_strength=0.6),
        "wall_outer": make_mat("C_WallSlate", E32["slate"], metallic=0.30, roughness=0.38),
        "rail_top": make_mat("C_RailPink", E32["hotpink"], metallic=0.35, roughness=0.25, emission_hex=E32["hotpink"], emission_strength=1.4),
        "dark_iron": make_mat("C_DarkMetal", E32["navy"], metallic=0.80, roughness=0.34),
        "steel": make_mat("C_Steel", E32["silver"], metallic=0.92, roughness=0.18),
        "chrome": make_mat("C_Chrome", E32["chrome"], metallic=0.98, roughness=0.08),
        "ramp_deck": make_mat("C_RampSteel", E32["steel"], metallic=0.82, roughness=0.22),
        "ramp_wall": make_mat("C_RampWall", E32["cobalt"], metallic=0.45, roughness=0.32),
        "cyan_glow": make_mat("C_CyanGlow", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.6),
        "pink_glow": make_mat("C_PinkGlow", E32["hotpink"], metallic=0.1, roughness=0.2, emission_hex=E32["hotpink"], emission_strength=2.6),
        "magenta_glow": make_mat("C_MagGlow", E32["magenta"], metallic=0.1, roughness=0.2, emission_hex=E32["magenta"], emission_strength=2.0),
        "amber_glow": make_mat("C_AmberGlow", E32["amber"], metallic=0.1, roughness=0.2, emission_hex=E32["amber"], emission_strength=2.4),
        "yellow_glow": make_mat("C_YellowGlow", E32["yellow"], metallic=0.1, roughness=0.2, emission_hex=E32["yellow"], emission_strength=2.4),
        "green_glow": make_mat("C_GreenGlow", E32["green"], metallic=0.1, roughness=0.2, emission_hex=E32["green"], emission_strength=2.2),
        "led_glow": make_mat("C_LedCyan", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.4),
        "inlane_glow": make_mat("C_Inlane", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.2),
        "outlane_glow": make_mat("C_Outlane", E32["hotpink"], metallic=0.1, roughness=0.2, emission_hex=E32["hotpink"], emission_strength=2.2),
        "slingshot_body": make_mat("C_Sling", E32["purple"], metallic=0.25, roughness=0.36),
        "flipper_rubber": make_mat("C_FlipRubber", E32["hotpink"], metallic=0.1, roughness=0.34),
        "flipper_body": make_mat("C_FlipCore", E32["white"], metallic=0.15, roughness=0.22),
        "plunger_knob": make_mat("C_Plunger", E32["hotpink"], metallic=0.25, roughness=0.22),
        "bumper_skirt": make_mat("C_BumperSkirt", E32["cobalt"], metallic=0.35, roughness=0.30),
        "bumper_cap": make_mat("C_BumperCap", E32["void"], metallic=0.45, roughness=0.24),
        "building_dark": make_mat("C_TowerDark", E32["navy"], metallic=0.28, roughness=0.42),
        "building_mid": make_mat("C_TowerMid", E32["slate"], metallic=0.32, roughness=0.38),
        "vault_body": make_mat("C_VaultBody", E32["purple"], metallic=0.40, roughness=0.32),
    }


def build_skyline_backboard(b, mats, col):
    """Skyline 3D de rascacielos ciberpunk con ventanas neon en el respaldo trasero."""
    b.add_box("Backboard_BaseWall", 12, 406, -30, -10, 42, 64, mats["building_dark"], col, physics=False)
    towers = [
        (22, 56, 94, mats["building_mid"], mats["cyan_glow"]),
        (60, 102, 82, mats["building_dark"], mats["pink_glow"]),
        (106, 150, 106, mats["building_mid"], mats["amber_glow"]),
        (156, 198, 86, mats["building_dark"], mats["cyan_glow"]),
        (202, 250, 112, mats["building_mid"], mats["pink_glow"]),
        (256, 298, 92, mats["building_dark"], mats["amber_glow"]),
        (304, 348, 102, mats["building_mid"], mats["cyan_glow"]),
        (354, 398, 88, mats["building_dark"], mats["pink_glow"]),
    ]
    for idx, (x0, x1, h, tmat, wmat) in enumerate(towers):
        b.add_box(f"Skyline_Tower_{idx+1}", x0, x1, -28, -11, 56, h, tmat, col, bevel=0.6, physics=False)
        # Borde neon en la azotea
        b.add_box(f"Skyline_RoofNeon_{idx+1}", x0 + 2, x1 - 2, -26, -10, h, h + 2.8, wmat, col, physics=False)
        # Franjas de ventanas iluminadas mirando al jugador
        for wz in range(64, h - 6, 12):
            b.add_box(f"Skyline_Win_{idx+1}_{wz}", x0 + 6, x1 - 6, -11.5, -9.0, wz, wz + 4.5, wmat, col, physics=False)
    # Antenas en las torres mas altas
    for ax, az in [(128, 108), (226, 114), (326, 104)]:
        b.add_cylinder(f"Skyline_Antenna_{ax}", ax, -19, az, az + 18, 1.4, mats["chrome"], col, segments=8, physics=False)
        b.add_sphere(f"Skyline_Beacon_{ax}", ax, -19, az + 19, 2.8, mats["pink_glow"], col, segments=10, rings=6, physics=False)


def build_cyber_inserts(b, mats, col):
    """Medallon holo-neon central + abanico limpio de 5 tiros radiales."""
    cx, cy = 200.0, 486.0
    b.add_cylinder("HoloRing_Outer", cx, cy, 0.2, 1.3, 52.0, mats["cyan_glow"], col, segments=32, physics=False)
    b.add_cylinder("HoloRing_Bed", cx, cy, 0.3, 1.6, 47.0, mats["playfield"], col, segments=32, physics=False)
    b.add_cylinder("HoloRing_Mid", cx, cy, 0.4, 1.9, 28.0, mats["pink_glow"], col, segments=28, physics=False)
    b.add_cylinder("HoloRing_Core", cx, cy, 0.5, 2.2, 23.0, mats["building_dark"], col, segments=28, physics=False)
    # 8 nodos de contratos alrededor del anillo
    for k in range(8):
        ang = k * math.pi / 4.0
        nx, ny = cx + math.cos(ang) * 37.5, cy + math.sin(ang) * 37.5
        gmat = mats["amber_glow"] if k % 2 == 0 else mats["cyan_glow"]
        b.add_cylinder(f"HoloNode_Bezel_{k+1}", nx, ny, 0.8, 2.0, 5.2, mats["chrome"], col, segments=12, physics=False)
        b.add_cylinder(f"HoloNode_Glow_{k+1}", nx, ny, 1.0, 2.6, 3.6, gmat, col, segments=12, physics=False)

    # 5 tiros en abanico radial (tipo John Wick: leibles de un vistazo desde los flippers!)
    fan_shots = [
        # (nombre, origen_x, origen_y, angulo_rad, color)
        ("LeftOrbit", 56, 430, -math.pi * 0.54, mats["green_glow"]),
        ("LeftRamp", 104, 412, -math.pi * 0.57, mats["cyan_glow"]),
        ("CenterVault", 152, 396, -math.pi * 0.53, mats["amber_glow"]),
        ("CenterRamp", 200, 390, -math.pi * 0.50, mats["pink_glow"]),
        ("RightRamp", 252, 404, -math.pi * 0.43, mats["cyan_glow"]),
        ("RightOrbit", 304, 424, -math.pi * 0.38, mats["yellow_glow"]),
    ]
    for tag, sx, sy, ang, gmat in fan_shots:
        for step in range(2):
            px = sx + math.cos(ang) * (step * 22.0)
            py = sy + math.sin(ang) * (step * 22.0)
            b.add_arrow_insert(f"ShotFan_{tag}_{step+1}", px, py, ang, 10.5 - step * 1.2, gmat, mats["dark_iron"], col)


def build_cyber_playfield_features(b, mats, col_walls, col_targets, col_levels, col_rails):
    # --- 1) Guia de orbita izquierda + Spinner mecanico ---
    # Deja canal amplio >=34 px entre Wall_Left (x=20) y este muro guia (x=64)
    b.add_wall_segment("Guide_LeftOrbit_Inner", 64, 240, 64, 340, 0, 24, 6.0, mats["wall_outer"], col_walls, cap_posts=True, cap_mat=mats["cyan_glow"])
    b.add_mechanical_spinner("Spinner_LeftOrbit", 42, 295, 21.0, 24.0, 0.0, mats["chrome"], mats["cyan_glow"], col_targets)
    # wedge from the guide to the top of R1's side walls (the game caps them in a V at about (84, 268)):
    # the ball rolls off toward the playfield instead of resting between the guide and the cap
    b.add_extruded_polygon("Guide_LeftOrbit_Wedge", [(66.0, 248.0), (88.0, 266.0), (74.0, 282.0), (66.0, 282.0)], 0.0, 22.0, mats["wall_outer"], col_walls, bevel=0.4, physics=True)

    # --- 2) Bolsillo de 3 Pop Bumpers Cyber arriba-izquierda (separacion >=68 px entre centros!) ---
    b.build_pop_bumper("Bumper_Cyber1", 108, 126, mats["bumper_skirt"], mats["cyan_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=18.0)
    b.build_pop_bumper("Bumper_Cyber2", 178, 114, mats["bumper_skirt"], mats["pink_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=18.0)
    b.build_pop_bumper("Bumper_Cyber3", 142, 184, mats["bumper_skirt"], mats["amber_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=18.0)

    # --- 3) Boveda / Banco central-izquierdo de 3 blancos (estilo caja de armas / contrato) ---
    # 8 px left of where it was: leaves a 22 px channel along R2's left wall (a 14 px slit held the ball)
    b.add_wall_segment("Vault_BackWall", 114, 250, 166, 236, 0, 26, 8.0, mats["vault_body"], col_walls, cap_posts=True, cap_mat=mats["amber_glow"])
    for idx, (tx, ty) in enumerate([(124, 262), (141, 257), (158, 252)]):
        b.build_target_box(f"Chest_Center_{idx+1}", tx, ty, 13.0, 8.0, -0.26, mats["vault_body"], mats["amber_glow"], col_targets, h=19.0)

    # --- 4) Torre Rascacielos / Jaula Multiball Lock arriba-derecha (x=276..314, y=165..220) ---
    # Bloque solido con inclinacion frontal y torre luminosa encima
    b.add_box("TowerLock_Base", 276, 314, 165, 220, 0, 44, mats["building_dark"], col_targets, bevel=1.2, physics=True)
    b.add_roof("TowerLock_BaseRoof", 276, 314, 165, mats["building_dark"], col_targets, h=44.0)  # its flat top held the ball
    b.add_box("TowerLock_Upper", 280, 310, 170, 215, 44, 86, mats["building_mid"], col_targets, bevel=1.0, physics=False)
    for tz in (52, 64, 76):
        b.add_box(f"TowerLock_Win_{tz}", 278, 312, 168, 217, tz, tz + 5.0, mats["amber_glow"], col_targets, physics=False)
    b.add_box("TowerLock_Crown", 284, 306, 174, 211, 86, 94, mats["pink_glow"], col_targets, physics=False)
    # 3 Blancos laterales a la izquierda del edificio (Hazard_R1..3)
    for idx, hy in enumerate((250, 276, 302)):
        b.build_target_box(f"Hazard_R{idx+1}", 334, hy, 9.0, 16.0, 0.0, mats["vault_body"], mats["pink_glow"], col_targets, h=18.0)

    # 3 Blancos en pared izquierda baja (Hazard_L1..3) + Medallas centrales
    for idx, hy in enumerate((455, 482, 509)):
        b.build_target_box(f"Hazard_L{idx+1}", 30, hy, 9.0, 16.0, 0.0, mats["vault_body"], mats["cyan_glow"], col_targets, h=18.0)
    # wedges over both banks: a ball falling on them slides back into play (was resting on the top target)
    b.add_bank_cap("Hazard_L_Cap", 23.5, 34.5, 447.0, mats["wall_outer"], col_walls)
    b.add_bank_cap("Hazard_R_Cap", 359.0, 329.5, 242.0, mats["wall_outer"], col_walls)

    # Kickout Cyber-Portal derecho (libre y accesible!)
    kx, ky = 320.0, 405.0
    b.add_cone_frustum("Kickout_OuterRing", kx, ky, 0.4, 3.0, 16.0, 13.5, mats["cyan_glow"], col_targets, segments=20, physics=True)
    b.add_cylinder("Kickout_Hole", kx, ky, 0.2, 2.2, 11.0, mats["drain"], col_targets, segments=18, physics=False)

    # --- 5) RAMPA #1 (Izquierda -> Domo Ciber -> Wireform perimetral izquierdo -> Inlane Izq) ---
    # Entrada en x=94, y=348 (>=70 px desde pared izquierda -> cero callejon estrecho!)
    ramp1_ctrl = [
        (96.0, 355.0, 2.0),
        (86.0, 280.0, 26.0),
        (76.0, 210.0, 48.0),
        (68.0, 162.0, 56.0),
    ]
    b.build_elevated_ramp(
        "R1_CyberLeftRamp", ramp1_ctrl,
        deck_mat=mats["ramp_deck"], wall_mat=mats["ramp_wall"], trim_mat=mats["cyan_glow"], glow_mat=mats["cyan_glow"],
        col=col_levels, half_width=13.0, wall_h=11.0, pillar_indices=[14, 22], pillar_mat=mats["chrome"],
    )
    # Domo Ciber en el giro superior izquierdo (estetica del domo cromado de John Wick!)
    b.add_sphere("CyberDome_Shell", 58.0, 146.0, 60.0, 18.0, mats["steel"], col_levels, segments=20, rings=12, physics=False)
    b.add_cylinder("CyberDome_NeonRing", 58.0, 146.0, 58.0, 63.0, 19.5, mats["pink_glow"], col_levels, segments=20, physics=False)

    # Wireform de regreso pegado al muro izquierdo -> entra limpio al INLANE izquierdo (x=78, dentro de x=62!)
    wf_left = [
        (68.0, 162.0, 55.0),
        (46.0, 215.0, 48.0),
        (42.0, 330.0, 38.0),
        (48.0, 448.0, 26.0),
        (76.0, 515.0, 18.0),
        (78.0, 560.0, 13.0),
    ]
    b.build_wireform_habitrail(
        "R1_LeftPerimeter_ToInlane", wf_left,
        rail_mat=mats["chrome"], guard_mat=mats["pink_glow"], hoop_mat=mats["steel"],
        col=col_rails, stanchion_indices=[10, 24], stanchion_mat=mats["chrome"],
    )

    # --- 6) RAMPA #2 (ICÓNICA RAMPA METÁLICA EN U CENTRAL -> WIREFORM APILADO DERECHO!) ---
    # Sube recto por el centro y gira en U limpia arriba-centro hacia la pila de rieles derecha!
    ramp_u_ctrl = [
        (200.0, 336.0, 2.0),
        (202.0, 248.0, 30.0),
        (208.0, 145.0, 60.0),
        (235.0, 74.0, 68.0),
        (285.0, 68.0, 66.0),
        (328.0, 108.0, 60.0),
        (342.0, 175.0, 56.0),
    ]
    b.build_elevated_ramp(
        "R2_CenterUTurnRamp", ramp_u_ctrl,
        deck_mat=mats["chrome"], wall_mat=mats["building_mid"], trim_mat=mats["pink_glow"], glow_mat=mats["pink_glow"],
        col=col_levels, half_width=13.5, wall_h=12.0, pillar_indices=[16, 30, 42], pillar_mat=mats["chrome"],
    )

    # Wireform superior derecho (apilado pegado al divisor x=346 -> centro 100% despejado!)
    wf_right_top = [
        (342.0, 175.0, 55.0),
        (346.0, 285.0, 46.0),
        (346.0, 415.0, 32.0),
        (338.0, 495.0, 20.0),
        (322.0, 540.0, 13.0),
    ]
    b.build_wireform_habitrail(
        "R2_RightStackTop_ToInlane", wf_right_top,
        rail_mat=mats["chrome"], guard_mat=mats["cyan_glow"], hoop_mat=mats["steel"],
        col=col_rails, stanchion_indices=[8, 18], stanchion_mat=mats["chrome"],
    )

    # --- 7) RAMPA #3 (Derecha corta -> sube a la Torre -> Wireform inferior derecho) ---
    ramp_r_ctrl = [
        (256.0, 352.0, 2.0),
        (274.0, 290.0, 24.0),
        (298.0, 236.0, 40.0),
        (326.0, 232.0, 40.0),
    ]
    b.build_elevated_ramp(
        "R3_RightTowerRamp", ramp_r_ctrl,
        deck_mat=mats["ramp_deck"], wall_mat=mats["ramp_wall"], trim_mat=mats["amber_glow"], glow_mat=mats["amber_glow"],
        col=col_levels, half_width=12.5, wall_h=10.5, pillar_indices=[14], pillar_mat=mats["chrome"],
    )
    wf_right_low = [
        (326.0, 232.0, 39.0),
        (332.0, 330.0, 32.0),
        (334.0, 435.0, 22.0),
        (322.0, 535.0, 12.0),
    ]
    b.build_wireform_habitrail(
        "R3_RightStackLow_ToInlane", wf_right_low,
        rail_mat=mats["chrome"], guard_mat=mats["amber_glow"], hoop_mat=mats["dark_iron"],
        col=col_rails, stanchion_indices=[10], stanchion_mat=mats["chrome"],
    )

    # Bolas de muestra en niveles elevados (se ocultan automaticamente en juegoGemini.js por prefijo Pinball_)
    b.add_sphere("Pinball_UTurnApex", 258.0, 68.0, 77.0, 10.0, mats["chrome"], col_levels, segments=18, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_02_ciberciudad.py", niveles={"rampa_u": 68.0, "torre": 40.0})

    col_base = get_or_create_collection("01_Gabinete_y_Skyline")
    col_inserts = get_or_create_collection("02_Inserts_HoloFan")
    col_walls = get_or_create_collection("03_Paredes_y_Carril")
    col_targets = get_or_create_collection("04_Bumpers_y_Torre")
    col_levels = get_or_create_collection("05_Rampas_Metalicas")
    col_rails = get_or_create_collection("06_Wireforms_Apilados")
    col_play = get_or_create_collection("07_Flippers_y_Bolas")
    col_studio = get_or_create_collection("08_Camara_y_Luces")

    b.build_standard_cabinet_shell(mats, col_base)
    build_skyline_backboard(b, mats, col_base)
    build_cyber_inserts(b, mats, col_inserts)
    b.build_standard_walls_and_lower_playfield(mats, col_walls, col_play)
    build_cyber_playfield_features(b, mats, col_walls, col_targets, col_levels, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#e8f6ff", fill_hex="#ff99cc", rim_hex="#66eeff")

    b.export_map_bundle(SCRIPT_DIR, "mapa_02_ciberciudad")


if __name__ == "__main__":
    main()
