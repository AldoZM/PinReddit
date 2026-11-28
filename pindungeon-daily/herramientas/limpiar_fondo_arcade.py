"""Builds the game's copy of AGY's arcade room (Mapa3D/fondo_arcade.glb) with original art.

The room AGY made has three textures and one neon sign copied from other games (the hackathon asks
for original work): the Space Invaders screen (Tex_CRT_Space), the Pac-Man screen (Tex_CRT_Maze), the
alien poster (Tex_Poster_Space) and the neon invader on the back wall. This script swaps the three
textures for PinDungeon art drawn here (Endesga 32 only) and drops the neon invader triangles from the
green neon mesh. The game draws its own neon sign in that place (juegoGemini.js). AGY's file is not
touched.

Usage: python herramientas/limpiar_fondo_arcade.py [folder for x8 previews of the new art]
"""

import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "Mapa3D" / "fondo_arcade.glb"
DST = ROOT / "public" / "assets" / "fondo_arcade.glb"

# Endesga 32
E = {
    "ink": "181425", "night": "262b44", "slate": "3a4466", "steel": "5a6988", "gray": "8b9bb4",
    "silver": "c0cbdc", "white": "ffffff", "red": "e43b44", "crimson": "a22633", "orange": "f77622",
    "amber": "feae34", "yellow": "fee761", "green": "63c74d", "forest": "3e8948", "navy": "124e89",
    "blue": "0099db", "cyan": "2ce8f5", "pink": "f6757a", "plum": "b55088", "brown": "b86f50",
    "dirt": "733e39", "dark": "3e2731", "rose": "ff0044", "purple": "68386c", "sand": "e4a672",
}


def rgb(name):
    h = E[name]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.img = Image.new("RGBA", (w, h), rgb(bg))
        self.w, self.h = w, h

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), rgb(c))

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.px(x, y, c)

    def rows(self, x, y, rows, colors):
        # a small sprite: one char per pixel, '.' is clear
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.px(x + i, y + j, colors[ch])


def crt_pinball():
    """A pinball table on a CRT: bumpers, slingshots, flippers and a ball with its trail."""
    c = Canvas(64, 64, "ink")
    # score bars, as on the other screens
    c.rect(4, 3, 26, 7, "red")
    c.rect(36, 3, 60, 7, "amber")
    # table walls, light from the top left: the left wall is lit, the right one in shade
    for y in range(12, 58):
        c.px(5, y, "gray")
        c.px(58, y, "steel")
    for x in range(6, 58):
        c.px(x, 11, "gray" if x < 30 else "steel")
    # bumpers: dark ring, colored top, a highlight up and to the left
    bumper = ["..ddd..", ".doood.", "dohyood", "doyoood", "doooood", ".doood.", "..ddd.."]
    for bx, by in ((16, 16), (32, 22), (44, 14)):
        c.rows(bx, by, bumper, {"d": "crimson", "o": "orange", "h": "yellow", "y": "amber"})
    # a lane with its arrow lights
    for i, col in enumerate(("cyan", "blue", "navy")):
        c.px(27 + i, 36 - i, col)
        c.px(33 - i, 36 - i, col)
    # slingshots
    sling = ["b....", "bb...", "bcb..", "bccb.", "bbbbb"]
    c.rows(10, 42, sling, {"b": "navy", "c": "blue"})
    c.rows(49, 42, [r[::-1] for r in sling], {"b": "navy", "c": "blue"})
    # flippers, a lit top and a shaded underside, the right one up
    for i in range(10):
        c.px(16 + i, 52 + i // 3, "silver")
        c.px(16 + i, 53 + i // 3, "gray")
    for i in range(10):
        c.px(47 - i, 49 + i // 4, "silver")
        c.px(47 - i, 50 + i // 4, "gray")
    # the ball going up with a fading trail
    c.rows(35, 40, [".w.", "wws", ".s."], {"w": "white", "s": "silver"})
    for i, col in enumerate(("cyan", "blue", "navy")):
        c.px(37 + i, 44 + 2 * i, col)
    return c.img


def crt_dungeon():
    """A dungeon map on a CRT: rooms and halls, a hero with pink hair, a key, a chest and a skull."""
    c = Canvas(64, 64, "ink")
    c.rect(4, 3, 20, 7, "green")
    c.rect(44, 3, 60, 7, "plum")

    def room(x0, y0, x1, y1):
        c.rect(x0, y0, x1, y1, "slate")
        # wall: lit top edge, shaded bottom edge
        c.rect(x0 - 1, y0 - 1, x1 + 1, y0, "gray")
        c.rect(x0 - 1, y1, x1 + 1, y1 + 1, "night")
        c.rect(x0 - 1, y0, x0, y1, "steel")
        c.rect(x1, y0, x1 + 1, y1, "night")
        # a few worn floor stones
        for k, (dx, dy) in enumerate(((2, 3), (5, 6), (9, 2), (3, 9), (11, 7))):
            if x0 + dx < x1 - 1 and y0 + dy < y1 - 1 and k % 2 == 0:
                c.px(x0 + dx, y0 + dy, "steel")

    room(6, 12, 24, 26)
    room(34, 10, 58, 22)
    room(8, 38, 22, 56)
    room(30, 32, 56, 54)
    # halls
    c.rect(24, 17, 34, 20, "slate")
    c.rect(14, 26, 17, 38, "slate")
    c.rect(22, 44, 30, 47, "slate")
    c.rect(45, 22, 48, 32, "slate")
    # hero: pink hair, red jacket, dark boots
    c.rows(12, 17, [".pp", "pps", ".rr", "rrr", ".d.d"], {"p": "pink", "s": "sand", "r": "red", "d": "dark"})
    # key
    c.rows(50, 14, ["aa..", "a.aaa", "aa.a."], {"a": "amber"})
    # chest with a gold lock
    c.rows(39, 44, ["bbbbbb", "bbyybb", "dddddd"], {"b": "brown", "y": "yellow", "d": "dirt"})
    # skull on the floor of the lower room
    c.rows(13, 46, [".sss.", "sksks", ".sss.", ".s.s."], {"s": "silver", "k": "ink"})
    # torches on the walls: flame and glow
    for tx, ty in ((20, 11), (52, 31)):
        c.rows(tx, ty - 3, [".y.", "yoy", ".o."], {"y": "yellow", "o": "orange"})
    return c.img


def poster_ball():
    """A poster of a glowing pinball over flames, with title and bottom bars."""
    c = Canvas(48, 64, "navy")
    c.rect(6, 5, 42, 11, "amber")
    c.rect(8, 7, 40, 9, "yellow")
    # flames under the ball
    for x in range(8, 40):
        h = 6 + (x * 7) % 5 + (3 if 18 < x < 30 else 0)
        for k in range(h):
            col = "orange" if k < h - 3 else "amber" if k < h - 1 else "yellow"
            c.px(x, 50 - k, col)
    # the ball: steel shaded with the light from the top left
    cx, cy, r = 24, 31, 11
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 > r * r:
                continue
            lit = (-(x - cx) - (y - cy)) / r
            col = "silver" if lit > 0.5 else "gray" if lit > -0.3 else "steel"
            if d2 > (r - 1) ** 2:
                col = "slate"
            c.px(x, y, col)
    c.rows(cx - 6, cy - 7, ["ww.", "w.."], {"w": "white"})
    c.rect(10, 54, 38, 59, "rose")
    return c.img


SWAPS = {"Tex_CRT_Space": crt_pinball, "Tex_CRT_Maze": crt_dungeon, "Tex_Poster_Space": poster_ball}
# the neon invader on the back wall (meters, glTF axes: x right, y up)
INVADER_X = (-5.0, -3.7)
INVADER_Y = (2.4, 3.45)


def main():
    data = SRC.read_bytes()
    jlen = struct.unpack("<I", data[12:16])[0]
    gl = json.loads(data[20 : 20 + jlen])
    bstart = 20 + jlen + 8
    blen = struct.unpack("<I", data[20 + jlen : 24 + jlen])[0]
    binary = data[bstart : bstart + blen]
    views = gl["bufferViews"]

    def view_bytes(i):
        v = views[i]
        o = v.get("byteOffset", 0)
        return binary[o : o + v["byteLength"]]

    new_bytes = {}
    for im in gl["images"]:
        draw = SWAPS.get(im["name"])
        if not draw:
            continue
        old = Image.open(io.BytesIO(view_bytes(im["bufferView"])))
        art = draw()
        assert art.size == old.size, (im["name"], art.size, old.size)
        out = io.BytesIO()
        art.save(out, "PNG")
        new_bytes[im["bufferView"]] = out.getvalue()
        if len(sys.argv) > 1:
            art.resize((art.width * 8, art.height * 8), Image.NEAREST).save(Path(sys.argv[1]) / f"{im['name']}_x8.png")

    # drop the invader triangles from the green neon mesh
    node = next(n for n in gl["nodes"] if n.get("name") == "Arcade_A_Neon_Green")
    assert not any(k in node for k in ("rotation", "scale", "matrix")), "node must not be transformed"
    prim = gl["meshes"][node["mesh"]]["primitives"][0]
    pos_acc = gl["accessors"][prim["attributes"]["POSITION"]]
    idx_acc = gl["accessors"][prim["indices"]]
    pos_raw = view_bytes(pos_acc["bufferView"])[pos_acc.get("byteOffset", 0) :]
    pos = [struct.unpack_from("<3f", pos_raw, 12 * i) for i in range(pos_acc["count"])]
    fmt = {5123: "H", 5125: "I"}[idx_acc["componentType"]]
    size = struct.calcsize(fmt)
    idx_raw = view_bytes(idx_acc["bufferView"])[idx_acc.get("byteOffset", 0) :]
    idx = list(struct.unpack_from(f"<{idx_acc['count']}{fmt}", idx_raw))
    keep, dropped = [], []
    for t in range(0, len(idx), 3):
        tri = idx[t : t + 3]
        inside = all(INVADER_X[0] <= pos[k][0] <= INVADER_X[1] and INVADER_Y[0] <= pos[k][1] <= INVADER_Y[1] for k in tri)
        (dropped if inside else keep).extend(tri)
    assert dropped, "no invader triangles found"
    zs = [pos[k][2] for k in dropped]
    print(f"invader: dropped {len(dropped) // 3} triangles, front at z {min(zs):.3f} (back {max(zs):.3f})")
    idx_acc["count"] = len(keep)
    idx_acc.pop("byteOffset", None)
    new_bytes[idx_acc["bufferView"]] = struct.pack(f"<{len(keep)}{fmt}", *keep)

    # rebuild the binary chunk with the new bytes, 4-byte aligned
    out = bytearray()
    for i, v in enumerate(views):
        chunk = new_bytes.get(i, view_bytes(i))
        while len(out) % 4:
            out.append(0)
        v["byteOffset"] = len(out)
        v["byteLength"] = len(chunk)
        out += chunk
    while len(out) % 4:
        out.append(0)
    gl["buffers"][0]["byteLength"] = len(out)
    js = json.dumps(gl, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    glb = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(out))
    glb += struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
    DST.write_bytes(glb)
    print(f"wrote {DST} ({len(glb)} bytes)")


if __name__ == "__main__":
    main()
