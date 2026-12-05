"""
Zero-overlap V4 visual prototype preview for Mapa 06: Grand Piano expansion:
  - EVERY ramp, wireform, slide, and bumper has its own 100% exclusive X/Y lane (ZERO rail-on-rail
    overlap and ZERO rail-over-bumper overlap in top-down or 3/4 view!):
      * Left outer lane (x=34): R1_LeftStaffWireform
      * Left ramp lane (x=74..82): R1_TrebleSpiralRamp
      * Slide 1 (Cyan, Left): own lane (142,108) -> (112,130) -> (104,160) dropping into upper-left zone
      * Casa Violín (126,232): 100% unobstructed doorway (spinner removed from doorway!)
      * 3 Pop Bumpers arranged in an open triangle around Slide 2's landing zone:
          Bumper_Treble (152, 152), Bumper_Alto (220, 150), Bumper_Bass (188, 224)
      * Slide 2 (Gold/Crimson, Center): clean chute (188,118) -> (188,166) dropping right into the
        open center between the 3 bumpers (ZERO overlap with any bumper!)
      * ONE Unified Center Ramp (R2_GrandStageRamp): (228,296) -> (242,226) -> (246,158) -> (226,108)
        climbing straight to the 2nd-Floor Stage (Z=71)
      * Slide 3 (Pink/Purple, Right): glides under the Open Grand Piano Lid (286,106) and straight
        down the wide-open corridor between R2 and R4 ((288,162) -> (282,224) -> (276,274)),
        NEVER overlapping R4 or R4_RightKeyboardWireform!
      * Right ramp lane (x=304..340): R4_KeyboardFlankRamp (2-octave piano keys)
      * Right outer lane (x=350..356): R4_RightKeyboardWireform

Does NOT modify any file in Mapa3D/ or pindungeon-daily/. Outputs preview renders into scratch/.
"""
import math
import os
import sys

MAPAS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MAPAS_DIR)

import bpy
import bmesh
from mathutils import Vector

from pinball_base import E32, S, p2b, MapBuilder, clear_scene, get_or_create_collection, make_mat, create_mesh_obj
from piano_pro_kit import (
    CX_PLAY, add_ring_flat, add_music_note_3d, add_flasher_dome, add_shot_insert_trail,
    build_piano_keyboard_strip, build_pro_ramp, build_pro_wireform, build_standard_lower_playfield,
)
import generar_mapa_06_piano as base_piano


def catmull_rom_3d(ctrl, samples_per_seg=10):
    pts = [Vector(p) for p in ctrl]
    ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(samples_per_seg):
            t = j / samples_per_seg
            t2, t3 = t * t, t * t * t
            p = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(p)
    out.append(pts[-1].copy())
    return out


def remove_prefix(prefixes):
    for obj in list(bpy.data.objects):
        if any(obj.name.startswith(p) for p in prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)


def add_open_slide(b, name, ctrl_pts, deck_mat, wall_mat, rim_mat, col, half_w=8.2, wall_h=6.2, samples=12):
    pts = catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    bm_deck = bmesh.new()
    bm_l = bmesh.new()
    bm_r = bmesh.new()
    rim_l, rim_r = [], []
    n = len(pts)

    prev_d = prev_l = prev_r = None
    for i, p in enumerate(pts):
        tang = pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]
        side = Vector((-tang.y, tang.x, 0.0))
        if side.length < 1e-6:
            side = Vector((1.0, 0.0, 0.0))
        side.normalize()

        pl = p - side * half_w
        pr = p + side * half_w
        pl_o = p - side * (half_w + 1.6)
        pr_o = p + side * (half_w + 1.6)

        d_verts = [
            bm_deck.verts.new(p2b(pl.x, pl.y, p.z - 2.0)),
            bm_deck.verts.new(p2b(pr.x, pr.y, p.z - 2.0)),
            bm_deck.verts.new(p2b(pr.x, pr.y, p.z)),
            bm_deck.verts.new(p2b(pl.x, pl.y, p.z)),
        ]
        l_verts = [
            bm_l.verts.new(p2b(pl_o.x, pl_o.y, p.z - 2.0)),
            bm_l.verts.new(p2b(pl.x, pl.y, p.z - 2.0)),
            bm_l.verts.new(p2b(pl.x, pl.y, p.z + wall_h)),
            bm_l.verts.new(p2b(pl_o.x, pl_o.y, p.z + wall_h)),
        ]
        r_verts = [
            bm_r.verts.new(p2b(pr.x, pr.y, p.z - 2.0)),
            bm_r.verts.new(p2b(pr_o.x, pr_o.y, p.z - 2.0)),
            bm_r.verts.new(p2b(pr_o.x, pr_o.y, p.z + wall_h)),
            bm_r.verts.new(p2b(pr.x, pr.y, p.z + wall_h)),
        ]
        rim_l.append(Vector((pl_o.x, pl_o.y, p.z + wall_h + 0.6)))
        rim_r.append(Vector((pr_o.x, pr_o.y, p.z + wall_h + 0.6)))

        if prev_d is not None:
            for bm_cur, p_v, c_v in ((bm_deck, prev_d, d_verts), (bm_l, prev_l, l_verts), (bm_r, prev_r, r_verts)):
                for k in range(4):
                    kn = (k + 1) % 4
                    bm_cur.faces.new((p_v[k], p_v[kn], c_v[kn], c_v[k]))
        prev_d, prev_l, prev_r = d_verts, l_verts, r_verts

    for bm_cur, suf, mt in ((bm_deck, "Deck", deck_mat), (bm_l, "WallL", wall_mat), (bm_r, "WallR", wall_mat)):
        bmesh.ops.recalc_face_normals(bm_cur, faces=bm_cur.faces)
        create_mesh_obj(f"{name}_{suf}", bm_cur, mt, col, smooth=False)

    b.add_tube_along_points(f"{name}_RimL", rim_l, 1.3, rim_mat, col, sides=6)
    b.add_tube_along_points(f"{name}_RimR", rim_r, 1.3, rim_mat, col, sides=6)

    for k in range(3, len(pts) - 3, 6):
        p = pts[k]
        b.add_cylinder(f"{name}_Dot_{k}", p.x, p.y, p.z + 0.1, p.z + 1.0, 2.6, rim_mat, col, segments=8, physics=False)


def build_clean_non_overlapping_layout(b, mats, col_mechs, col_ramps, col_rails, col_new, col_art):
    # Replace old OrganLoft, old bumpers (repositioning cleanly around Slide 2), old spinners, old scoop & split R2/R3 trails
    remove_prefix([
        "OrganLoft_", "Trail_R2", "Trail_R3", "Spinner_",
        "Bumper_Treble", "Bumper_Alto", "Bumper_Bass",
        "Kickout_", "ResonanceScoop_",
    ])

    # 3 Pop Bumpers arranged cleanly in an OPEN triangle around Slide 2's landing pocket (188, 178) -> ZERO overlap!
    for bname, bx, by, gmat, cmat in [
        ("Bumper_Treble", 150.0, 152.0, mats["glow_gold"], mats["bumper_cap_gold"]),
        ("Bumper_Alto", 216.0, 148.0, mats["glow_pink"], mats["bumper_cap_red"]),
        ("Bumper_Bass", 186.0, 232.0, mats["glow_cyan"], mats["bumper_cap_gold"]),
    ]:
        b.build_pop_bumper(bname, bx, by, mats["bumper_skirt"], gmat, cmat, mats["chrome"], col_mechs, radius=15.0)
        add_ring_flat(f"{bname}_PianoHalo", bx, by, 9.5, 13.5, 24.4, 25.8, mats["ebony_gloss"], col_mechs, segs=18)

    # Clean unified center arrow trail pointing to the single Grand Center Ramp!
    add_shot_insert_trail(b, "Trail_CenterStage", [(218.0, 348.0), (224.0, 326.0), (228.0, 306.0)], 7.6,
                          [mats["glow_gold"], mats["glow_yellow"], mats["glow_red"]], mats["ebony_gloss"], col_art, style="arrow")

    # === 1) R1: RAMPA ESPIRAL IZQUIERDA (x=76..80) -> BALCON -> WIREFORM EXTERIOR IZQ (x=34) ===
    r1_ramp = [(80.0, 310.0, 2.0), (74.0, 234.0, 26.0), (72.0, 166.0, 44.0), (72.0, 110.0, 52.0)]
    build_pro_ramp(
        b, "R1_TrebleSpiralRamp", r1_ramp, mats["stage_cobalt"], mats["mahogany"], mats["brass_gold"], mats["glow_cyan"],
        col_ramps, half_width=11.0, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
    )
    r1_wire = [(60.0, 118.0, 51.0), (36.0, 184.0, 43.0), (34.0, 294.0, 33.0), (34.0, 412.0, 24.0), (42.0, 480.0, 17.5), (66.0, 512.0, 13.5), (75.0, 536.0, 11.0)]
    build_pro_wireform(b, "R1_LeftStaffWireform", r1_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[12, 26])

    # === 2) UNA SOLA GRAN RAMPA CENTRAL (R2_GrandStageRamp) -> SUBE LIMPIA AL 2o PISO (Z=71) ===
    r2_unified = [(230.0, 298.0, 2.0), (242.0, 228.0, 28.0), (246.0, 160.0, 52.0), (226.0, 106.0, 71.0)]
    build_pro_ramp(
        b, "R2_GrandStageRamp", r2_unified, mats["velvet_crimson"], mats["ebony_gloss"], mats["brass_bright"], mats["glow_gold"],
        col_ramps, half_width=11.5, wall_h=10.5, pillar_indices=[14, 24], pillar_mat=mats["brass_gold"],
        style="strings", string_mat=mats["brass_bright"],
    )

    # === 3) R4: RAMPA-TECLADO 2 OCTAVAS (Flanco Der, x=306..340) -> WIREFORM EXTERIOR DER (x=354) ===
    r4_ramp = [(304.0, 352.0, 2.0), (316.0, 278.0, 26.0), (328.0, 206.0, 44.0), (340.0, 146.0, 54.0)]
    build_pro_ramp(
        b, "R4_KeyboardFlankRamp", r4_ramp, mats["ebony_gloss"], mats["mahogany"], mats["brass_gold"], mats["glow_pink"],
        col_ramps, half_width=12.0, wall_h=10.5, pillar_indices=[14, 22], pillar_mat=mats["brass_gold"],
        style="keyboard", key_white_mat=mats["ivory_key"], key_black_mat=mats["ebony_gloss"],
    )
    r4_wire = [(348.0, 152.0, 54.0), (355.0, 224.0, 46.0), (356.0, 326.0, 36.0), (354.0, 424.0, 26.0), (344.0, 478.0, 19.0), (322.0, 510.0, 14.0), (307.0, 536.0, 11.0)]
    build_pro_wireform(b, "R4_RightKeyboardWireform", r4_wire, mats["chrome"], mats["brass_gold"], mats["steel"], col_rails, stanchion_indices=[14, 30])

    # === 4) PLATAFORMA DE 2o PISO ("PALCO DEL DIRECTOR", Z=72) CON 3 TOBOGANES 100% SEPARADOS ===
    stage_pts = [
        (134.0, 48.0), (168.0, 38.0), (222.0, 38.0), (254.0, 48.0),
        (258.0, 96.0), (238.0, 112.0), (192.0, 116.0), (146.0, 112.0), (130.0, 96.0),
    ]
    b.add_extruded_polygon("Stage2F_DeckBase", stage_pts, 67.5, 72.0, mats["mahogany"], col_new, bevel=0.8, physics=False)
    inner_pts = [(x * 0.88 + 194.0 * 0.12, y * 0.88 + 78.0 * 0.12) for (x, y) in stage_pts]
    b.add_extruded_polygon("Stage2F_VelvetCarpet", inner_pts, 71.8, 73.0, mats["royal_purple"], col_new, physics=False)
    b.add_tube_along_points("Stage2F_GoldRim", [Vector((x, y, 72.8)) for (x, y) in stage_pts] + [Vector((stage_pts[0][0], stage_pts[0][1], 72.8))], 1.5, mats["brass_bright"], col_new, sides=6)

    back_rail = [Vector((130, 96, 79.5)), Vector((134, 48, 79.5)), Vector((168, 38, 79.5)), Vector((222, 38, 79.5)), Vector((254, 48, 79.5)), Vector((258, 96, 79.5))]
    b.add_tube_along_points("Stage2F_BackRail", back_rail, 1.3, mats["brass_gold"], col_new, sides=6)
    for pi, (px, py) in enumerate([(136, 54), (252, 54), (134, 92), (254, 92)]):
        b.add_cylinder(f"Stage2F_Pillar_{pi}", px, py, 0.0, 67.5, 2.0, mats["brass_gold"], col_new, segments=10, physics=False)
        b.add_cylinder(f"Stage2F_RailPost_{pi}", px, py, 72.0, 80.0, 1.3, mats["brass_bright"], col_new, segments=8, physics=False)

    build_piano_keyboard_strip(b, "Stage2F_MiniKeys", 150.0, 44.0, 10, 8.8, 15.0, 72.5, 74.2, 75.6, mats["ivory_key"], mats["ebony_gloss"], col_new)

    # Central glowing golden diverter / selector turret
    b.add_cylinder("Stage2F_SelectorHub", 192.0, 78.0, 72.5, 78.5, 8.5, mats["brass_gold"], col_new, segments=18, physics=False)
    b.add_sphere("Stage2F_SelectorOrb", 192.0, 78.0, 80.5, 5.0, mats["glow_yellow"], col_new, segments=14, rings=8, physics=False)
    b.add_box("Stage2F_DiverterArm", 189.5, 194.5, 78.0, 96.0, 74.0, 79.0, mats["glow_cyan"], col_new, bevel=0.4, physics=False)
    b.add_sphere("Stage2F_SampleBall", 192.0, 94.0, 82.0, 9.0, mats["chrome"], col_new, segments=16, rings=10, physics=False)

    # 3 TOTALLY EXCLUSIVE, NON-OVERLAPPING SLIDES (ZERO rail-on-rail, ZERO rail-on-bumper!)
    gates = [
        # TOBOGÁN 1 (CIAN - IZQUIERDO): pasillo propio entre R1 (x=74) y Bumper_Treble (x=150) -> baja a la zona izquierda/Casa Violín!
        ("Slide1_Left", 144.0, 108.0, math.radians(-30), mats["glow_cyan"], mats["stage_cobalt"],
         [(144.0, 108.0, 71.0), (120.0, 122.0, 54.0), (108.0, 146.0, 34.0), (106.0, 174.0, 16.0)]),
        # TOBOGÁN 2 (ORO/ROJO - CENTRAL): cae exacto en el CENTRO ABIERTO entre los 3 Pop Bumpers (150,152 / 216,148 / 186,232)!
        ("Slide2_Center", 186.0, 114.0, 0.0, mats["glow_gold"], mats["velvet_crimson"],
         [(186.0, 114.0, 71.0), (186.0, 138.0, 50.0), (186.0, 162.0, 28.0), (186.0, 180.0, 14.0)]),
        # TOBOGÁN 3 (ROSA/MORADO - DERECHO): pasa bajo la tapa del Gran Piano (284,104) y baja por el corredor libre entre R2 (x=242) y R4 (x=316)!
        ("Slide3_Right", 244.0, 102.0, math.radians(26), mats["glow_pink"], mats["royal_purple"],
         [(244.0, 102.0, 71.0), (284.0, 104.0, 58.0), (288.0, 164.0, 42.0), (282.0, 228.0, 26.0), (274.0, 282.0, 12.0)]),
    ]
    for gname, gx, gy, gang, gglow, gdeck, spts in gates:
        ca, sa = math.cos(gang), math.sin(gang)
        for sgn, tag in ((-1, "L"), (1, "R")):
            px = gx + ca * (sgn * 10.5)
            py = gy + sa * (sgn * 10.5)
            b.add_cylinder(f"Stage2F_{gname}_Post{tag}", px, py, 72.0, 90.0, 2.1, mats["brass_gold"], col_new, segments=10, physics=False)
        arch_pts = [Vector((gx + ca * (-11.0 + 22.0 * k / 8), gy + sa * (-11.0 + 22.0 * k / 8), 89.0 + math.sin(math.pi * k / 8) * 6.0)) for k in range(9)]
        b.add_tube_along_points(f"Stage2F_{gname}_Arch", arch_pts, 2.0, gglow, col_new, sides=8)
        add_flasher_dome(b, f"Stage2F_{gname}_Beacon", gx, gy, 95.5, 3.5, mats["brass_gold"], gglow, col_new)
        add_open_slide(b, f"Stage2F_{gname}", spts, gdeck, mats["ebony_gloss"], gglow, col_new, half_w=8.0, wall_h=6.2, samples=10)

    # Landing zone glow rings on the playfield so players clearly see where each of the 3 slides drops!
    add_ring_flat("Slide1_LandingGlow", 106.0, 182.0, 7.0, 11.0, 0.5, 1.8, mats["glow_cyan"], col_art, segs=18)
    add_ring_flat("Slide2_LandingGlow", 186.0, 188.0, 7.0, 11.0, 0.5, 1.8, mats["glow_gold"], col_art, segs=18)
    add_ring_flat("Slide3_LandingGlow", 274.0, 290.0, 7.0, 11.0, 0.5, 1.8, mats["glow_pink"], col_art, segs=18)

    # Sample balls on the unified center ramp & keyboard ramp
    b.add_sphere("Pinball_CenterRamp", 242.0, 222.0, 38.0, 9.0, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)
    b.add_sphere("Pinball_KeyboardRamp", 320.0, 240.0, 39.0, 9.0, mats["chrome"], col_ramps, segments=16, rings=10, physics=False)


def build_violin_instrument_house(b, mats, col_new):
    """
    3D Musical Instrument House ("Casa Violín") cleanly positioned at (128, 240):
    100% unobstructed doorway facing flippers, clear of Slide 1 (ends y=174), clear of R1 (x=76),
    and clear of Bumper_Bass (186, 232 -> 58 px separation)!
    """
    cx, cy = 128.0, 242.0
    violin_wood = make_mat("P_ViolinSpruce", E32["terracotta"], metallic=0.08, roughness=0.26, emission_hex=E32["orange"], emission_strength=0.14)
    violin_dark = make_mat("P_ViolinMahogany", E32["mahogany"], metallic=0.10, roughness=0.30)

    violin_profile = [
        (cx - 20, cy + 19), (cx - 23, cy + 11), (cx - 19, cy + 2),
        (cx - 12.5, cy - 4),
        (cx - 18, cy - 12), (cx - 16, cy - 21), (cx - 8.5, cy - 26),
        (cx + 8.5, cy - 26), (cx + 16, cy - 21), (cx + 18, cy - 12),
        (cx + 12.5, cy - 4),
        (cx + 19, cy + 2), (cx + 23, cy + 11), (cx + 20, cy + 19),
        (cx + 11, cy + 23), (cx - 11, cy + 23),
    ]
    b.add_extruded_polygon("ViolinHouse_Body", violin_profile, 0.0, 31.0, violin_wood, col_new, bevel=0.9, physics=False)
    rim_top = [Vector((x, y, 31.6)) for (x, y) in violin_profile] + [Vector((violin_profile[0][0], violin_profile[0][1], 31.6))]
    b.add_tube_along_points("ViolinHouse_RoofPurfling", rim_top, 1.45, mats["brass_bright"], col_new, sides=6)

    roof_inner = [(cx + (x - cx) * 0.72, cy + (y - cy) * 0.72) for (x, y) in violin_profile]
    b.add_extruded_polygon("ViolinHouse_RoofDome", roof_inner, 31.0, 36.8, violin_dark, col_new, bevel=1.2, physics=False)

    # Front Arched Doorway (faces player flippers at y = 265, 100% open & clean!)
    b.add_box("ViolinHouse_DoorTunnel", cx - 10.5, cx + 10.5, cy + 17.0, cy + 25.5, 0.2, 20.5, mats["drain"], col_new, physics=False)
    door_arch = [Vector((cx + math.cos(math.pi - math.pi * k / 10) * 11.5, cy + 24.0, 14.0 + math.sin(math.pi * k / 10) * 10.2)) for k in range(11)]
    b.add_tube_along_points("ViolinHouse_DoorArchGold", door_arch, 2.0, mats["glow_gold"], col_new, sides=8)
    for sgn, tag in ((-1, "L"), (1, "R")):
        b.add_cylinder(f"ViolinHouse_DoorPost_{tag}", cx + sgn * 11.5, cy + 24.0, 0.0, 14.5, 2.0, mats["brass_gold"], col_new, segments=10, physics=False)
    add_ring_flat("ViolinHouse_DoorGlow", cx, cy + 27.0, 8.5, 13.0, 0.5, 2.0, mats["glow_yellow"], col_new, segs=20)

    # Glowing Amber F-Hole Windows + cozy front house windows
    for sgn, tag in ((-1, "L"), (1, "R")):
        f_pts = [
            Vector((cx + sgn * 10.0, cy + 8.0, 37.3)),
            Vector((cx + sgn * 12.4, cy + 1.0, 37.5)),
            Vector((cx + sgn * 9.5, cy - 7.5, 37.5)),
            Vector((cx + sgn * 11.8, cy - 13.0, 37.3)),
        ]
        b.add_tube_along_points(f"ViolinHouse_FHole_{tag}", f_pts, 1.75, mats["glow_yellow"], col_new, sides=6)
        b.add_sphere(f"ViolinHouse_FWindowDotA_{tag}", cx + sgn * 10.0, cy + 8.0, 37.5, 2.3, mats["glow_gold"], col_new, segments=10, rings=6, physics=False)
        b.add_sphere(f"ViolinHouse_FWindowDotB_{tag}", cx + sgn * 11.8, cy - 13.0, 37.5, 2.1, mats["glow_gold"], col_new, segments=10, rings=6, physics=False)
        b.add_box(f"ViolinHouse_FrontWindow_{tag}", cx + sgn * 15.5 - 3.0, cx + sgn * 15.5 + 3.0, cy + 15.0, cy + 22.0, 11.5, 22.0, mats["glow_yellow"], col_new, bevel=0.3, physics=False)

    # Bridge, Fingerboard, 4 Chrome Strings & Scroll Chimney Tower
    b.add_box("ViolinHouse_Bridge", cx - 9.0, cx + 9.0, cy + 1.0, cy + 3.8, 36.5, 41.8, mats["ivory_cream"], col_new, bevel=0.3, physics=False)
    b.add_box("ViolinHouse_Fingerboard", cx - 4.2, cx + 4.2, cy - 28.0, cy - 2.0, 37.0, 40.8, mats["ebony_gloss"], col_new, bevel=0.3, physics=False)
    b.add_box("ViolinHouse_NeckTower", cx - 3.8, cx + 3.8, cy - 31.0, cy - 23.0, 31.0, 56.0, violin_dark, col_new, bevel=0.4, physics=False)
    for pz in (44.0, 50.0):
        for sgn, tag in ((-1, "L"), (1, "R")):
            b.add_cylinder(f"ViolinHouse_Peg_{tag}_{int(pz)}", cx + sgn * 6.8, cy - 27.0, pz - 1.2, pz + 1.2, 1.7, mats["brass_bright"], col_new, segments=8, physics=False)
    scroll_pts = [Vector((cx, cy - 27.0 + math.cos(a) * (4.4 - a * 0.42), 59.0 + math.sin(a) * (4.4 - a * 0.42))) for a in [k * 0.45 for k in range(12)]]
    b.add_tube_along_points("ViolinHouse_Scroll", scroll_pts, 1.8, mats["brass_bright"], col_new, sides=8)
    for si in range(4):
        sx = cx - 3.3 + si * 2.2
        b.add_tube_along_points(f"ViolinHouse_String_{si+1}", [Vector((sx, cy + 13.0, 37.4)), Vector((sx, cy + 2.4, 42.2)), Vector((sx, cy - 26.0, 51.0))], 0.55, mats["chrome"], col_new, sides=5)

    # Glowing Sheet Music Sign ("Partitura") perched cleanly on the rear scroll tower
    b.add_box("ViolinHouse_SheetFrame", cx - 15.0, cx + 15.0, cy - 22.5, cy - 18.8, 43.0, 59.0, mats["glow_gold"], col_new, bevel=0.3, physics=False)
    b.add_box("ViolinHouse_SheetPaper", cx - 13.8, cx + 13.8, cy - 22.0, cy - 18.4, 44.2, 57.8, mats["ivory_cream"], col_new, bevel=0.2, physics=False)
    for lz in (47.0, 49.8, 52.6, 55.4):
        b.add_box(f"ViolinHouse_SheetLine_{int(lz*10)}", cx - 11.2, cx + 11.2, cy - 18.5, cy - 17.9, lz, lz + 0.7, mats["ebony_gloss"], col_new, physics=False)
    add_music_note_3d(b, "ViolinHouse_FloatNote", cx - 5.5, cy - 16.5, 50.5, 1.25, 0.0, mats["glow_cyan"], col_new, double_beam=True)


def render_camera(name, loc, target, ortho_scale, filepath, res_x=960, res_y=1200):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.filepath = filepath
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    mats = base_piano.build_materials()
    b = MapBuilder("preview_piano_v4_zero_overlap.py")

    col_base = get_or_create_collection("01_Gabinete_y_Delantal")
    col_back = get_or_create_collection("02_Organo_y_Carriles")
    col_art = get_or_create_collection("03_Tablero_Piano_e_Inserts")
    col_walls = get_or_create_collection("04_Paredes_y_Carril")
    col_mechs = get_or_create_collection("05_GranPiano_Balcones_y_Mecanismos")
    col_ramps = get_or_create_collection("06_3_Rampas_Limpias")
    col_rails = get_or_create_collection("07_Wireforms")
    col_play = get_or_create_collection("08_Flippers_y_Bolas")
    col_new = get_or_create_collection("09_PROPUESTA_2PISO_Y_CASAVIOLIN")
    col_studio = get_or_create_collection("10_Camara_y_Luces")

    base_piano.build_cabinet_and_apron(b, mats, col_base)
    base_piano.build_concert_organ_backdrop(b, mats, col_back)
    base_piano.build_playfield_piano_art_dense(b, mats, col_art)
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
    base_piano.build_mechs_bumpers_plastics_and_targets(b, mats, col_walls, col_mechs)

    build_clean_non_overlapping_layout(b, mats, col_mechs, col_ramps, col_rails, col_new, col_art)
    build_violin_instrument_house(b, mats, col_new)

    b.setup_studio_and_cameras(col_studio, key_hex="#fff4dc", fill_hex="#d4e6ff", rim_hex="#ffe2b0")

    render_camera("Cam_Hero", loc=(0.0, -4.3, 4.9), target=(0.0, -0.15, 0.15), ortho_scale=None,
                  filepath=os.path.join(OUT_DIR, "preview_v4_hero.png"), res_x=720, res_y=1200)
    render_camera("Cam_Closeup", loc=(-0.38, -1.75, 2.25), target=(-0.02, 0.88, 0.25), ortho_scale=None,
                  filepath=os.path.join(OUT_DIR, "preview_v4_closeup.png"), res_x=960, res_y=840)
    render_camera("Cam_TopDown", loc=(0.0, 0.0, 6.0), target=(0.0, 0.0, 0.0), ortho_scale=4.3,
                  filepath=os.path.join(OUT_DIR, "preview_v4_topdown.png"), res_x=720, res_y=1200)
    print("PREVIEW_V4_OK")


if __name__ == "__main__":
    main()
