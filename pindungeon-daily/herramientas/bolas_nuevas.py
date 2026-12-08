# New balls made only for PinDungeon Daily (sports, planets and liquid balls), so the game does not depend on
# PinDungeon's own balls.
#
# Uses PinDungeon's ball generator as a library (PixelArtClaude/generador: bolas.py and bolas_skins.py) without
# changing that repository, and writes the same engine format (<ball>.png material map, <ball>.lua, <ball>_ref.png,
# indice.lua) into herramientas/bolas_nuevas/. convertir_bolas.py reads it with herramientas/bolas_nuevas@acero.
# Body axes at the start orientation: +z faces the viewer, -y is up, +x is right. Palette: Endesga 32 only.
# New floater shapes for the liquid balls are added here for the reference render and must also be in
# src/client/menu/liquid.ts (SHAPES).
#
# Usage: python herramientas/bolas_nuevas.py RUTA/PinDungeon/PixelArtClaude/generador

import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import bolas as B  # noqa: E402
from bolas import Mat, cross, dot, norm, stamp  # noqa: E402
from bolas_skins import CUBE, FRONT, M_, RAMP, UP, cells, facets, fib_points, lon_lat, speck  # noqa: E402

DESTINO = os.path.join(os.path.dirname(__file__), "bolas_nuevas")

RAMP.update({
    "tennis": ["ffffff", "fee761", "63c74d", "3e8948"],
    "ball_white": ["ffffff", "ffffff", "c0cbdc", "8b9bb4"],
    "ocean": ["2ce8f5", "0099db", "124e89", "262b44"],
    "mars": ["e4a672", "be4a2f", "733e39", "3e2731"],
    "ice_planet": ["2ce8f5", "0099db", "124e89", "193c3e"],
})

# floaters for the new liquid balls ('#' first color, 'o' second color, '.' clear)
SHAPES = {
    "tri": ["#####", ".#o#.", "..#.."],
    "pine": ["..#..", ".###.", "..#..", ".###.", "#####", "..o.."],
    "fish": [".##..#", "#o####", ".##..#"],
    "blob": [".##.", "####", "####", ".##."],
    "bug": ["#...#", ".###.", "#ooo#", ".###.", "#...#"],
}
B.SHAPES.update(SHAPES)


# ---------- helpers ----------

def wave(t, phase=0.0, turns=1):
    # 0..1, periodic over the loop (t in 0..1)
    return 0.5 + 0.5 * math.sin(2 * math.pi * (turns * t + phase))


def glow(level, ramp):
    return Mat(None, emit=ramp[max(0, min(len(ramp) - 1, int(level * len(ramp))))])


def make_noise(seed, n=7, freq=(2.0, 5.0)):
    # smooth value on the sphere: a sum of plane waves with random directions
    rnd = random.Random(seed)
    waves = []
    for _ in range(n):
        v = norm((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        waves.append((v, rnd.uniform(*freq), rnd.uniform(0, 2 * math.pi)))

    def f(b):
        return sum(math.sin(dot(b, v) * k + p) for v, k, p in waves) / math.sqrt(n / 2)
    return f


def seam_curve(a, n=720):
    # closed seam of a tennis or baseball ball, exactly on the unit sphere: (a cos t + b cos 3t, a sin t - b sin 3t,
    # 2 sqrt(ab) sin 2t) with a + b = 1
    bb = 1 - a
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = np.stack([a * np.cos(t) + bb * np.cos(3 * t), 2 * np.sqrt(a * bb) * np.sin(2 * t),
                    a * np.sin(t) - bb * np.sin(3 * t)], axis=1)
    return pts / np.linalg.norm(pts, axis=1, keepdims=True)


def near_curve(b, pts):
    # angular distance to the curve and the index of the nearest point
    d = pts @ np.array(b)
    i = int(np.argmax(d))
    return math.acos(max(-1.0, min(1.0, float(d[i])))), i


PHI = (1 + 5 ** 0.5) / 2
ICOSA = [norm(v) for s1 in (1, -1) for s2 in (1, -1)
         for v in ((0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s2 * PHI, 0, s1))]
DODECA = [norm(v) for v in [(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)]
          + [p for s1 in (1, -1) for s2 in (1, -1)
             for p in ((0, s1 * PHI, s2 / PHI), (s2 / PHI, 0, s1 * PHI), (s1 * PHI, s2 / PHI, 0))]]


# ---------- sports ----------

def skin_futbol():
    # truncated icosahedron: 12 black pentagons, 20 white hexagons, dark seams
    seeds = ICOSA + DODECA

    def f(b, t):
        ds = sorted(((dot(b, s) * (0.974 if i < 12 else 1.0), i) for i, s in enumerate(seeds)), reverse=True)
        (d1, i1), (d2, _) = ds[0], ds[1]
        if d1 - d2 < 0.01:
            return M_("stone", 2)
        if i1 < 12:
            return M_("rock", 1, gloss=True)
        return M_("ball_white", 0, gloss=True)
    return f


def skin_baloncesto():
    def f(b, t):
        x, y, z = b
        # two great circles and the two curved seams around the side
        if abs(x) < 0.022 or abs(y) < 0.022 or abs(abs(z) - 0.72) < 0.022:
            return M_("rock", 1)
        return M_("ember", 0, gloss=True)
    return f


def skin_beisbol():
    seam = seam_curve(0.66)

    def f(b, t):
        d, i = near_curve(b, seam)
        if d < 0.011:
            return M_("cream", 2)
        # red stitching: a line on each side of the seam, with a cross stitch now and then
        if 0.026 < d < 0.046 or (d < 0.046 and (i * 48 / len(seam)) % 1.0 < 0.22):
            return M_("red", 0)
        return M_("cream", 0, gloss=True)
    return f


def skin_tenis():
    seam = seam_curve(0.55)

    def f(b, t):
        d, _ = near_curve(b, seam)
        if d < 0.03:
            return M_("ball_white", 0)
        if d < 0.042:
            return M_("tennis", 2)  # dark edge on both sides of the white line
        return M_("tennis", 0)
    return f


def skin_voleibol():
    # six faces of a cube, each split into three strips, strips turned on every pair of faces
    strip_axis = {0: (0.0, 1.0, 0.0), 1: (0.0, 0.0, 1.0), 2: (1.0, 0.0, 0.0)}
    colors = ["ball_white", "brass", "ball_white"]

    def f(b, t):
        i, gap = facets(b, CUBE)
        n = CUBE[i]
        if gap < 0.03:
            return M_("stone", 2)
        ax = strip_axis[max(range(3), key=lambda k: abs(n[k]))]
        s = dot(b, ax) / max(dot(b, n), 1e-6)  # -1..1 across the face
        k = 0 if s < -0.34 else (1 if s < 0.34 else 2)
        if abs(abs(s) - 0.34) < 0.05:
            return M_("stone", 1)
        ramp = colors[k] if i % 2 == 0 else ("deepblue" if k == 1 else "ball_white")
        return M_(ramp, 0, gloss=True)
    return f


def skin_boliche():
    noise = make_noise(41, 6, (2.0, 4.0))
    holes = [norm((-0.13, -0.42, 0.9)), norm((0.13, -0.42, 0.9)), norm((0.0, -0.05, 1.0))]

    def f(b, t):
        for c in holes:
            d = dot(b, c)
            if d > 0.9965:
                return M_("night", 2)
            if d > 0.9935:
                return M_("night", 0)
        # marbled swirls: thin bright veins where the noise crosses its levels
        v = noise(b) + 0.6 * math.sin(6 * b[0] + 3 * b[1])
        if abs(math.sin(v * 2.2)) < 0.12:
            return M_("pink", 0, gloss=True)
        if abs(math.sin(v * 2.2 + 1.2)) < 0.08:
            return M_("teal", 1, gloss=True)
        return M_("robe", 1, gloss=True)
    return f


def skin_golf():
    dimples = fib_points(150, 5)
    r = math.cos(0.1)

    def f(b, t):
        i, _ = cells(b, dimples)
        c = dimples[i]
        if dot(b, c) > r:
            # dimple: its upper edge in shadow, like a small hole lit from above
            if dot(UP, b) - dot(UP, c) * dot(b, c) > -0.01:
                return M_("ball_white", 1)
        return M_("ball_white", 0, gloss=True)
    return f


# ---------- planets ----------

def skin_tierra():
    land = make_noise(7, 8, (2.0, 5.0))
    cloud = make_noise(19, 6, (3.0, 7.0))

    def f(b, t):
        if abs(b[1]) > 0.88:
            return M_("ball_white", 0 if abs(b[1]) > 0.91 else 1)
        if cloud(b) > 1.25:
            return M_("ball_white", 0 if cloud(b) > 1.35 else 1)
        n = land(b)
        if n > 0.55:
            if n < 0.65:
                return M_("sand", 1)  # coast
            if n > 1.35:
                return M_("moss", 2)  # highlands
            return M_("moss", 1 if speck(b, 2, 20, 7) else 0)
        if n > 0.4:
            return M_("ocean", 0)  # shallow water by the coast
        return M_("ocean", 1, gloss=True)
    return f


def crater_list(n, seed, rmin, rmax):
    rnd = random.Random(seed)
    return [(c, rnd.uniform(rmin, rmax)) for c in fib_points(n, seed)]


def skin_luna(ramp, rim_glow=None):
    craters = crater_list(16, 13, 0.06, 0.2)
    maria = make_noise(29, 5, (1.5, 3.0))

    def f(b, t):
        for c, r in craters:
            a = math.acos(max(-1.0, min(1.0, dot(b, c))))
            if a < r:
                if a > r * 0.78:
                    # rim: lit on the upper side, dark on the lower one
                    up = dot(UP, b) - dot(UP, c) * dot(b, c)
                    if rim_glow and up > 0:
                        return Mat(None, emit=rim_glow)
                    return Mat(RAMP[ramp], -1 if up > 0 else 2)
                return Mat(RAMP[ramp], 1)
        if maria(b) > 0.7:
            return Mat(RAMP[ramp], 2 if maria(b) > 1.1 else 1)
        return Mat(RAMP[ramp], 0)
    return f


def skin_sol():
    grains = fib_points(90, 31)
    spots = [norm((0.35, -0.2, 0.9)), norm((-0.6, 0.3, 0.7)), norm((0.2, 0.55, -0.8))]

    def f(b, t):
        for s in spots:
            d = dot(b, s)
            if d > 0.996:
                return M_("rust", 2)
            if d > 0.99:
                return M_("rust", 1)
        i, gap = cells(b, grains)
        if gap < 0.018:
            return glow(0.45 + 0.3 * wave(t, i * 0.07), ["be4a2f", "f77622", "feae34"])
        return glow(0.3 + 0.6 * wave(t, i * 0.137), ["f77622", "feae34", "fee761"])
    return f


def skin_marte():
    terrain = make_noise(53, 7, (2.0, 6.0))
    craters = crater_list(9, 3, 0.04, 0.1)

    def f(b, t):
        if b[1] < -0.9 or b[1] > 0.93:
            return M_("ball_white", 0)
        if b[1] < -0.86 or b[1] > 0.9:
            return M_("mars", -1)
        lon, lat = lon_lat(b)
        # the long canyon along the equator
        if -0.4 < lon < 1.1 and abs(lat - 0.08 - 0.05 * math.sin(lon * 5)) < 0.022:
            return M_("mars", 3)
        for c, r in craters:
            a = math.acos(max(-1.0, min(1.0, dot(b, c))))
            if a < r:
                return M_("mars", 2 if a > r * 0.7 else 1)
        n = terrain(b)
        return M_("mars", 1 if n > 0.6 else (-1 if n < -0.9 else 0))
    return f


def skin_jupiter():
    bands = [("cream", 0), ("sand", 0), ("tan", 1), ("cream", 0), ("rust", 1), ("sand", 0), ("tan", 0), ("cream", 1)]
    spot_c = (0.0, 0.33)  # longitude, latitude of the great storm

    def f(b, t):
        lon, lat = lon_lat(b)
        # the storm: an oval with turning arms inside
        dx, dy = (lon - spot_c[0]) / 0.42, (lat - spot_c[1]) / 0.17
        r = dx * dx + dy * dy
        if r < 1.0:
            if r > 0.78:
                return M_("leather", 1)
            ang = math.atan2(dy, dx)
            arm = math.sin(2 * ang + 4 * math.sqrt(r) - 2 * math.pi * t)
            return M_("orange", 0 if arm > 0.2 else 1)
        # bands with wavy edges that drift
        wob = 0.05 * math.sin(6 * lon + 2 * math.pi * t * (1 if lat > 0 else -1)) * math.cos(lat * 9)
        k = int((lat + wob + math.pi / 2) / math.pi * len(bands) * 1.0) % len(bands)
        edge = ((lat + wob + math.pi / 2) / math.pi * len(bands)) % 1.0
        ramp, bias = bands[k]
        if edge < 0.06:
            bias += 1
        return M_(ramp, bias)
    return f


def skin_agujero():
    disk = norm((0.0, 1.0, 0.35))  # axis of the accretion disk, tilted toward the viewer

    def f(b, t):
        d = dot(b, FRONT)
        # the event horizon and its bright photon ring
        if d > 0.72:
            return Mat(RAMP["night"], 3)
        if d > 0.66:
            return glow(0.55 + 0.45 * wave(t, math.atan2(b[0], b[1]) / (2 * math.pi), 1), ["f77622", "feae34", "fee761", "ffffff"])
        h = dot(b, disk)
        if abs(h) < 0.16:
            lon, _ = lon_lat(b, axis=disk, ref=(1.0, 0.0, 0.0))
            # hot gas spiralling in: streaks that turn with the loop
            s = math.sin(3 * lon - 2 * math.pi * t + abs(h) * 30)
            hot = 1 - abs(h) / 0.16
            if abs(h) > 0.145:
                return Mat(RAMP["night"], 1)
            return glow(hot * (0.55 + 0.45 * s), ["be4a2f", "f77622", "feae34", "fee761", "ffffff"])
        if speck(b, 11, 30, 41):
            return Mat(None, emit="c0cbdc")
        return Mat(RAMP["night"], 2)
    return f


def skin_anillado():
    ring = norm((0.25, 1.0, -0.15))

    def f(b, t):
        h = dot(b, ring)
        # the rings, painted on the planet as a wide band with a dark gap
        if abs(h) < 0.2:
            a = abs(h)
            if 0.1 < a < 0.13 or a > 0.178:
                return M_("night", 1)
            return M_("brass" if a < 0.105 else "sand", 0 if a < 0.06 or a > 0.13 else 1, gloss=True)
        lat = math.asin(max(-1.0, min(1.0, h)))
        k = int((lat + math.pi / 2) * 7) % 3
        return M_("ice_planet", k)
    return f


# ---------- liquid balls ----------

def skin_adivina():
    # black ball with a round window of dark liquid in front and a white "?" circle on the back
    q = [".##.", "#..#", "...#", "..#.", "....", "..#."]

    def f(b, t):
        d = dot(b, FRONT)
        if d > 0.86:
            return Mat(None, glass=True)
        if d > 0.83:
            return M_("steel", 1, gloss=True)  # window rim
        db = -d
        if db > 0.8:
            if stamp(b, (0.0, 0.0, -1.0), UP, q, 0.1):
                return M_("rock", 1)
            return M_("ball_white", 1, gloss=True)
        return M_("rock", 2, gloss=True)
    return f


def skin_nieve():
    # glass globe on a wooden base with a brass trim
    def f(b, t):
        if b[1] > 0.62:
            return M_("wood", 0 if speck(b, 3, 20, 5) else 1)
        if b[1] > 0.56:
            return M_("brass", 0, gloss=True)
        return Mat(None, glass=True)
    return f


def skin_pecera():
    def f(b, t):
        # opening at the top with a lip, the rest glass
        if b[1] < -0.9:
            return M_("night", 1)
        if b[1] < -0.86:
            return M_("ice", 1, gloss=True)
        return Mat(None, glass=True)
    return f


def skin_lava_lampara():
    def f(b, t):
        y = b[1]
        if abs(y) > 0.86:
            return M_("copper", 0 if abs(y) > 0.94 else 1, gloss=True)
        if abs(y) > 0.82:
            return M_("copper", 2)
        return Mat(None, glass=True)
    return f


def skin_ambar():
    def f(b, t):
        # a few dark cracks in the resin, the rest clear
        if abs(dot(b, norm((0.6, 0.2, -0.77)))) < 0.012 and b[1] > -0.2:
            return M_("rust", 2)
        return Mat(None, glass=True)
    return f


def skin_gachapon():
    star = ["..#..", "..#..", "#####", ".###.", "#...#"]

    def f(b, t):
        y = b[1]
        if abs(y) < 0.04:
            return M_("ball_white", 1 if abs(y) < 0.02 else 2, gloss=True)  # seam of the two halves
        if y < 0:
            return M_("red", 0, gloss=True)
        # clear half: the prize inside seen through it
        hit = stamp(b, norm((0.0, 0.45, 1.0)), UP, star, 0.09)
        if hit:
            return M_("brass", 0)
        return M_("ice", 0 if speck(b, 2, 12, 4) else -1, gloss=True)
    return f


L = B.floater
CATALOG = [
    dict(key="futbol", nombre="Soccer ball", skin=skin_futbol()),
    dict(key="baloncesto", nombre="Basketball", skin=skin_baloncesto()),
    dict(key="beisbol", nombre="Baseball", skin=skin_beisbol(), start=B.mat_mul(B.rot((0, 1, 0), 0.8), B.rot((1, 0, 0), 1.2))),
    dict(key="tenis", nombre="Tennis ball", skin=skin_tenis(), start=B.rot((1, 0, 0), 0.5)),
    dict(key="voleibol", nombre="Volleyball", skin=skin_voleibol(), start=B.mat_mul(B.rot((0, 1, 0), 0.5), B.rot((1, 0, 0), 0.4))),
    dict(key="boliche", nombre="Bowling ball", skin=skin_boliche()),
    dict(key="golf", nombre="Golf ball", skin=skin_golf()),
    dict(key="tierra", nombre="Planet Earth", skin=skin_tierra()),
    dict(key="luna", nombre="Full moon", skin=skin_luna("stone")),
    dict(key="luna_sangre", nombre="Blood moon", skin=skin_luna("orange", rim_glow="f77622")),
    dict(key="sol", nombre="Sun", skin=skin_sol(), frames=12),
    dict(key="marte", nombre="Mars", skin=skin_marte()),
    dict(key="jupiter", nombre="Jupiter", skin=skin_jupiter(), frames=12),
    dict(key="anillado", nombre="Ringed planet", skin=skin_anillado()),
    dict(key="agujero_negro", nombre="Black hole", skin=skin_agujero(), frames=12),
    dict(key="adivina", nombre="Fortune ball", skin=skin_adivina(), start=B.rot((0, 1, 0), 0.0),
         liquid=(0.9, RAMP["ocean"][1:] + ["181425"], [L("tri", "ffffff", "0099db", 0.0, 0.0)])),
    dict(key="nieve", nombre="Snow globe", skin=skin_nieve(),
         liquid=(0.88, ["ffffff", "c0cbdc", "8b9bb4", "5a6988"], [L("pine", "3e8948", "733e39", 0.0, 0.42)])),
    dict(key="pecera", nombre="Fishbowl", skin=skin_pecera(),
         liquid=(0.7, RAMP["ocean"], [L("fish", "f77622", "ffffff", -0.15, 0.25), L("pearl", "ffffff", "2ce8f5", 0.3, 0.1)])),
    dict(key="lava_lampara", nombre="Lava lamp", skin=skin_lava_lampara(),
         liquid=(0.62, ["fee761", "feae34", "f77622", "be4a2f"], [L("blob", "e43b44", "f77622", -0.2, 0.15), L("blob", "e43b44", "f77622", 0.25, 0.35)])),
    dict(key="ambar", nombre="Prehistoric amber", skin=skin_ambar(),
         liquid=(0.97, RAMP["brass"], [L("bug", "3e2731", "733e39", 0.0, 0.05)])),
    dict(key="gachapon", nombre="Capsule toy", skin=skin_gachapon(), start=B.rot((1, 0, 0), -0.25)),
]
for e in CATALOG:
    e.setdefault("frames", 1)
    e.setdefault("start", B.IDENT)
    e.setdefault("liquid", None)


def lua_floaters(fls):
    return "{ " + ", ".join('{ shape = "%s", cols = {"%s", "%s"}, off = %.2f, pos = %.2f }' % (
        fl["shape"], fl["cols"][0], fl["cols"][1], fl["off"], fl["pos"]) for fl in fls) + " }"


def main():
    sel = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    os.makedirs(DESTINO, exist_ok=True)
    for e in CATALOG:
        if sel and e["key"] not in sel:
            continue
        key, m, frames = e["key"], e["start"], e["frames"]
        img, mats, index = B.bake(e["skin"], frames)
        img.save(os.path.join(DESTINO, key + ".png"))
        ms = 1000 // frames if frames > 1 else 125
        lines = ["-- Generated by pindungeon-daily/herramientas/bolas_nuevas.py; do not edit by hand",
                 "return {", '  nombre = "%s",' % e["nombre"], "  frames = %d," % frames, "  frame_ms = %d," % ms,
                 "  map_w = %d, map_h = %d," % (B.MAP_W, B.MAP_H),
                 "  start = {%s}," % ", ".join("{%.5f, %.5f, %.5f}" % tuple(r) for r in m)]
        liq = None
        if e["liquid"]:
            fill, ramp, fls = e["liquid"]
            lines.append('  liquid = { fill = %.2f, ramp = {%s}, floaters = %s },' % (
                fill, ", ".join('"%s"' % h for h in ramp), lua_floaters(fls)))
            liq = B.Liquid(fill, ramp, seed=3, floater=fls or None)
            for _ in range(120):
                liq.step(0, 0, 1 / 60)
        lines += ["  materials = {", B.lua_materials(mats, index), "  },", "}", ""]
        open(os.path.join(DESTINO, key + ".lua"), "w", encoding="utf-8").write("\n".join(lines))
        ref = B.render(e["skin"], m, 0.0, liq)
        B.check_palette(ref)
        ref.save(os.path.join(DESTINO, key + "_ref.png"))
        print(key, len(mats), "materials")
    open(os.path.join(DESTINO, "indice.lua"), "w", encoding="utf-8").write(
        "-- New balls, in menu order\nreturn { %s }\n" % ", ".join('"%s"' % e["key"] for e in CATALOG))
    print(f"NUEVAS: {len(CATALOG)} -> {DESTINO}")


if __name__ == "__main__":
    main()
