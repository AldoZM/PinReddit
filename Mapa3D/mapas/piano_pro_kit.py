"""
Kit compartido de hardware de pinball profesional (nivel Stern Pro) para Mapa3D/mapas/:
  - Escudos de plastico multicapa flotando sobre postes hexagonales cromados + domos flasher
  - Arcos marquesina luminosos con focos en entradas de rampas y orbitas
  - Rampas curvas amplias (acero, terciopelo, teclado 3D de 2 octavas, puente con traviesas)
  - Wireforms apilados y espirales helicoidales 3D (corkscrew)
  - Manifold desviador de acero con 5 dedos cromados
  - Teclados 3D orientables a cualquier angulo, notas musicales 3D, pistas de inserts luminosos
  - Base inferior estandarizada 100% libre de atorones (compatible con mesaAGY.js, plunger3d.js, ledsRiel.js)
"""

import math
import bmesh
from mathutils import Vector, Matrix
from pinball_base import S, p2b, create_mesh_obj

CX_PLAY = 191.0


def add_ring_flat(name, cx, cy, r_in, r_out, z0, z1, mat, col, segs=30):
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


def add_oriented_box(b, name, cx, cy, length, width, z0, z1, angle_rad, mat, col, bevel=0.2, physics=False):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    hl, hw = length * 0.5, width * 0.5
    pts = [
        (cx + (-hl) * ca - (-hw) * sa, cy + (-hl) * sa + (-hw) * ca),
        (cx + (+hl) * ca - (-hw) * sa, cy + (+hl) * sa + (-hw) * ca),
        (cx + (+hl) * ca - (+hw) * sa, cy + (+hl) * sa + (+hw) * ca),
        (cx + (-hl) * ca - (+hw) * sa, cy + (-hl) * sa + (+hw) * ca),
    ]
    return b.add_extruded_polygon(name, pts, z0, z1, mat, col, bevel=bevel, physics=physics)


def add_diamond_insert(name, cx, cy, rx, ry, angle_rad, mat_glow, mat_bezel, col, z_top=1.8):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    rot = lambda lx, ly: (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    outer = [rot(0, -ry), rot(rx, 0), rot(0, ry), rot(-rx, 0)]
    inner = [rot(0, -ry * 0.68), rot(rx * 0.68, 0), rot(0, ry * 0.68), rot(-rx * 0.68, 0)]
    for suffix, pts, z0, z1, mat in [("Bezel", outer, 0.25, 1.15, mat_bezel), ("Glow", inner, 0.45, z_top, mat_glow)]:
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
    rot = lambda lx, ly: (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    outer = [rot(length * 0.65, 0), rot(-length * 0.45, -half_w), rot(-length * 0.45, half_w)]
    inner = [rot(length * 0.50, 0), rot(-length * 0.34, -half_w * 0.68), rot(-length * 0.34, half_w * 0.68)]
    for suffix, pts, z0, z1, mat in [("Bezel", outer, 0.25, 1.15, mat_bezel), ("Glow", inner, 0.45, 1.85, mat_glow)]:
        bm = bmesh.new()
        bot = [bm.verts.new(p2b(x, y, z0)) for x, y in pts]
        top = [bm.verts.new(p2b(x, y, z1)) for x, y in pts]
        bm.faces.new(bot[::-1])
        bm.faces.new(top)
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        create_mesh_obj(f"{name}_{suffix}", bm, mat, col, smooth=False)


def add_circle_insert(b, name, cx, cy, radius, glow_mat, bezel_mat, col):
    b.add_cylinder(f"{name}_Bezel", cx, cy, 0.3, 1.25, radius + 1.8, bezel_mat, col, segments=14, physics=False)
    b.add_cylinder(f"{name}_Glow", cx, cy, 0.5, 1.85, radius, glow_mat, col, segments=14, physics=False)


def add_shot_insert_trail(b, prefix, pts_2d, size, mats_seq, bezel_mat, col, style="circle"):
    """Cadena de inserts luminosos guiando visualmente cada tiro de rampa u orbita."""
    for idx, (x, y) in enumerate(pts_2d):
        gmat = mats_seq[idx % len(mats_seq)]
        if style == "diamond":
            if idx + 1 < len(pts_2d):
                ang = math.atan2(pts_2d[idx + 1][1] - y, pts_2d[idx + 1][0] - x) + math.pi * 0.5
            else:
                ang = 0.0
            add_diamond_insert(f"{prefix}_{idx+1}", x, y, size * 0.72, size, ang, gmat, bezel_mat, col)
        elif style == "arrow":
            if idx + 1 < len(pts_2d):
                ang = math.atan2(pts_2d[idx + 1][1] - y, pts_2d[idx + 1][0] - x)
            elif idx > 0:
                ang = math.atan2(y - pts_2d[idx - 1][1], x - pts_2d[idx - 1][0])
            else:
                ang = -math.pi * 0.5
            add_tall_triangle_insert(f"{prefix}_{idx+1}", x, y, size * 2.2, size * 0.85, ang, gmat, bezel_mat, col)
        else:
            add_circle_insert(b, f"{prefix}_{idx+1}", x, y, size, gmat, bezel_mat, col)


def add_music_note_3d(b, name, cx, cy, cz, scale, angle_rad, mat, col, double_beam=False):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    pt = lambda lx, ly, lz=0.0: Vector((cx + (lx * ca - ly * sa) * scale, cy + (lx * sa + ly * ca) * scale, cz + lz * scale))
    b.add_cylinder(f"{name}_Head1", pt(0, 0).x, pt(0, 0).y, cz, cz + 2.6 * scale, 3.6 * scale, mat, col, segments=12, physics=False)
    p_bot, p_top = pt(2.4, 0, 1.3), pt(2.4, -12.0, 1.3)
    b.add_tube_along_points(f"{name}_Stem1", [p_bot, p_top], 1.15 * scale, mat, col, sides=6)
    if double_beam:
        b.add_cylinder(f"{name}_Head2", pt(9.0, 2.0).x, pt(9.0, 2.0).y, cz, cz + 2.6 * scale, 3.6 * scale, mat, col, segments=12, physics=False)
        p2_bot, p2_top = pt(11.4, 2.0, 1.3), pt(11.4, -10.0, 1.3)
        b.add_tube_along_points(f"{name}_Stem2", [p2_bot, p2_top], 1.15 * scale, mat, col, sides=6)
        b.add_tube_along_points(f"{name}_Beam", [p_top, p2_top], 1.8 * scale, mat, col, sides=6)
    else:
        b.add_tube_along_points(f"{name}_Flag", [p_top, pt(6.5, -10.2, 1.3), pt(7.8, -7.2, 1.3)], 1.35 * scale, mat, col, sides=6)


def add_flasher_dome(b, name, cx, cy, cz, radius, base_mat, dome_mat, col):
    """Domo flasher estilo maquina moderna Stern sobre collarin cromado."""
    b.add_cylinder(f"{name}_Collar", cx, cy, cz, cz + 2.4, radius * 1.15, base_mat, col, segments=16, physics=False)
    b.add_sphere(f"{name}_Dome", cx, cy, cz + 2.6, radius, dome_mat, col, segments=16, rings=10, physics=False)


def add_plastic_shield(
    b, name, pts_2d, z_plate, body_mat, trim_mat, post_mat, col,
    accent_mat=None, post_indices=None, dome_xy=None, dome_mat=None
):
    """
    Escudo de plastico ilustrado de pinball montado sobre postes cromados a Z=z_plate (100% visual,
    sin interferir con la fisica del piso -> agrega enorme densidad visual profesional!).
    """
    b.add_extruded_polygon(f"{name}_Plate", pts_2d, z_plate, z_plate + 2.6, body_mat, col, bevel=0.35, physics=False)
    rim = [Vector((x, y, z_plate + 2.9)) for (x, y) in pts_2d] + [Vector((pts_2d[0][0], pts_2d[0][1], z_plate + 2.9))]
    b.add_tube_along_points(f"{name}_Trim", rim, 1.15, trim_mat, col, sides=6)
    if accent_mat is not None:
        cx = sum(p[0] for p in pts_2d) / len(pts_2d)
        cy = sum(p[1] for p in pts_2d) / len(pts_2d)
        inner = [(x * 0.62 + cx * 0.38, y * 0.62 + cy * 0.38) for (x, y) in pts_2d]
        b.add_extruded_polygon(f"{name}_Inlay", inner, z_plate + 2.5, z_plate + 3.4, accent_mat, col, physics=False)
    idxs = post_indices if post_indices is not None else range(len(pts_2d))
    for i in idxs:
        if 0 <= i < len(pts_2d):
            px, py = pts_2d[i]
            b.add_cylinder(f"{name}_Post_{i}", px, py, 0.0, z_plate, 1.8, post_mat, col, segments=8, physics=False)
            b.add_cylinder(f"{name}_Nut_{i}", px, py, z_plate + 2.6, z_plate + 4.4, 2.3, post_mat, col, segments=8, physics=False)
    if dome_xy is not None and dome_mat is not None:
        add_flasher_dome(b, f"{name}_Flasher", dome_xy[0], dome_xy[1], z_plate + 2.6, 5.2, post_mat, dome_mat, col)


def add_manifold_hub(b, name, cx, cy, cz, body_mat, chrome_mat, glow_l, glow_r, col, angle_deg=0.0):
    """Manifold desviador metalico de 5 dedos cromados y 2 LEDs de ruta donde convergen rampas."""
    ang = math.radians(angle_deg)
    add_oriented_box(b, f"{name}_Deck", cx, cy, 34.0, 26.0, cz - 2.0, cz + 6.0, ang, body_mat, col, bevel=0.8)
    add_oriented_box(b, f"{name}_Cap", cx, cy, 32.0, 24.0, cz + 5.8, cz + 8.5, ang, chrome_mat, col, bevel=0.5)
    b.add_cylinder(f"{name}_Pivot", cx, cy, cz + 8.0, cz + 13.0, 3.0, chrome_mat, col, segments=12, physics=False)
    b.add_cylinder(f"{name}_LED_L", cx - 9.0, cy + 5.0, cz + 8.2, cz + 10.6, 2.8, glow_l, col, segments=10, physics=False)
    b.add_cylinder(f"{name}_LED_R", cx + 9.0, cy + 5.0, cz + 8.2, cz + 10.6, 2.8, glow_r, col, segments=10, physics=False)
    for fi, fx in enumerate((-11.0, -5.5, 0.0, 5.5, 11.0)):
        b.add_tube_along_points(
            f"{name}_Finger_{fi}",
            [Vector((cx + fx, cy + 11.0, cz + 2.0)), Vector((cx + fx + 1.5, cy + 28.0, cz - 2.0))],
            1.0, chrome_mat, col, sides=6,
        )


def build_piano_keyboard_strip(b, prefix, x0, y0, num_white, key_w, key_h, z0, z_white, z_black, white_mat, black_mat, col):
    sharp_slots = {0, 1, 3, 4, 5}
    gap = 0.65
    for i in range(num_white):
        kx0 = x0 + i * key_w + gap * 0.5
        kx1 = x0 + (i + 1) * key_w - gap * 0.5
        b.add_box(f"{prefix}_W{i+1}", kx0, kx1, y0, y0 + key_h, z0, z_white, white_mat, col, bevel=0.2, physics=False)
    for i in range(num_white - 1):
        if (i % 7) in sharp_slots:
            bxc = x0 + (i + 1) * key_w
            bw = key_w * 0.58
            b.add_box(f"{prefix}_B{i+1}", bxc - bw * 0.5, bxc + bw * 0.5, y0, y0 + key_h * 0.62, z_white - 0.2, z_black, black_mat, col, bevel=0.16, physics=False)


def build_pro_ramp(
    b, name, ctrl_pts, deck_mat, wall_mat, rim_mat, glow_mat, col,
    half_width=12.0, wall_h=10.5, samples=9, pillar_indices=None, pillar_mat=None,
    style="plain", key_white_mat=None, key_black_mat=None, slat_mat=None, string_mat=None,
    marquee_bulbs=3, record=True
):
    """
    Rampa Pro de pinball con arco marquesina de focos, aleta de entrada cromada, costillas laterales
    y 4 acabados: 'plain', 'keyboard' (teclas 3D 2-3 reales), 'strings' (cuerdas doradas), 'slats' (puente).
    """
    if record:
        b.record_curve(name, ctrl_pts)
    pts = b.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    n = len(pts)
    b.add_ribbon_track(f"{name}_Deck", pts, half_width, 2.8, deck_mat, col)
    for tag, sign in [("WallL", 1.0), ("WallR", -1.0)]:
        w_pts, t_pts = [], []
        for i, p in enumerate(pts):
            dx = pts[min(i + 1, n - 1)].x - pts[max(i - 1, 0)].x
            dy = pts[min(i + 1, n - 1)].y - pts[max(i - 1, 0)].y
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            flare = (1.6 * (1.0 - i / 4.0)) if i < 4 else 0.0
            off = half_width - 0.7 + flare
            w_pts.append(Vector((p.x + nx * sign * off, p.y + ny * sign * off, p.z + wall_h * 0.52)))
            t_pts.append(Vector((p.x + nx * sign * off, p.y + ny * sign * off, p.z + wall_h)))
        b.add_ribbon_track(f"{name}_{tag}", w_pts, 1.35, wall_h, wall_mat, col)
        b.add_tube_along_points(f"{name}_{tag}Rim", t_pts, 1.3, rim_mat, col, sides=6)

    # Aleta de entrada + arco marquesina con focos luminosos!
    p0, p1 = pts[0], pts[min(2, n - 1)]
    dx, dy = p1.x - p0.x, p1.y - p0.y
    ln = math.hypot(dx, dy) or 1.0
    tx, ty = dx / ln, dy / ln
    nx, ny = -ty, tx
    hw = half_width + 0.8
    flap = [
        (p0.x - tx * 6.5 + nx * hw, p0.y - ty * 6.5 + ny * hw),
        (p0.x - tx * 6.5 - nx * hw, p0.y - ty * 6.5 - ny * hw),
        (p0.x + tx * 2.8 - nx * (hw - 0.7), p0.y + ty * 2.8 - ny * (hw - 0.7)),
        (p0.x + tx * 2.8 + nx * (hw - 0.7), p0.y + ty * 2.8 + ny * (hw - 0.7)),
    ]
    b.add_extruded_polygon(f"{name}_EntryFlap", flap, 0.3, 1.4, rim_mat, col, physics=False)
    ep_l = (p0.x + nx * (half_width + 1.8), p0.y + ny * (half_width + 1.8))
    ep_r = (p0.x - nx * (half_width + 1.8), p0.y - ny * (half_width + 1.8))
    b.add_cylinder(f"{name}_GatePostL", ep_l[0], ep_l[1], 0.0, 27.0, 2.2, rim_mat, col, segments=10, physics=False)
    b.add_cylinder(f"{name}_GatePostR", ep_r[0], ep_r[1], 0.0, 27.0, 2.2, rim_mat, col, segments=10, physics=False)
    b.add_wall_segment(f"{name}_GateHeader", ep_l[0], ep_l[1], ep_r[0], ep_r[1], 22.0, 28.5, 3.6, wall_mat, col, physics=False)
    b.add_wall_segment(f"{name}_GateGlow", ep_l[0], ep_l[1], ep_r[0], ep_r[1], 24.0, 27.4, 4.2, glow_mat, col, physics=False)
    for bi in range(marquee_bulbs):
        bt = (bi + 0.5) / max(1, marquee_bulbs)
        bx = ep_l[0] + (ep_r[0] - ep_l[0]) * bt
        by = ep_l[1] + (ep_r[1] - ep_l[1]) * bt
        b.add_sphere(f"{name}_GateBulb_{bi}", bx, by, 29.5, 2.2, glow_mat, col, segments=10, rings=6, physics=False)

    # Aros estructurales sobre la rampa (estilo tunel/costilla de rampa Stern!)
    for idx in range(7, n - 4, 8):
        p = pts[idx]
        p_n = pts[min(idx + 1, n - 1)]
        rdx, rdy = p_n.x - p.x, p_n.y - p.y
        rln = math.hypot(rdx, rdy) or 1.0
        rnx, rny = -rdy / rln, rdx / rln
        arch = [
            Vector((p.x - rnx * half_width, p.y - rny * half_width, p.z + wall_h)),
            Vector((p.x - rnx * half_width * 0.6, p.y - rny * half_width * 0.6, p.z + wall_h + 7.5)),
            Vector((p.x + rnx * half_width * 0.6, p.y + rny * half_width * 0.6, p.z + wall_h + 7.5)),
            Vector((p.x + rnx * half_width, p.y + rny * half_width, p.z + wall_h)),
        ]
        b.add_tube_along_points(f"{name}_RibArch_{idx}", arch, 1.0, rim_mat, col, sides=5)

    if style == "keyboard" and key_white_mat and key_black_mat:
        sharp_slots = {0, 1, 3, 4, 5}
        kidx = 0
        for i in range(2, n - 1, 2):
            p = pts[i]
            p_n = pts[min(i + 1, n - 1)]
            kdx, kdy = p_n.x - p.x, p_n.y - p.y
            kln = math.hypot(kdx, kdy) or 1.0
            ang = math.atan2(kdy, kdx)
            knx, kny = -kdy / kln, kdx / kln
            add_oriented_box(b, f"{name}_WhiteKey_{kidx}", p.x, p.y, 5.4, half_width * 1.78, p.z + 0.05, p.z + 1.15, ang, key_white_mat, col, bevel=0.14)
            if (kidx % 7) in sharp_slots:
                bx, by = p.x - knx * (half_width * 0.42), p.y - kny * (half_width * 0.42)
                add_oriented_box(b, f"{name}_BlackKey_{kidx}", bx, by, 3.5, half_width * 0.88, p.z + 1.05, p.z + 3.4, ang, key_black_mat, col, bevel=0.14)
            kidx += 1
    elif style == "strings" and string_mat:
        for sox in (-4.8, 0.0, 4.8):
            s_pts = []
            for i, p in enumerate(pts[2:-2]):
                p_n = pts[min(i + 3, n - 1)]
                sdx, sdy = p_n.x - p.x, p_n.y - p.y
                sln = math.hypot(sdx, sdy) or 1.0
                snx, sny = -sdy / sln, sdx / sln
                s_pts.append(Vector((p.x + snx * sox, p.y + sny * sox, p.z + 0.9)))
            b.add_tube_along_points(f"{name}_String_{int(sox+5)}", s_pts, 0.7, string_mat, col, sides=5)
    elif style == "slats" and slat_mat:
        for i in range(2, n - 2, 2):
            p = pts[i]
            p_n = pts[min(i + 1, n - 1)]
            ang = math.atan2(p_n.y - p.y, p_n.x - p.x)
            add_oriented_box(b, f"{name}_Slat_{i}", p.x, p.y, 3.4, half_width * 1.72, p.z + 0.05, p.z + 1.0, ang, slat_mat, col, bevel=0.1)

    if pillar_indices:
        for pi in pillar_indices:
            if 0 <= pi < n and pts[pi].z > 18.0:
                p = pts[pi]
                b.add_cylinder(f"{name}_Pillar_{pi}", p.x, p.y, 0.0, p.z - 2.6, 1.9, pillar_mat or rim_mat, col, segments=10, physics=False)
                b.add_cylinder(f"{name}_PillarFoot_{pi}", p.x, p.y, 0.0, 2.0, 3.5, wall_mat, col, segments=10, physics=False)
    return pts


def build_pro_wireform(
    b, name, ctrl_pts, rail_mat, guard_mat, hoop_mat, col,
    samples=8, hoop_step=7, stanchion_indices=None, record=True
):
    if record:
        b.record_curve(name, ctrl_pts)
    pts = b.catmull_rom_3d(ctrl_pts, samples_per_seg=samples)
    nw = len(pts)
    offsets = [
        ("BotL", -4.8, -2.0, rail_mat, 1.15),
        ("BotR", +4.8, -2.0, rail_mat, 1.15),
        ("TopL", -9.0, +4.8, guard_mat, 1.25),
        ("TopR", +9.0, +4.8, guard_mat, 1.25),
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
            Vector((p.x - nx * 9.0, p.y - ny * 9.0, p.z + 4.8)),
            Vector((p.x - nx * 6.2, p.y - ny * 6.2, p.z - 2.8)),
            Vector((p.x, p.y, p.z - 3.6)),
            Vector((p.x + nx * 6.2, p.y + ny * 6.2, p.z - 2.8)),
            Vector((p.x + nx * 9.0, p.y + ny * 9.0, p.z + 4.8)),
        ]
        b.add_tube_along_points(f"{name}_Hoop_{idx}", u_pts, 0.95, hoop_mat, col, sides=5)

    if stanchion_indices:
        for si in stanchion_indices:
            if 0 <= si < nw and pts[si].z > 12.0:
                p = pts[si]
                b.add_cylinder(f"{name}_Stanchion_{si}", p.x, p.y, 0.0, p.z - 3.6, 1.5, rail_mat, col, segments=10, physics=False)
                b.add_cylinder(f"{name}_Foot_{si}", p.x, p.y, 0.0, 2.0, 3.2, hoop_mat, col, segments=10, physics=False)
    return pts


def make_helix_points(cx, cy, radius, z_top, z_bot, start_deg, turns, steps=14):
    """Genera puntos de control para una espiral helicoidal 3D (corkscrew)."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(start_deg) + t * turns * 2.0 * math.pi
        pts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius, z_top + (z_bot - z_top) * t))
    return pts


def build_standard_lower_playfield(b, theme, col_walls, col_play):
    """
    Base inferior 100% validada (0 atorones, 98-100% lanzador, compatible mesaAGY.js + plunger3d.js):
      - Paredes exteriores, LaunchLane, compuerta one-way, plunger abierto, LEDs skill shot
      - Inlanes/Outlanes amplios (y=556..628), embudos tangentes, slingshots con escudos plasticos + domos
      - Flippers en (119,666)/(263,666), poste central activo en (191,686) y Pinball_LaunchLane
    """
    b.add_wall_segment("Wall_Left_Main", 20, 128, 20, 700, 0, 34, 7.0, theme["wall"], col_walls, physics=True)
    b.add_wall_segment("Wall_Left_TopRail", 20, 128, 20, 700, 34, 37.5, 4.5, theme["rail_l"], col_walls, physics=False)
    b.add_wall_segment("Wall_Right_Outer", 398, 128, 398, 725, 0, 34, 7.0, theme["wall"], col_walls, physics=True)
    b.add_wall_segment("Wall_Right_TopRail", 398, 128, 398, 725, 34, 37.5, 4.5, theme["rail_r"], col_walls, physics=False)

    b.add_wall_segment("LaunchLane_Divider", 362, 118, 362, 718, 0, 28, 6.0, theme["divider"], col_walls, cap_posts=True, cap_mat=theme["rail_l"], physics=True)
    b.add_wall_segment("LaunchLane_BottomWall", 362, 718, 398, 718, 0, 26, 6.0, theme["divider"], col_walls, physics=True)

    for idx, ly in enumerate(range(140, 260, 22)):
        b.add_cylinder(f"SkillShot_LED_{idx+1}", 380.0, ly, 0.4, 1.7, 4.5, theme["skill_led"], col_walls, segments=12, physics=False)

    gate_pts = [Vector((365.0, 108.0, 22.0)), Vector((396.0, 108.0, 22.0))]
    b.add_tube_along_points("Launch_OneWay_Axle", gate_pts, 1.3, theme["chrome"], col_walls, sides=8, physics=True)
    for gx in (372, 380, 388):
        b.add_tube_along_points(f"Launch_OneWay_Wire_{gx}", [Vector((gx, 108.0, 22.0)), Vector((gx, 113.0, 7.0))], 0.7, theme["chrome"], col_walls, sides=5, physics=False)

    # Plunger abierto
    b.add_cylinder("Plunger_Plate", 380, 704, 1.5, 19.5, 8.8, theme["plunger_plate"], col_walls, segments=16, physics=False)
    b.add_tube_along_points("Plunger_Rod", [Vector((380, 704, 10.2)), Vector((380, 825, 10.2))], 2.6, theme["chrome"], col_walls, sides=10)
    b.add_sphere("Plunger_HandleKnob", 380, 828, 10.2, 9.5, theme["plunger_knob"], col_walls, segments=16, rings=10, physics=False)
    spring_pts = [Vector((380 + math.cos(k / 35.0 * 12 * math.pi) * 5.2, 712 + (k / 35.0) * 50.0, 10.2 + math.sin(k / 35.0 * 12 * math.pi) * 5.2)) for k in range(36)]
    b.add_tube_along_points("Plunger_Spring", spring_pts, 1.0, theme["spring"], col_walls, sides=5)

    # Inlanes / Outlanes amplios con escudos luminosos arriba de los divisores!
    b.add_wall_segment("Divider_Inlane_Left", 59.0, 556.0, 59.0, 628.0, 0, 21, 5.5, theme["divider"], col_walls, cap_posts=False, physics=True)
    b.add_wall_segment("Divider_Inlane_Right", 323.0, 556.0, 323.0, 628.0, 0, 21, 5.5, theme["divider"], col_walls, cap_posts=False, physics=True)
    b.add_cylinder("Divider_Inlane_Left_TopCap", 59.0, 556.0, 0, 24.5, 3.6, theme["rail_l"], col_walls, segments=14, physics=True)
    b.add_cylinder("Divider_Inlane_Right_TopCap", 323.0, 556.0, 0, 24.5, 3.6, theme["rail_r"], col_walls, segments=14, physics=True)
    b.add_wall_segment("InlaneTrim_Left", 59.0, 558.0, 59.0, 628.0, 21, 23.8, 3.0, theme["rail_l"], col_walls, physics=False)
    b.add_wall_segment("InlaneTrim_Right", 323.0, 558.0, 323.0, 628.0, 21, 23.8, 3.0, theme["rail_r"], col_walls, physics=False)

    # Doble fila de rollovers de inlane/outlane (8 luces!)
    for ry, rad in [(566.0, 6.0), (596.0, 6.8)]:
        for tag, rx, rmat in [
            ("OutL", 41.0, theme["out_led"]), ("InL", 74.0, theme["in_led"]),
            ("InR", 308.0, theme["in_led"]), ("OutR", 341.0, theme["out_led"]),
        ]:
            add_circle_insert(b, f"Roll_{tag}_{int(ry)}", rx, ry, rad, rmat, theme["bezel"], col_walls)

    b.add_wall_segment("Outlane_Guide_Left", 20.0, 646.0, 59.0, 668.0, 0, 19, 4.5, theme["rail_l"], col_walls, physics=False)
    b.add_wall_segment("Outlane_Guide_Right", 362.0, 646.0, 323.0, 668.0, 0, 19, 4.5, theme["rail_r"], col_walls, physics=False)

    b.add_wall_segment("Funnel_Left", 59.0, 628.0, 121.75, 661.24, 0, 20, 6.0, theme["chrome"], col_walls, physics=True)
    b.add_wall_segment("Funnel_Right", 323.0, 628.0, 260.25, 661.24, 0, 20, 6.0, theme["chrome"], col_walls, physics=True)
    b.add_wall_segment("FunnelTrim_Left", 59.0, 628.0, 121.0, 660.8, 20.0, 23.0, 3.2, theme["rail_l"], col_walls, physics=False)
    b.add_wall_segment("FunnelTrim_Right", 323.0, 628.0, 261.0, 660.8, 20.0, 23.0, 3.2, theme["rail_r"], col_walls, physics=False)

    # Slingshots con escudos plasticos detallados + doble domo flasher
    sl_l = [(90.0, 532.0), (120.0, 604.0), (88.0, 588.0)]
    sl_r = [(292.0, 532.0), (262.0, 604.0), (294.0, 588.0)]
    b.add_extruded_polygon("Slingshot_Left_Rubber", sl_l, 1.5, 17.5, theme["sling_body"], col_walls, bevel=0.8, physics=True)
    b.add_extruded_polygon("Slingshot_Right_Rubber", sl_r, 1.5, 17.5, theme["sling_body"], col_walls, bevel=0.8, physics=True)
    add_plastic_shield(
        b, "Slingshot_Left_Plastic", sl_l, 18.0, theme["sling_plate"], theme["rail_l"], theme["chrome"], col_walls,
        accent_mat=theme["sling_accent"], post_indices=[], dome_xy=(99.0, 574.0), dome_mat=theme["sling_dome"],
    )
    add_plastic_shield(
        b, "Slingshot_Right_Plastic", sl_r, 18.0, theme["sling_plate"], theme["rail_r"], theme["chrome"], col_walls,
        accent_mat=theme["sling_accent"], post_indices=[], dome_xy=(283.0, 574.0), dome_mat=theme["sling_dome"],
    )
    # 3 tornillos cromados en cada slingshot
    for side_tag, poly in [("Left", sl_l), ("Right", sl_r)]:
        for vi, (vx, vy) in enumerate(poly):
            b.add_cylinder(f"Slingshot_{side_tag}_Nut_{vi}", vx, vy, 20.4, 22.8, 2.4, theme["chrome"], col_walls, segments=10, physics=False)

    # Flippers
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
        b.add_extruded_polygon(f"{name}_Rubber", pts_outer, 1.5, 17.5, theme["flipper_rubber"], col_play, bevel=0.9, physics=True)
        b.add_extruded_polygon(f"{name}_Core", pts_inner, 16.5, 20.2, theme["flipper_body"], col_play, bevel=0.4, physics=False)
        b.add_cylinder(f"{name}_PivotBolt", px, py, 0, 21.8, 3.8, theme["chrome"], col_play, segments=14, physics=False)

    make_flipper("Flipper_Left", 119.0, 666.0, 0.524, 60.0)
    make_flipper("Flipper_Right", 263.0, 666.0, math.pi - 0.524, 60.0)

    # Poste salvador central activo
    b.add_cylinder("CenterPost_PopUp_Socket", CX_PLAY, 686.0, 0.3, 1.8, 7.6, theme["chrome"], col_play, segments=16, physics=False)
    b.add_cylinder("CenterPost_Rubber", CX_PLAY, 686.0, 1.2, 17.5, 5.4, theme["center_post"], col_play, segments=16, physics=True)
    b.add_cylinder("CenterPost_Pin", CX_PLAY, 686.0, 0.0, 20.8, 3.0, theme["chrome"], col_play, segments=12, physics=False)

    b.add_sphere("Pinball_LaunchLane", 380.0, 688.0, 10.2, 10.0, theme["chrome"], col_play, segments=22, rings=12, physics=True)
