"""
Mapa 03: ESTACION ESPACIAL RETRO (PinReddit)
Inspiracion de layout: doble wireform exterior simetrico + esfera espacial arriba-izq +
espiral helicoidal izquierda + crucero flotante arriba-centro + rampa metalica larga derecha
(arquitectura tipo Star Wars: Fall of the Empire, tematica 100% original Endesga 32).

Uso:
  blender --background --factory-startup --python generar_mapa_03_espacio.py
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
        "playfield": make_mat("S_Playfield", E32["void"], metallic=0.10, roughness=0.48),
        "tile": make_mat("S_Tile", E32["navy"], metallic=0.16, roughness=0.44),
        "lane_floor": make_mat("S_LaneFloor", "#0d1222", metallic=0.14, roughness=0.38),
        "drain": make_mat("S_Drain", "#080a14", metallic=0.10, roughness=0.68),
        "cabinet_wood": make_mat("S_CabHull", E32["navy"], metallic=0.35, roughness=0.36),
        "cabinet_trim": make_mat("S_CabTrim", E32["slate"], metallic=0.55, roughness=0.34),
        "side_rail": make_mat("S_SideRail", E32["chrome"], metallic=0.92, roughness=0.16),
        "wall_outer": make_mat("S_WallHull", E32["slate"], metallic=0.42, roughness=0.34),
        "rail_top": make_mat("S_RailCyan", E32["cyan"], metallic=0.40, roughness=0.22, emission_hex=E32["cyan"], emission_strength=1.5),
        "dark_iron": make_mat("S_DarkHull", E32["navy"], metallic=0.82, roughness=0.34),
        "steel": make_mat("S_Steel", E32["silver"], metallic=0.92, roughness=0.18),
        "chrome": make_mat("S_Chrome", E32["chrome"], metallic=0.98, roughness=0.08),
        "ramp_deck": make_mat("S_RampChrome", E32["chrome"], metallic=0.90, roughness=0.16),
        "ramp_wall": make_mat("S_RampSide", E32["steel"], metallic=0.72, roughness=0.26),
        "cyan_glow": make_mat("S_LaserCyan", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.8),
        "blue_glow": make_mat("S_HoloBlue", E32["blue"], metallic=0.1, roughness=0.2, emission_hex=E32["blue"], emission_strength=2.2),
        "red_glow": make_mat("S_LaserRed", E32["red"], metallic=0.1, roughness=0.2, emission_hex=E32["red"], emission_strength=2.8),
        "amber_glow": make_mat("S_ThrustAmber", E32["amber"], metallic=0.1, roughness=0.2, emission_hex=E32["amber"], emission_strength=2.5),
        "yellow_glow": make_mat("S_StarYellow", E32["yellow"], metallic=0.1, roughness=0.2, emission_hex=E32["yellow"], emission_strength=2.4),
        "green_glow": make_mat("S_RadarGreen", E32["green"], metallic=0.1, roughness=0.2, emission_hex=E32["green"], emission_strength=2.4),
        "led_glow": make_mat("S_LedBlue", E32["cyan"], metallic=0.1, roughness=0.2, emission_hex=E32["cyan"], emission_strength=2.4),
        "inlane_glow": make_mat("S_Inlane", E32["green"], metallic=0.1, roughness=0.2, emission_hex=E32["green"], emission_strength=2.2),
        "outlane_glow": make_mat("S_Outlane", E32["red"], metallic=0.1, roughness=0.2, emission_hex=E32["red"], emission_strength=2.2),
        "slingshot_body": make_mat("S_Sling", E32["cobalt"], metallic=0.32, roughness=0.34),
        "flipper_rubber": make_mat("S_FlipRubber", E32["red"], metallic=0.1, roughness=0.34),
        "flipper_body": make_mat("S_FlipCore", E32["white"], metallic=0.15, roughness=0.22),
        "plunger_knob": make_mat("S_Plunger", E32["cyan"], metallic=0.28, roughness=0.22),
        "bumper_skirt": make_mat("S_BumperSkirt", E32["steel"], metallic=0.60, roughness=0.26),
        "bumper_cap": make_mat("S_BumperCap", E32["navy"], metallic=0.45, roughness=0.26),
        "sphere_hull": make_mat("S_SphereHull", E32["silver"], metallic=0.72, roughness=0.28),
        "cruiser_hull": make_mat("S_CruiserHull", E32["chrome"], metallic=0.78, roughness=0.24),
        "target_body": make_mat("S_TargetBody", E32["navy"], metallic=0.42, roughness=0.32),
    }


def build_station_backboard(b, mats, col):
    """Puente de mando orbital en el respaldo trasero con ventanales, radar y propulsores."""
    b.add_box("Backboard_Bulkhead", 12, 406, -30, -10, 42, 82, mats["cabinet_trim"], col, bevel=1.0, physics=False)
    # 3 Ventanales panoramicos del puente espacial
    for idx, (vx, w, vmat) in enumerate([(92, 54, mats["cyan_glow"]), (209, 84, mats["blue_glow"]), (326, 54, mats["cyan_glow"])]):
        b.add_box(f"Bridge_Frame_{idx+1}", vx - w * 0.5 - 4, vx + w * 0.5 + 4, -13, -7, 50, 74, mats["dark_iron"], col, physics=False)
        b.add_box(f"Bridge_Window_{idx+1}", vx - w * 0.5, vx + w * 0.5, -11, -6, 53, 71, vmat, col, physics=False)
    # Torre de radar en esquina trasera izquierda + Antena parabolica
    b.add_cylinder("BackPylon_Left", 28, -20, 46, 98, 12.0, mats["steel"], col, segments=12, physics=False)
    b.add_cone_frustum("Radar_Dish", 28, -14, 98, 114, 4.0, 16.0, mats["chrome"], col, segments=14, physics=False)
    b.add_sphere("Radar_Tip", 28, -14, 115, 3.2, mats["red_glow"], col, segments=10, rings=6, physics=False)
    # Reactor / Torre de propulsores en esquina trasera derecha
    b.add_cylinder("BackPylon_Right", 390, -20, 46, 98, 12.0, mats["steel"], col, segments=12, physics=False)
    b.add_cylinder("Thruster_Core", 390, -20, 98, 108, 9.0, mats["amber_glow"], col, segments=12, physics=False)
    # Almena / barra superior de sensores
    b.add_box("Bridge_TopCrown", 70, 348, -26, -12, 82, 90, mats["steel"], col, bevel=0.8, physics=False)
    for lx in range(94, 330, 38):
        b.add_box(f"Bridge_SensorPip_{lx}", lx - 6, lx + 6, -13, -9, 84, 88, mats["amber_glow"], col, physics=False)


def build_space_inserts(b, mats, col):
    """Anillo de hiperespacio central + haces laser cruzados + 6 flechas radiales limpias."""
    cx, cy = 200.0, 492.0
    b.add_cylinder("HyperRing_Outer", cx, cy, 0.2, 1.3, 56.0, mats["blue_glow"], col, segments=36, physics=False)
    b.add_cylinder("HyperRing_Bed", cx, cy, 0.3, 1.6, 49.0, mats["playfield"], col, segments=36, physics=False)
    b.add_cylinder("HyperRing_Inner", cx, cy, 0.4, 1.9, 30.0, mats["cyan_glow"], col, segments=30, physics=False)
    b.add_cylinder("HyperRing_Core", cx, cy, 0.5, 2.2, 24.0, mats["cabinet_wood"], col, segments=28, physics=False)

    # Dos haces laser cruzados en X en el piso (guino visual al duelo central de la ref, 100% geometrico!)
    b.add_wall_segment("LaserInlay_Green", 162, 522, 236, 444, 0.6, 1.8, 4.2, mats["green_glow"], col, physics=False)
    b.add_wall_segment("LaserInlay_Red", 238, 522, 164, 444, 0.6, 1.8, 4.2, mats["red_glow"], col, physics=False)

    # 6 flechas en abanico radial apuntando a cada pista abierta
    fan = [
        ("LeftOrbit", 62, 428, -math.pi * 0.54, mats["cyan_glow"]),
        ("LeftSpiral", 108, 404, -math.pi * 0.56, mats["blue_glow"]),
        ("CenterLeft", 156, 388, -math.pi * 0.52, mats["green_glow"]),
        ("CenterCruiser", 202, 384, -math.pi * 0.50, mats["yellow_glow"]),
        ("RightRamp", 252, 396, -math.pi * 0.44, mats["amber_glow"]),
        ("RightOrbit", 302, 420, -math.pi * 0.39, mats["red_glow"]),
    ]
    for tag, sx, sy, ang, gmat in fan:
        for step in range(2):
            px = sx + math.cos(ang) * (step * 22.0)
            py = sy + math.sin(ang) * (step * 22.0)
            b.add_arrow_insert(f"SpaceFan_{tag}_{step+1}", px, py, ang, 10.5 - step * 1.2, gmat, mats["dark_iron"], col)


def build_space_features(b, mats, col_walls, col_targets, col_levels, col_rails):
    # --- 1) ESFERA ESPACIAL ACORAZADA (arriba-izquierda, elevada sobre el carril!) ---
    sx, sy, sz = 114.0, 102.0, 56.0
    b.add_sphere("OrbitalCore_Sphere", sx, sy, sz, 34.0, mats["sphere_hull"], col_levels, segments=24, rings=14, physics=False)
    # Trinchera ecuatorial luminosa cian
    b.add_cylinder("OrbitalCore_Trench", sx, sy, sz - 3.5, sz + 3.5, 35.2, mats["cyan_glow"], col_levels, segments=24, physics=False)
    # Plato deflector / lente superior
    b.add_cylinder("OrbitalCore_DishBezel", sx + 12.0, sy + 14.0, sz + 14.0, sz + 22.0, 11.5, mats["dark_iron"], col_levels, segments=16, physics=False)
    b.add_cylinder("OrbitalCore_DishGlow", sx + 12.0, sy + 14.0, sz + 21.5, sz + 24.0, 7.5, mats["green_glow"], col_levels, segments=16, physics=False)
    # Pilastra de soporte metida pegada al arco exterior (x=54, y=68 -> cero estorbo!)
    b.add_cylinder("OrbitalCore_Support", 66.0, 72.0, 0.0, sz - 10.0, 5.0, mats["dark_iron"], col_levels, segments=12, physics=True)

    # --- 2) CRUCERO ESTELAR FLOTANTE ARRIBA-CENTRO (elevado z=60, deja pasar la bola abajo!) ---
    cx, cy, cz = 200.0, 134.0, 62.0
    cruiser_hull = [
        (cx, cy - 30), (cx + 26, cy - 12), (cx + 28, cy + 16), (cx + 12, cy + 30),
        (cx - 12, cy + 30), (cx - 28, cy + 16), (cx - 26, cy - 12),
    ]
    b.add_extruded_polygon("StarCruiser_Hull", cruiser_hull, cz, cz + 11.0, mats["cruiser_hull"], col_levels, bevel=1.2, physics=False)
    b.add_cylinder("StarCruiser_Core", cx, cy + 2, cz + 11.0, cz + 16.0, 11.0, mats["steel"], col_levels, segments=16, physics=False)
    b.add_box("StarCruiser_Thruster", cx - 18, cx + 18, cy - 31, cy - 26, cz + 2.5, cz + 8.5, mats["cyan_glow"], col_levels, physics=False)
    b.add_box("StarCruiser_Cockpit", cx + 18, cx + 30, cy + 6, cy + 24, cz + 3.0, cz + 9.0, mats["amber_glow"], col_levels, physics=False)
    # Soporte trasero del crucero en la parte norte
    b.add_cylinder("StarCruiser_Pylon", cx, cy - 22, 0.0, cz, 3.8, mats["steel"], col_levels, segments=10, physics=True)

    # --- 3) Banco de 4 Blancos de Escudo bajo el Crucero + Spinner central ---
    b.add_wall_segment("ShieldBank_Back", 154, 212, 244, 212, 0, 22, 7.0, mats["wall_outer"], col_walls, cap_posts=True, cap_mat=mats["cyan_glow"])
    b.add_roof("ShieldBank_Roof", 150.5, 247.5, 208.5, mats["wall_outer"], col_walls, h=22.0)  # the wall's top was a shelf
    for idx, tx in enumerate((165, 188, 211, 234)):
        gmat = mats["cyan_glow"] if idx % 2 == 0 else mats["red_glow"]
        b.build_target_box(f"Chest_Center_{idx+1}", tx, 224, 15.0, 8.0, 0.0, mats["target_body"], gmat, col_targets, h=19.0)
    b.add_mechanical_spinner("Spinner_CenterGate", 198, 294, 21.0, 26.0, 0.0, mats["chrome"], mats["amber_glow"], col_targets)

    # --- 4) 3 Pop Bumpers Reactor arriba-derecha (despejados de R2_RightHyperRamp y separados >=66 px!) ---
    b.build_pop_bumper("Bumper_Reactor1", 232, 74, mats["bumper_skirt"], mats["cyan_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=17.0)
    b.build_pop_bumper("Bumper_Reactor2", 296, 84, mats["bumper_skirt"], mats["red_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=17.0)
    b.build_pop_bumper("Bumper_Reactor3", 264, 144, mats["bumper_skirt"], mats["amber_glow"], mats["bumper_cap"], mats["chrome"], col_targets, radius=17.0)

    # --- 5) Blancos laterales (Hazard_L1..3 y Hazard_R1..3) + Kickout Escape Pod ---
    for idx, hy in enumerate((456, 484, 512)):
        b.build_target_box(f"Hazard_L{idx+1}", 30, hy, 9.0, 16.0, 0.0, mats["target_body"], mats["cyan_glow"], col_targets, h=18.0)
        b.build_target_box(f"Hazard_R{idx+1}", 336, hy, 9.0, 16.0, 0.0, mats["target_body"], mats["red_glow"], col_targets, h=18.0)
    # wedges over both banks: a ball falling on them slides back into play (was resting on the top target)
    b.add_bank_cap("Hazard_L_Cap", 23.5, 34.5, 448.0, mats["wall_outer"], col_walls)
    b.add_bank_cap("Hazard_R_Cap", 359.0, 331.5, 448.0, mats["wall_outer"], col_walls)

    kx, ky = 318.0, 398.0
    b.add_cone_frustum("Kickout_OuterRing", kx, ky, 0.4, 3.2, 16.0, 13.5, mats["amber_glow"], col_targets, segments=20, physics=True)
    b.add_cylinder("Kickout_Hole", kx, ky, 0.2, 2.2, 11.0, mats["drain"], col_targets, segments=18, physics=False)

    # --- 6) RAMPA IZQUIERDA + ESPIRAL HELICOIDAL WIREFORM (iconica de Star Wars!) ---
    # Boca en x=92, y=352 (>=70 px del muro izq -> cero atoron!)
    ramp_l_ctrl = [
        (94.0, 355.0, 2.0),
        (88.0, 275.0, 28.0),
        (86.0, 198.0, 52.0),
        (106.0, 162.0, 62.0),
    ]
    b.build_elevated_ramp(
        "R1_LeftSphereRamp", ramp_l_ctrl,
        deck_mat=mats["ramp_deck"], wall_mat=mats["ramp_wall"], trim_mat=mats["cyan_glow"], glow_mat=mats["cyan_glow"],
        col=col_levels, half_width=13.0, wall_h=11.0, pillar_indices=[14], pillar_mat=mats["chrome"],
    )

    # Espiral helicoidal 3D (1.25 vueltas alrededor de (76, 224), bajando suavemente al wireform izq!)
    helix_pts = []
    h_cx, h_cy, h_r = 78.0, 224.0, 32.0
    steps = 15
    for i in range(steps):
        t = i / (steps - 1)
        ang = -math.pi * 0.35 + t * (2.35 * math.pi)
        hx = h_cx + math.cos(ang) * h_r
        hy = h_cy + math.sin(ang) * h_r
        hz = 62.0 - t * 28.0
        helix_pts.append((hx, hy, hz))
    # Empalme suave al riel perimetral izquierdo -> entra limpio al INLANE izquierdo (x=78, dentro de x=62!)
    helix_pts.extend([
        (44.0, 325.0, 30.0),
        (46.0, 445.0, 22.0),
        (74.0, 514.0, 16.0),
        (78.0, 560.0, 13.0),
    ])
    b.build_wireform_habitrail(
        "R1_LeftHelix_ToInlane", helix_pts,
        rail_mat=mats["chrome"], guard_mat=mats["cyan_glow"], hoop_mat=mats["steel"],
        col=col_rails, samples=5, hoop_step=6, stanchion_indices=[12, 48, 70], stanchion_mat=mats["chrome"],
    )

    # --- 7) RAMPA METALICA LARGA DERECHA + CURVA SUAVE -> WIREFORM EXTERIOR DERECHO ---
    ramp_r_ctrl = [
        (264.0, 354.0, 2.0),
        (288.0, 272.0, 28.0),
        (316.0, 185.0, 52.0),
        (324.0, 118.0, 64.0),
    ]
    b.build_elevated_ramp(
        "R2_RightHyperRamp", ramp_r_ctrl,
        deck_mat=mats["ramp_deck"], wall_mat=mats["ramp_wall"], trim_mat=mats["red_glow"], glow_mat=mats["amber_glow"],
        col=col_levels, half_width=13.5, wall_h=11.5, pillar_indices=[12, 22], pillar_mat=mats["chrome"],
    )

    # Curva suave en horquilla amplia arriba -> wireform abrazando el flanco x=346 -> INLANE derecho (x=322)
    wf_right = [
        (324.0, 118.0, 63.0),
        (338.0, 96.0, 62.0),
        (350.0, 132.0, 58.0),
        (348.0, 245.0, 44.0),
        (346.0, 385.0, 30.0),
        (336.0, 490.0, 20.0),
        (322.0, 558.0, 13.0),
    ]
    b.build_wireform_habitrail(
        "R2_RightPerimeter_ToInlane", wf_right,
        rail_mat=mats["chrome"], guard_mat=mats["red_glow"], hoop_mat=mats["steel"],
        col=col_rails, stanchion_indices=[14, 28], stanchion_mat=mats["chrome"],
    )

    # Bola de muestra recorriendo la espiral
    b.add_sphere("Pinball_HelixRun", 104.0, 236.0, 54.0, 10.0, mats["chrome"], col_levels, segments=18, rings=10, physics=False)


def main():
    clear_scene()
    mats = build_materials()
    b = MapBuilder("generar_mapa_03_espacio.py", niveles={"espiral": 62.0, "rampa_der": 66.0})

    col_base = get_or_create_collection("01_Gabinete_y_PuenteOrbital")
    col_inserts = get_or_create_collection("02_Inserts_Hiperespacio")
    col_walls = get_or_create_collection("03_Paredes_y_Carril")
    col_targets = get_or_create_collection("04_Bumpers_y_Escudos")
    col_levels = get_or_create_collection("05_Esfera_Crucero_y_Rampas")
    col_rails = get_or_create_collection("06_Wireforms_Simetricos")
    col_play = get_or_create_collection("07_Flippers_y_Bolas")
    col_studio = get_or_create_collection("08_Camara_y_Luces")

    b.build_standard_cabinet_shell(mats, col_base)
    build_station_backboard(b, mats, col_base)
    build_space_inserts(b, mats, col_inserts)
    b.build_standard_walls_and_lower_playfield(mats, col_walls, col_play)
    build_space_features(b, mats, col_walls, col_targets, col_levels, col_rails)
    b.setup_studio_and_cameras(col_studio, key_hex="#e6f2ff", fill_hex="#99ccff", rim_hex="#ff9988")

    b.export_map_bundle(SCRIPT_DIR, "mapa_03_espacio")


if __name__ == "__main__":
    main()
