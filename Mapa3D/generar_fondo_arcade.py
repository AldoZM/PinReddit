"""
Generador de Entorno 3D de Sala Arcade Retro 80s/90s para PinReddit (Mapa3D).

Construye un cuarto de arcade completo alrededor del mockup existente
(PinReddit_Mapa3D_v3.blend) sin modificar el generador de la mesa ni romper
exportar_fisica.py. Paleta alineada a Endesga 32, siluetas autenticas de
gabinetes 80s y geometria optimizada (fusionada por material en el GLB) para
correr fluido en Three.js (toon + pixel art 288x512 en movil).

Salidas en Mapa3D/:
  - PinReddit_EscenaArcade.blend  (mesa PinReddit + entorno arcade editable)
  - fondo_arcade.glb              (SOLO entorno arcade, fusionado por material, listo x200)
  - PinReddit_FondoArcade.fbx     (entorno arcade en FBX)

Uso (Windows Blender 4.5 o macOS Blender 5.x):
  blender --background --factory-startup --python generar_fondo_arcade.py
"""

import math
import os
import tempfile
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Rutas y escala compartida con generar_mapa_pinball.py (1 px = 0.005 m)
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PINBALL_BLEND = os.path.join(SCRIPT_DIR, "PinReddit_Mapa3D_v3.blend")
SCENE_BLEND = os.path.join(SCRIPT_DIR, "PinReddit_EscenaArcade.blend")
ARCADE_GLB = os.path.join(SCRIPT_DIR, "fondo_arcade.glb")
ARCADE_FBX = os.path.join(SCRIPT_DIR, "PinReddit_FondoArcade.fbx")

# Referencia del gabinete hero en metros Blender:
#   X: -1.03 .. +1.12 (centro +0.045, botones en -1.067 y +1.158)
#   Y: -2.05 .. +2.08 (plunger hasta -2.287)
#   Z: -0.20 .. +0.54 (playfield en Z=0.0)
FLOOR_Z = -1.58
HERO_CX = 0.045

# Paleta Endesga 32 (exacta a prueba/src/render.js)
E32 = {
    "void": "#181425",
    "navy": "#262b44",
    "slate": "#3a4466",
    "steel": "#5a6988",
    "silver": "#8b9bb4",
    "chrome": "#c0cbdc",
    "white": "#ffffff",
    "plum": "#3e2731",
    "mahogany": "#733e39",
    "purple": "#68386c",
    "magenta": "#b55088",
    "hotpink": "#ff0044",
    "coral": "#f6757a",
    "red": "#e43b44",
    "crimson": "#a22633",
    "orange": "#f77622",
    "amber": "#feae34",
    "yellow": "#fee761",
    "green": "#63c74d",
    "emerald": "#3e8948",
    "darkgreen": "#265c42",
    "darkteal": "#193c3e",
    "cobalt": "#124e89",
    "blue": "#0099db",
    "cyan": "#2ce8f5",
}


# ---------------------------------------------------------------------------
# Utilidades de color, texturas PNG empaquetadas y materiales
# ---------------------------------------------------------------------------
def hex_to_srgb_tuple(h, alpha=1.0):
    h = h.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(h, alpha=1.0):
    r, g, b, a = hex_to_srgb_tuple(h, alpha)
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), a)


def ensure_nodes(datablock):
    if getattr(datablock, "node_tree", None) is None and hasattr(datablock, "use_nodes"):
        datablock.use_nodes = True


def make_pixel_image(name, w, h, draw_fn, tmp_dir):
    """
    Crea una textura pixel-art RGBA, la guarda temporalmente como PNG real y
    la empaqueta con img.pack() para garantizar carga confiable en Blender 4.5,
    GLB y FBX (evitando el bug de imagenes generadas en negro).
    """
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    buf = [0.0] * (w * h * 4)

    def put(px, py, hex_col, a=1.0):
        if 0 <= px < w and 0 <= py < h:
            r, g, b, al = hex_to_srgb_tuple(hex_col, a)
            idx = (py * w + px) * 4
            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = al

    def rect(x0, y0, x1, y1, hex_col):
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                put(x, y, hex_col)

    draw_fn(w, h, put, rect)
    img.pixels.foreach_set(buf)
    img.update()
    png_path = os.path.join(tmp_dir, f"{name}.png")
    img.filepath_raw = png_path
    img.file_format = "PNG"
    img.save()
    img.reload()
    img.colorspace_settings.name = "sRGB"
    img.pack()
    return img


def build_textures(tmp_dir):
    tex = {}

    # 1) Alfombra cosmica arcade 80s/90s (128x128 tileable, contraste legible en EEVEE y pixel art)
    def draw_carpet(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        # Base con cuadricula retro muy oscura (#262b44)
        for y in range(0, h, 16):
            for x in range(0, w, 2):
                put(x, y, E32["navy"])
        for x in range(0, w, 16):
            for y in range(0, h, 2):
                put(x, y, E32["navy"])

        # Rombos neon cian/azul (trazo de 3 px para leerse a distancia)
        for cx, cy, col in [(24, 26, E32["blue"]), (88, 82, E32["cyan"]), (106, 22, E32["blue"])]:
            for d in range(-9, 10):
                ad = abs(d)
                for dx, dy in [(d, 9 - ad), (d, -(9 - ad))]:
                    for ox in range(2):
                        for oy in range(2):
                            put((cx + dx + ox) % w, (cy + dy + oy) % h, col)

        # Zigzags 80s magenta / hotpink (trazo grueso)
        for sx, sy, col in [(48, 30, E32["magenta"]), (10, 94, E32["hotpink"]), (68, 110, E32["magenta"])]:
            for i in range(24):
                ox = i
                oy = (i % 8) if (i // 8) % 2 == 0 else (7 - (i % 8))
                for t in range(3):
                    put((sx + ox) % w, (sy + oy + t) % h, col)

        # Estrellas retro ambar/amarillo
        for sx, sy, col in [(36, 72, E32["amber"]), (110, 104, E32["yellow"]), (18, 58, E32["amber"]), (80, 44, E32["yellow"])]:
            for d in range(-6, 7):
                put((sx + d) % w, sy % h, col)
                put((sx + d) % w, (sy + 1) % h, col)
                put(sx % w, (sy + d) % h, col)
                put((sx + 1) % w, (sy + d) % h, col)
            rect(sx - 1, sy - 1, sx + 3, sy + 3, E32["white"])

        # Triangulos morados / esmeralda
        for tx, ty, col in [(56, 86, E32["purple"]), (116, 56, E32["purple"]), (38, 10, E32["emerald"])]:
            for row in range(8):
                for dx in range(-row, row + 1):
                    if abs(dx) >= row - 1 or row >= 6:
                        put((tx + dx) % w, (ty + row) % h, col)

        # Confeti suelto
        dots = [
            (8, 10, E32["purple"]), (64, 14, E32["cyan"]), (96, 48, E32["hotpink"]),
            (46, 114, E32["blue"]), (28, 116, E32["purple"]), (120, 82, E32["amber"]),
            (6, 74, E32["cyan"]), (66, 62, E32["purple"]), (98, 120, E32["hotpink"]),
        ]
        for dx, dy, col in dots:
            rect(dx, dy, dx + 3, dy + 3, col)

    tex["carpet"] = make_pixel_image("Tex_ArcadeCarpet", 128, 128, draw_carpet, tmp_dir)

    # 2) CRT 1: Space Shooter retro (64x64)
    def draw_crt_space(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        for sx, sy in [(6, 52), (18, 44), (50, 50), (38, 28), (12, 22), (56, 18), (28, 12), (44, 58)]:
            rect(sx, sy, sx + 2, sy + 2, E32["silver"])
        rect(4, 57, 24, 61, E32["red"])
        rect(38, 57, 60, 61, E32["yellow"])
        for ry, col in [(45, E32["hotpink"]), (35, E32["cyan"]), (25, E32["green"])]:
            for col_i in range(4):
                ax = 8 + col_i * 13
                rect(ax, ry, ax + 9, ry + 6, col)
                rect(ax + 2, ry + 2, ax + 4, ry + 4, E32["void"])
                rect(ax + 5, ry + 2, ax + 7, ry + 4, E32["void"])
                rect(ax - 1, ry - 2, ax + 1, ry, col)
                rect(ax + 8, ry - 2, ax + 10, ry, col)
        rect(30, 14, 34, 26, E32["yellow"])
        rect(25, 5, 39, 10, E32["cyan"])
        rect(29, 10, 35, 14, E32["white"])
        for bx in (8, 46):
            rect(bx, 13, bx + 10, 18, E32["emerald"])

    tex["crt_space"] = make_pixel_image("Tex_CRT_Space", 64, 64, draw_crt_space, tmp_dir)

    # 3) CRT 2: Laberinto neon estilo Pac-Man (64x64)
    def draw_crt_maze(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        rect(3, 3, 61, 6, E32["blue"])
        rect(3, 56, 61, 59, E32["blue"])
        rect(3, 3, 6, 59, E32["blue"])
        rect(58, 3, 61, 59, E32["blue"])
        for bx0, by0, bx1, by1 in [
            (11, 41, 26, 50), (38, 41, 53, 50),
            (11, 13, 23, 24), (41, 13, 53, 24),
            (24, 27, 40, 37),
        ]:
            rect(bx0, by0, bx1, by1, E32["blue"])
            rect(bx0 + 2, by0 + 2, bx1 - 2, by1 - 2, E32["void"])
        for x in range(8, 56, 6):
            rect(x, 52, x + 2, 54, E32["yellow"])
            rect(x, 8, x + 2, 10, E32["yellow"])
        for y in range(12, 52, 6):
            rect(8, y, 10, y + 2, E32["yellow"])
            rect(54, y, 56, y + 2, E32["yellow"])
        rect(15, 28, 22, 35, E32["yellow"])
        rect(19, 30, 22, 33, E32["void"])
        rect(42, 29, 49, 36, E32["hotpink"])
        rect(28, 15, 35, 22, E32["cyan"])
        rect(43, 47, 50, 54, E32["orange"])

    tex["crt_maze"] = make_pixel_image("Tex_CRT_Maze", 64, 64, draw_crt_maze, tmp_dir)

    # 4) CRT 3: Outrun / Synthwave Racing (64x64)
    def draw_crt_synth(w, h, put, rect):
        rect(0, 32, 64, 64, E32["void"])
        rect(0, 32, 64, 44, E32["purple"])
        rect(0, 32, 64, 37, E32["magenta"])
        for y in range(32, 56):
            for x in range(18, 46):
                if (x - 32) ** 2 + (y - 40) ** 2 <= 12 ** 2:
                    if y % 3 != 0 or y > 44:
                        put(x, y, E32["yellow"] if y > 42 else E32["amber"])
        rect(0, 0, 64, 32, E32["navy"])
        for y in range(0, 32, 4):
            rect(0, y, 64, y + 1, E32["hotpink"])
        for y in range(0, 32):
            hw = int(25 - y * 0.65)
            rect(32 - hw, y, 32 + hw, y + 1, E32["plum"])
            rect(32 - hw, y, 32 - hw + 2, y + 1, E32["cyan"])
            rect(32 + hw - 2, y, 32 + hw, y + 1, E32["cyan"])
            if (y // 4) % 2 == 0:
                rect(31, y, 33, y + 1, E32["yellow"])
        rect(23, 4, 41, 12, E32["red"])
        rect(26, 12, 38, 17, E32["coral"])
        rect(25, 6, 30, 9, E32["yellow"])
        rect(34, 6, 39, 9, E32["yellow"])

    tex["crt_synth"] = make_pixel_image("Tex_CRT_Synth", 64, 64, draw_crt_synth, tmp_dir)

    # 5) CRT 4: Beat'em up / Dungeon Arcade (64x64)
    def draw_crt_dungeon(w, h, put, rect):
        rect(0, 0, w, h, E32["plum"])
        rect(0, 0, 64, 22, E32["navy"])
        rect(0, 22, 64, 26, E32["amber"])
        rect(4, 55, 27, 60, E32["green"])
        rect(37, 55, 60, 60, E32["red"])
        rect(29, 54, 35, 61, E32["yellow"])
        rect(11, 24, 22, 41, E32["cyan"])
        rect(14, 41, 20, 47, E32["white"])
        rect(22, 33, 33, 37, E32["yellow"])
        rect(39, 24, 55, 45, E32["crimson"])
        rect(42, 38, 47, 42, E32["yellow"])
        rect(32, 31, 40, 38, E32["orange"])

    tex["crt_dungeon"] = make_pixel_image("Tex_CRT_Dungeon", 64, 64, draw_crt_dungeon, tmp_dir)

    # 6) Backglass para el pinball vecino (64x48)
    def draw_backglass(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        rect(2, 2, w - 2, h - 2, E32["cobalt"])
        # Rayos synth en abanico
        rect(2, 16, w - 2, 28, E32["purple"])
        # Planeta/sol neon central
        for y in range(14, 38):
            for x in range(20, 44):
                if (x - 32) ** 2 + (y - 26) ** 2 <= 10 ** 2:
                    put(x, y, E32["yellow"] if y > 26 else E32["hotpink"])
        # Anillo cian diagonal
        for x in range(10, 54):
            y = int(20 + (x - 32) * 0.25)
            rect(x, y, x + 2, y + 2, E32["cyan"])
        # Banner de titulo retro arriba
        rect(6, 36, 58, 44, E32["void"])
        for i in range(6):
            bx = 9 + i * 8
            rect(bx, 38, bx + 6, 43, E32["yellow"] if i % 2 == 0 else E32["cyan"])
        # Marco neon magenta
        rect(0, 0, w, 2, E32["hotpink"])
        rect(0, h - 2, w, h, E32["hotpink"])
        rect(0, 0, 2, h, E32["hotpink"])
        rect(w - 2, 0, w, h, E32["hotpink"])

    tex["backglass"] = make_pixel_image("Tex_NeighborBackglass", 64, 48, draw_backglass, tmp_dir)

    # 7) Marquees luminosos (64x24)
    def make_marquee(name, bg, stripe, text_col, accent):
        def draw(w, h, put, rect):
            rect(0, 0, w, h, bg)
            rect(0, 0, w, 3, stripe)
            rect(0, h - 3, w, h, stripe)
            rect(0, 0, 3, h, stripe)
            rect(w - 3, 0, w, h, stripe)
            for i in range(6):
                bx = 7 + i * 8
                rect(bx, 6, bx + 6, 18, text_col)
                rect(bx + 2, 9, bx + 4, 15, bg if i % 2 == 0 else accent)
            rect(5, 4, 13, 6, accent)
            rect(w - 13, h - 6, w - 5, h - 4, accent)

        return make_pixel_image(name, 64, 24, draw, tmp_dir)

    tex["marq_cyan"] = make_marquee("Tex_Marq_Cyan", E32["cobalt"], E32["cyan"], E32["yellow"], E32["hotpink"])
    tex["marq_pink"] = make_marquee("Tex_Marq_Pink", E32["purple"], E32["hotpink"], E32["cyan"], E32["yellow"])
    tex["marq_gold"] = make_marquee("Tex_Marq_Gold", E32["crimson"], E32["amber"], E32["yellow"], E32["white"])
    tex["marq_green"] = make_marquee("Tex_Marq_Green", E32["darkteal"], E32["green"], E32["yellow"], E32["cyan"])

    # 8) Posters retro en paredes (48x64)
    def draw_poster_synth(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        rect(2, 2, w - 2, h - 2, E32["navy"])
        rect(2, 24, w - 2, 44, E32["purple"])
        for y in range(26, 48):
            for x in range(12, 36):
                if (x - 24) ** 2 + (y - 36) ** 2 <= 10 ** 2:
                    put(x, y, E32["yellow"] if y > 38 else E32["orange"])
        for y in range(4, 24, 4):
            rect(2, y, w - 2, y + 1, E32["hotpink"])
        rect(8, 52, 40, 58, E32["cyan"])

    def draw_poster_space(w, h, put, rect):
        rect(0, 0, w, h, E32["void"])
        rect(2, 2, w - 2, h - 2, E32["cobalt"])
        rect(14, 24, 34, 38, E32["green"])
        rect(18, 30, 22, 34, E32["void"])
        rect(26, 30, 30, 34, E32["void"])
        rect(10, 20, 14, 28, E32["green"])
        rect(34, 20, 38, 28, E32["green"])
        rect(8, 50, 40, 57, E32["yellow"])
        rect(12, 8, 36, 14, E32["hotpink"])

    tex["poster_synth"] = make_pixel_image("Tex_Poster_Synth", 48, 64, draw_poster_synth, tmp_dir)
    tex["poster_space"] = make_pixel_image("Tex_Poster_Space", 48, 64, draw_poster_space, tmp_dir)

    return tex


def make_mat(name, hex_col, metallic=0.1, roughness=0.5, emission_hex=None, emission_strength=0.0, image=None, emit_image=False):
    mat = bpy.data.materials.new(name=name)
    ensure_nodes(mat)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    rgba = hex_to_linear_rgba(hex_col)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if image is not None:
            tex_node = nt.nodes.new("ShaderNodeTexImage")
            tex_node.image = image
            tex_node.interpolation = "Closest"
            nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
            if emit_image and "Emission Color" in bsdf.inputs:
                nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
                if "Emission Strength" in bsdf.inputs:
                    bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif emission_hex and emission_strength > 0.0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(emission_hex)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    mat.diffuse_color = rgba
    return mat


def build_arcade_materials(tex):
    return {
        # Alfombra con leve emision propia para que el patron retro se lea aun en sombra
        "carpet": make_mat("A_Carpet", E32["white"], metallic=0.0, roughness=0.90, emission_strength=0.28, image=tex["carpet"], emit_image=True),
        "wall_dark": make_mat("A_Wall_Dark", E32["void"], metallic=0.05, roughness=0.82),
        "wall_panel": make_mat("A_Wall_Panel", E32["navy"], metallic=0.08, roughness=0.72),
        "wall_pilaster": make_mat("A_Wall_Pilaster", E32["slate"], metallic=0.15, roughness=0.58),
        "ceiling": make_mat("A_Ceiling", E32["void"], metallic=0.05, roughness=0.88),
        # Metales y herrajes
        "dark_metal": make_mat("A_Dark_Metal", E32["navy"], metallic=0.72, roughness=0.40),
        "steel": make_mat("A_Steel", E32["steel"], metallic=0.84, roughness=0.30),
        "silver": make_mat("A_Silver_Leg", E32["silver"], metallic=0.90, roughness=0.22),
        "chrome": make_mat("A_Chrome", E32["chrome"], metallic=0.95, roughness=0.14),
        "hero_wood": make_mat("A_Hero_LowerCab", "#1b1428", metallic=0.14, roughness=0.38),
        "hero_bronze": make_mat("A_Hero_Bronze", "#524022", metallic=0.72, roughness=0.32),
        # Carcasas de gabinetes vecinos
        "cab_navy": make_mat("A_Cab_Navy", E32["navy"], metallic=0.12, roughness=0.48),
        "cab_purple": make_mat("A_Cab_Purple", E32["purple"], metallic=0.12, roughness=0.48),
        "cab_cobalt": make_mat("A_Cab_Cobalt", E32["cobalt"], metallic=0.12, roughness=0.48),
        "cab_crimson": make_mat("A_Cab_Crimson", E32["crimson"], metallic=0.12, roughness=0.48),
        "cab_teal": make_mat("A_Cab_Teal", E32["darkteal"], metallic=0.12, roughness=0.48),
        "vinyl_red": make_mat("A_Stool_Red", E32["crimson"], metallic=0.05, roughness=0.42),
        "vinyl_purple": make_mat("A_Stool_Purple", E32["purple"], metallic=0.05, roughness=0.42),
        # Peluches de la Claw Machine (tonos mate sin emision excesiva para no robar foco al tablero)
        "plush_pink": make_mat("A_Plush_Pink", E32["magenta"], metallic=0.0, roughness=0.78),
        "plush_cyan": make_mat("A_Plush_Cyan", E32["blue"], metallic=0.0, roughness=0.78),
        "plush_amber": make_mat("A_Plush_Amber", E32["amber"], metallic=0.0, roughness=0.78),
        "plush_green": make_mat("A_Plush_Green", E32["emerald"], metallic=0.0, roughness=0.78),
        "plush_coral": make_mat("A_Plush_Coral", E32["coral"], metallic=0.0, roughness=0.78),
        # Neones y acentos emisivos Endesga 32
        "neon_cyan": make_mat("A_Neon_Cyan", E32["cyan"], metallic=0.05, roughness=0.2, emission_hex=E32["cyan"], emission_strength=3.0),
        "neon_blue": make_mat("A_Neon_Blue", E32["blue"], metallic=0.05, roughness=0.2, emission_hex=E32["blue"], emission_strength=2.4),
        "neon_pink": make_mat("A_Neon_Pink", E32["hotpink"], metallic=0.05, roughness=0.2, emission_hex=E32["hotpink"], emission_strength=3.0),
        "neon_magenta": make_mat("A_Neon_Magenta", E32["magenta"], metallic=0.05, roughness=0.2, emission_hex=E32["magenta"], emission_strength=2.2),
        "neon_amber": make_mat("A_Neon_Amber", E32["amber"], metallic=0.05, roughness=0.2, emission_hex=E32["amber"], emission_strength=2.6),
        "neon_yellow": make_mat("A_Neon_Yellow", E32["yellow"], metallic=0.05, roughness=0.2, emission_hex=E32["yellow"], emission_strength=2.6),
        "neon_green": make_mat("A_Neon_Green", E32["green"], metallic=0.05, roughness=0.2, emission_hex=E32["green"], emission_strength=2.6),
        "btn_red": make_mat("A_Btn_Red", E32["red"], metallic=0.05, roughness=0.3, emission_hex=E32["red"], emission_strength=0.9),
        "btn_cyan": make_mat("A_Btn_Cyan", E32["cyan"], metallic=0.05, roughness=0.3, emission_hex=E32["cyan"], emission_strength=0.9),
        "btn_yellow": make_mat("A_Btn_Yellow", E32["yellow"], metallic=0.05, roughness=0.3, emission_hex=E32["yellow"], emission_strength=0.9),
        # Pantallas CRT, backglass, marquees y posters (texturas reales empaquetadas)
        "crt_space": make_mat("A_CRT_Space", E32["white"], metallic=0.0, roughness=0.22, emission_strength=1.55, image=tex["crt_space"], emit_image=True),
        "crt_maze": make_mat("A_CRT_Maze", E32["white"], metallic=0.0, roughness=0.22, emission_strength=1.55, image=tex["crt_maze"], emit_image=True),
        "crt_synth": make_mat("A_CRT_Synth", E32["white"], metallic=0.0, roughness=0.22, emission_strength=1.55, image=tex["crt_synth"], emit_image=True),
        "crt_dungeon": make_mat("A_CRT_Dungeon", E32["white"], metallic=0.0, roughness=0.22, emission_strength=1.55, image=tex["crt_dungeon"], emit_image=True),
        "backglass": make_mat("A_Neighbor_Backglass", E32["white"], metallic=0.0, roughness=0.25, emission_strength=1.40, image=tex["backglass"], emit_image=True),
        "marq_cyan": make_mat("A_Marq_Cyan", E32["white"], metallic=0.0, roughness=0.25, emission_strength=1.90, image=tex["marq_cyan"], emit_image=True),
        "marq_pink": make_mat("A_Marq_Pink", E32["white"], metallic=0.0, roughness=0.25, emission_strength=1.90, image=tex["marq_pink"], emit_image=True),
        "marq_gold": make_mat("A_Marq_Gold", E32["white"], metallic=0.0, roughness=0.25, emission_strength=1.90, image=tex["marq_gold"], emit_image=True),
        "marq_green": make_mat("A_Marq_Green", E32["white"], metallic=0.0, roughness=0.25, emission_strength=1.90, image=tex["marq_green"], emit_image=True),
        "poster_synth": make_mat("A_Poster_Synth", E32["white"], metallic=0.0, roughness=0.55, emission_strength=0.45, image=tex["poster_synth"], emit_image=True),
        "poster_space": make_mat("A_Poster_Space", E32["white"], metallic=0.0, roughness=0.55, emission_strength=0.45, image=tex["poster_space"], emit_image=True),
    }


# ---------------------------------------------------------------------------
# Helpers de geometria
# ---------------------------------------------------------------------------
def get_or_create_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def finalize_bmesh(name, bm, mat, col, smooth=False, recalc_normals=True):
    if recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def add_box_m(name, x0, x1, y0, y1, z0, z1, mat, col, parent=None):
    bm = bmesh.new()
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    xf = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    obj = finalize_bmesh(name, bm, mat, col)
    if parent is not None:
        obj.parent = parent
    return obj


def add_extruded_yz_profile(name, yz_pts, x0, x1, mat, col, parent=None):
    """Extruye un poligono en el plano YZ a lo largo de [x0..x1] (ideal para siluetas de gabinete 80s)."""
    bm = bmesh.new()
    v_left = [bm.verts.new((x0, y, z)) for (y, z) in yz_pts]
    v_right = [bm.verts.new((x1, y, z)) for (y, z) in yz_pts]
    n = len(yz_pts)
    bm.faces.new(v_left)
    bm.faces.new(list(reversed(v_right)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_left[i], v_right[i], v_right[j], v_left[j]))
    obj = finalize_bmesh(name, bm, mat, col)
    if parent is not None:
        obj.parent = parent
    return obj


def add_quad_uv(name, p0, p1, p2, p3, mat, col, uv_scale=(1.0, 1.0), parent=None):
    """Plano cuadrilatero con normal explicita CCW (sin recalc_face_normals para evitar backface-cull en Three.js)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = [bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
    face = bm.faces.new(verts)
    su, sv = uv_scale
    uvs = [(0.0, 0.0), (su, 0.0), (su, sv), (0.0, sv)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    obj = finalize_bmesh(name, bm, mat, col, recalc_normals=False)
    if parent is not None:
        obj.parent = parent
    return obj


def add_cyl_m(name, cx, cy, z0, z1, r0, r1, mat, col, segments=12, smooth=True, parent=None):
    bm = bmesh.new()
    depth = abs(z1 - z0)
    cz = 0.5 * (z0 + z1)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=segments,
        radius1=r0,
        radius2=r1,
        depth=depth,
        matrix=Matrix.Translation((cx, cy, cz)),
    )
    obj = finalize_bmesh(name, bm, mat, col, smooth=smooth)
    if parent is not None:
        obj.parent = parent
    return obj


def make_group_root(name, loc, rot_z_deg, col):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.25
    empty.location = Vector(loc)
    empty.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    link_obj(empty, col)
    return empty


# ---------------------------------------------------------------------------
# 1. Piso de Alfombra Arcade + Base/Patas/Monedero del Gabinete Hero
# ---------------------------------------------------------------------------
def build_floor_and_hero_stand(mats, col):
    # Alfombra cosmica 80s/90s (-6.4..+6.4, -6.0..+6.9)
    add_quad_uv(
        "Arcade_CarpetFloor",
        (-6.40, -6.00, FLOOR_Z),
        (6.40, -6.00, FLOOR_Z),
        (6.40, 6.90, FLOOR_Z),
        (-6.40, 6.90, FLOOR_Z),
        mats["carpet"],
        col,
        uv_scale=(5.0, 5.0),
    )

    # Zocalos y neon discreto a ras de piso
    add_box_m("Arcade_FloorTrim_Back", -6.30, 6.30, 6.56, 6.72, FLOOR_Z, FLOOR_Z + 0.14, mats["wall_pilaster"], col)
    add_box_m("Arcade_FloorTrim_Left", -6.38, -6.22, -6.00, 6.70, FLOOR_Z, FLOOR_Z + 0.14, mats["wall_pilaster"], col)
    add_box_m("Arcade_FloorTrim_Right", 6.22, 6.38, -6.00, 6.70, FLOOR_Z, FLOOR_Z + 0.14, mats["wall_pilaster"], col)
    add_box_m("Arcade_FloorNeon_Back", -6.10, 6.10, 6.53, 6.57, FLOOR_Z + 0.04, FLOOR_Z + 0.08, mats["neon_blue"], col)

    # Extension inferior del gabinete hero PinReddit (debajo de Z = -0.20)
    add_box_m("HeroCab_LowerBody", -1.03, 1.12, -1.98, 2.06, -0.68, -0.20, mats["hero_wood"], col)
    add_box_m("HeroCab_LowerTrim_L", -1.045, -1.025, -1.92, 2.00, -0.48, -0.38, mats["hero_bronze"], col)
    add_box_m("HeroCab_LowerTrim_R", 1.115, 1.135, -1.92, 2.00, -0.48, -0.38, mats["hero_bronze"], col)
    add_box_m("HeroCab_NeonUnderGlow_L", -1.035, -1.01, -1.80, 1.88, -0.69, -0.64, mats["neon_magenta"], col)
    add_box_m("HeroCab_NeonUnderGlow_R", 1.10, 1.125, -1.80, 1.88, -0.69, -0.64, mats["neon_cyan"], col)

    # Puerta de monedas frontal
    cd_cx = HERO_CX - 0.10
    add_box_m("HeroCab_CoinDoor_Frame", cd_cx - 0.42, cd_cx + 0.42, -2.02, -1.97, -0.64, -0.24, mats["dark_metal"], col)
    add_box_m("HeroCab_CoinDoor_Panel", cd_cx - 0.36, cd_cx + 0.36, -2.035, -2.01, -0.60, -0.28, mats["steel"], col)
    for idx, ox in enumerate((-0.15, 0.15)):
        add_box_m(f"HeroCab_CoinSlotBezel_{idx+1}", cd_cx + ox - 0.08, cd_cx + ox + 0.08, -2.055, -2.03, -0.42, -0.31, mats["dark_metal"], col)
        add_box_m(f"HeroCab_CoinSlotGlow_{idx+1}", cd_cx + ox - 0.055, cd_cx + ox + 0.055, -2.062, -2.045, -0.40, -0.33, mats["neon_amber"], col)
        add_box_m(f"HeroCab_CoinReturn_{idx+1}", cd_cx + ox - 0.06, cd_cx + ox + 0.06, -2.05, -2.03, -0.56, -0.47, mats["dark_metal"], col)

    # 4 Patas metalicas apoyadas en FLOOR_Z
    for tag, lx, ly in [("FL", -0.96, -1.90), ("FR", 1.05, -1.90), ("BL", -0.96, 1.98), ("BR", 1.05, 1.98)]:
        add_box_m(f"HeroCab_LegPlate_{tag}", lx - 0.11, lx + 0.11, ly - 0.11, ly + 0.11, -0.66, -0.22, mats["steel"], col)
        add_box_m(f"HeroCab_Leg_{tag}", lx - 0.065, lx + 0.065, ly - 0.065, ly + 0.065, FLOOR_Z + 0.06, -0.24, mats["silver"], col)
        add_cyl_m(f"HeroCab_Foot_{tag}", lx, ly, FLOOR_Z, FLOOR_Z + 0.07, 0.10, 0.08, mats["dark_metal"], col, segments=10, smooth=False)


# ---------------------------------------------------------------------------
# 2. Maquinas Arcade Vecinas (Silueta Autentica 80s + Pinball + Claw Machine)
# ---------------------------------------------------------------------------
def build_upright_arcade_cabinet(name, loc, rot_z_deg, body_mat, trim_mat, crt_mat, marq_mat, mats, col):
    """
    Gabinete arcade CRT vertical con silueta autentica esculpida de los 80s
    (base angosta, repisa de controles, pantalla retraida inclinada y visera marquee).
    Origen local en (0, 0, FLOOR_Z), frente mirando hacia -Y.
    """
    root = make_group_root(name, (loc[0], loc[1], FLOOR_Z), rot_z_deg, col)
    w = 0.78  # ancho total 1.56 m

    # Perfil lateral clasico 80s (plano YZ, frente en -Y, respaldo en +Y)
    side_profile = [
        (-0.62, 0.08),   # pie frontal
        (-0.66, 1.24),   # frente inferior hasta bajo controles
        (-0.94, 1.38),   # punta frontal panel controles
        (-0.92, 1.54),   # borde superior controles
        (-0.56, 1.62),   # entrada nicho pantalla CRT
        (-0.34, 2.52),   # tope inclinado pantalla CRT
        (-0.78, 2.66),   # voladizo inferior del marquee
        (-0.84, 3.06),   # punta superior del marquee
        (0.56, 2.86),    # techo trasero en pendiente suave
        (0.66, 0.08),    # esquina inferior trasera
    ]
    # Paredes laterales esculpidas (izquierda y derecha)
    add_extruded_yz_profile(f"{name}_SidePanel_L", side_profile, -w, -w + 0.10, body_mat, col, parent=root)
    add_extruded_yz_profile(f"{name}_SidePanel_R", side_profile, w - 0.10, w, body_mat, col, parent=root)

    # T-molding luminoso en el borde frontal de las tapas laterales
    tmold_pts = [
        (-0.66, 0.08), (-0.70, 1.24), (-0.97, 1.38), (-0.95, 1.55),
        (-0.58, 1.63), (-0.37, 2.52), (-0.81, 2.66), (-0.87, 3.07),
        (-0.81, 3.08), (-0.75, 2.68), (-0.31, 2.53), (-0.53, 1.61),
        (-0.89, 1.53), (-0.91, 1.39), (-0.63, 1.24), (-0.60, 0.08),
    ]
    add_extruded_yz_profile(f"{name}_TMold_L", tmold_pts, -w - 0.014, -w + 0.015, trim_mat, col, parent=root)
    add_extruded_yz_profile(f"{name}_TMold_R", tmold_pts, w - 0.015, w + 0.014, trim_mat, col, parent=root)

    # Franja diagonal retro en los costados (solo en gabinetes angulados para no generar picos de canto en vista frontal)
    if abs(rot_z_deg) > 1.0:
        stripe_a = [(-0.56, 0.62), (0.56, 1.16), (0.56, 1.32), (-0.56, 0.78)]
        stripe_b = [(-0.46, 0.94), (0.56, 1.44), (0.56, 1.54), (-0.46, 1.04)]
        add_extruded_yz_profile(f"{name}_SideArtA_L", stripe_a, -w - 0.004, -w + 0.001, trim_mat, col, parent=root)
        add_extruded_yz_profile(f"{name}_SideArtA_R", stripe_a, w - 0.001, w + 0.004, trim_mat, col, parent=root)
        add_extruded_yz_profile(f"{name}_SideArtB_L", stripe_b, -w - 0.004, -w + 0.001, mats["neon_amber"], col, parent=root)
        add_extruded_yz_profile(f"{name}_SideArtB_R", stripe_b, w - 0.001, w + 0.004, mats["neon_amber"], col, parent=root)

    # Zocalo, cuerpo central y respaldo
    add_box_m(f"{name}_Plinth", -w + 0.04, w - 0.04, -0.58, 0.62, 0.0, 0.10, mats["dark_metal"], col, parent=root)
    add_box_m(f"{name}_LowerFront", -w + 0.09, w - 0.09, -0.64, 0.64, 0.10, 1.36, body_mat, col, parent=root)
    add_box_m(f"{name}_BackBox", -w + 0.09, w - 0.09, -0.18, 0.62, 1.36, 2.84, body_mat, col, parent=root)
    # Techo inclinado siguiendo la visera
    hood_profile = [(-0.78, 2.66), (-0.84, 3.06), (0.56, 2.86), (0.56, 2.66)]
    add_extruded_yz_profile(f"{name}_TopHood", hood_profile, -w + 0.08, w - 0.08, body_mat, col, parent=root)

    # Puerta de monedas con ranuras ambar
    add_box_m(f"{name}_CoinFrame", -0.32, 0.32, -0.67, -0.63, 0.38, 1.02, mats["dark_metal"], col, parent=root)
    for idx, ox in enumerate((-0.11, 0.11)):
        add_box_m(f"{name}_CoinGlow_{idx+1}", ox - 0.045, ox + 0.045, -0.69, -0.66, 0.78, 0.89, mats["neon_amber"], col, parent=root)

    # Panel de controles con joysticks y botones
    add_box_m(f"{name}_CtrlDeck", -w + 0.08, w - 0.08, -0.92, -0.50, 1.36, 1.54, mats["dark_metal"], col, parent=root)
    add_box_m(f"{name}_CtrlStrip", -w + 0.06, w - 0.06, -0.945, -0.91, 1.40, 1.50, trim_mat, col, parent=root)
    for j_idx, (jx, jmat) in enumerate([(-0.38, mats["btn_red"]), (0.12, mats["btn_cyan"])]):
        add_cyl_m(f"{name}_Stick_{j_idx+1}", jx, -0.76, 1.54, 1.69, 0.020, 0.020, mats["chrome"], col, segments=8, parent=root)
        add_cyl_m(f"{name}_Knob_{j_idx+1}", jx, -0.76, 1.68, 1.77, 0.052, 0.045, jmat, col, segments=10, parent=root)
        for b_idx, (bx, by, bmat) in enumerate([
            (jx + 0.16, -0.80, mats["btn_yellow"]),
            (jx + 0.26, -0.74, mats["btn_red"]),
            (jx + 0.35, -0.80, mats["btn_cyan"]),
        ]):
            add_cyl_m(f"{name}_Btn_{j_idx+1}_{b_idx+1}", bx, by, 1.54, 1.585, 0.034, 0.031, bmat, col, segments=8, parent=root)

    # Marco CRT oscuro + pantalla CRT inclinada con arte pixel luminoso!
    bezel_profile = [(-0.56, 1.56), (-0.34, 2.58), (-0.16, 2.58), (-0.16, 1.56)]
    add_extruded_yz_profile(f"{name}_CRTBezel", bezel_profile, -w + 0.09, w - 0.09, mats["dark_metal"], col, parent=root)
    add_quad_uv(
        f"{name}_CRTScreen",
        (-w + 0.18, -0.56, 1.67),
        (w - 0.18, -0.56, 1.67),
        (w - 0.18, -0.37, 2.47),
        (-w + 0.18, -0.37, 2.47),
        crt_mat,
        col,
        parent=root,
    )

    # Marquee superior iluminado
    add_quad_uv(
        f"{name}_MarqueeArt",
        (-w + 0.11, -0.80, 2.70),
        (w - 0.11, -0.80, 2.70),
        (w - 0.11, -0.85, 3.02),
        (-w + 0.11, -0.85, 3.02),
        marq_mat,
        col,
        parent=root,
    )
    return root


def build_neighbor_pinball(name, loc, rot_z_deg, body_mat, trim_mat, backglass_mat, mats, col):
    """Maquina de pinball vecina (retro 80s con backglass iluminado y DMD ambar)."""
    root = make_group_root(name, (loc[0], loc[1], FLOOR_Z), rot_z_deg, col)
    hw = 1.00
    y_front, y_back = -1.88, 2.02
    z_bot, z_top = 0.92, 1.68

    for tag, lx, ly in [("FL", -hw + 0.08, y_front + 0.10), ("FR", hw - 0.08, y_front + 0.10),
                        ("BL", -hw + 0.08, y_back - 0.10), ("BR", hw - 0.08, y_back - 0.10)]:
        add_box_m(f"{name}_Leg_{tag}", lx - 0.06, lx + 0.06, ly - 0.06, ly + 0.06, 0.06, z_bot + 0.42, mats["silver"], col, parent=root)
        add_cyl_m(f"{name}_Foot_{tag}", lx, ly, 0.0, 0.07, 0.09, 0.08, mats["dark_metal"], col, segments=8, smooth=False, parent=root)

    add_box_m(f"{name}_CabBody", -hw, hw, y_front, y_back, z_bot, z_top - 0.06, body_mat, col, parent=root)
    add_box_m(f"{name}_SideRail_L", -hw - 0.02, -hw + 0.09, y_front, y_back, z_top - 0.06, z_top + 0.05, mats["silver"], col, parent=root)
    add_box_m(f"{name}_SideRail_R", hw - 0.09, hw + 0.02, y_front, y_back, z_top - 0.06, z_top + 0.05, mats["silver"], col, parent=root)
    add_box_m(f"{name}_Lockdown", -hw - 0.03, hw + 0.03, y_front - 0.08, y_front + 0.10, z_top - 0.12, z_top + 0.02, mats["chrome"], col, parent=root)
    add_box_m(f"{name}_SideStripe_R", hw + 0.005, hw + 0.022, y_front + 0.25, y_back - 0.25, z_bot + 0.24, z_bot + 0.36, trim_mat, col, parent=root)
    add_box_m(f"{name}_SideStripe_L", -hw - 0.022, -hw - 0.005, y_front + 0.25, y_back - 0.25, z_bot + 0.24, z_bot + 0.36, trim_mat, col, parent=root)

    add_box_m(f"{name}_CoinDoor", -0.36, 0.36, y_front - 0.04, y_front + 0.01, z_bot + 0.08, z_bot + 0.54, mats["dark_metal"], col, parent=root)
    add_box_m(f"{name}_CoinGlow_L", -0.18, -0.08, y_front - 0.055, y_front - 0.03, z_bot + 0.32, z_bot + 0.42, mats["neon_amber"], col, parent=root)
    add_box_m(f"{name}_CoinGlow_R", 0.08, 0.18, y_front - 0.055, y_front - 0.03, z_bot + 0.32, z_bot + 0.42, mats["neon_amber"], col, parent=root)

    # Playfield simplificado oscuro
    add_box_m(f"{name}_Playfield", -hw + 0.11, hw - 0.11, y_front + 0.14, y_back - 0.12, z_top - 0.12, z_top - 0.06, mats["wall_dark"], col, parent=root)
    for idx, (bx, by, bmat) in enumerate([
        (-0.34, 0.85, mats["neon_pink"]),
        (0.32, 0.92, mats["neon_cyan"]),
        (0.0, 0.48, mats["neon_amber"]),
    ]):
        add_cyl_m(f"{name}_Bumper_{idx+1}", bx, by, z_top - 0.06, z_top + 0.08, 0.17, 0.15, mats["dark_metal"], col, segments=12, parent=root)
        add_cyl_m(f"{name}_BumperCap_{idx+1}", bx, by, z_top + 0.08, z_top + 0.11, 0.13, 0.11, bmat, col, segments=12, parent=root)
    for idx, iy in enumerate((-0.45, -0.15, 0.15)):
        add_box_m(f"{name}_Insert_{idx+1}", -0.08, 0.08, iy - 0.06, iy + 0.06, z_top - 0.06, z_top - 0.04, trim_mat, col, parent=root)
    # Flippers inclinados hacia el centro como pinball real
    for tag, fx, ang_deg in [("L", -0.30, -24.0), ("R", 0.30, 24.0)]:
        fl = add_box_m(f"{name}_Flipper_{tag}", -0.22, 0.22, -0.055, 0.055, -0.05, 0.05, mats["neon_yellow"], col, parent=root)
        fl.location = (fx, -1.28, z_top - 0.01)
        fl.rotation_euler = (0.0, 0.0, math.radians(ang_deg))
    # Slingshots triangulares discretos
    for tag, sx in [("L", -0.58), ("R", 0.58)]:
        add_cyl_m(f"{name}_Sling_{tag}", sx, -0.82, z_top - 0.06, z_top + 0.05, 0.14, 0.12, mats["cab_purple"], col, segments=3, smooth=False, parent=root)

    # Backbox con arte retro luminoso y marcador DMD
    add_box_m(f"{name}_Backbox", -hw - 0.07, hw + 0.07, y_back - 0.40, y_back + 0.12, z_top - 0.04, z_top + 1.50, body_mat, col, parent=root)
    add_box_m(f"{name}_BackboxTrim", -hw - 0.08, hw + 0.08, y_back - 0.42, y_back - 0.37, z_top + 0.02, z_top + 1.48, mats["dark_metal"], col, parent=root)
    add_quad_uv(
        f"{name}_BackglassArt",
        (-hw + 0.04, y_back - 0.43, z_top + 0.40),
        (hw - 0.04, y_back - 0.43, z_top + 0.40),
        (hw - 0.04, y_back - 0.43, z_top + 1.40),
        (-hw + 0.04, y_back - 0.43, z_top + 1.40),
        backglass_mat,
        col,
        parent=root,
    )
    add_box_m(f"{name}_DMDScore", -0.56, 0.56, y_back - 0.435, y_back - 0.40, z_top + 0.12, z_top + 0.31, mats["neon_amber"], col, parent=root)
    return root


def build_claw_machine(name, loc, rot_z_deg, mats, col):
    """Maquina de garra/premios en el pasillo trasero con peluches mate y corona luminosa."""
    root = make_group_root(name, (loc[0], loc[1], FLOOR_Z), rot_z_deg, col)
    hw = 0.84
    hd = 0.74

    add_box_m(f"{name}_Base", -hw, hw, -hd, hd, 0.0, 1.30, mats["cab_crimson"], col, parent=root)
    add_box_m(f"{name}_BaseTrim", -hw - 0.02, hw + 0.02, -hd - 0.02, -hd + 0.06, 1.18, 1.32, mats["neon_amber"], col, parent=root)
    add_box_m(f"{name}_PrizeChute", -0.64, -0.10, -hd - 0.04, -hd + 0.12, 0.22, 0.82, mats["dark_metal"], col, parent=root)
    add_box_m(f"{name}_CoinPanel", 0.18, 0.62, -hd - 0.04, -hd + 0.04, 0.58, 1.06, mats["dark_metal"], col, parent=root)
    add_box_m(f"{name}_CoinGlow", 0.34, 0.46, -hd - 0.055, -hd - 0.02, 0.82, 0.94, mats["neon_amber"], col, parent=root)
    add_cyl_m(f"{name}_Stick", -0.05, -hd - 0.08, 1.30, 1.44, 0.022, 0.022, mats["chrome"], col, segments=8, parent=root)
    add_cyl_m(f"{name}_StickBall", -0.05, -hd - 0.08, 1.43, 1.52, 0.055, 0.048, mats["neon_cyan"], col, segments=8, parent=root)

    for tag, px, py in [("FL", -hw + 0.07, -hd + 0.07), ("FR", hw - 0.07, -hd + 0.07),
                        ("BL", -hw + 0.07, hd - 0.07), ("BR", hw - 0.07, hd - 0.07)]:
        add_box_m(f"{name}_Post_{tag}", px - 0.065, px + 0.065, py - 0.065, py + 0.065, 1.30, 2.86, mats["steel"], col, parent=root)
        add_box_m(f"{name}_PostNeon_{tag}", px - 0.025, px + 0.025, py - 0.08, py - 0.055, 1.38, 2.78, mats["neon_cyan"], col, parent=root)

    add_box_m(f"{name}_GlassBack", -hw + 0.09, hw - 0.09, hd - 0.09, hd, 1.30, 2.86, mats["wall_panel"], col, parent=root)

    # Peluches estilizados (cuerpos + cabezas redondas / orejitas low-poly, mate para no robar foco)
    prizes = [
        (-0.46, -0.14, 1.32, 0.13, mats["plush_pink"]),
        (-0.14, 0.02, 1.32, 0.14, mats["plush_cyan"]),
        (0.22, -0.10, 1.32, 0.13, mats["plush_amber"]),
        (0.50, 0.16, 1.32, 0.13, mats["plush_green"]),
        (-0.30, 0.24, 1.32, 0.13, mats["plush_coral"]),
        (0.06, 0.26, 1.32, 0.13, mats["plush_pink"]),
        (-0.20, 0.04, 1.54, 0.11, mats["plush_amber"]),
        (0.18, 0.06, 1.54, 0.11, mats["plush_cyan"]),
    ]
    for idx, (px, py, pz, r, pmat) in enumerate(prizes):
        add_cyl_m(f"{name}_PlushBody_{idx+1}", px, py, pz, pz + r * 1.5, r, r * 0.85, pmat, col, segments=8, parent=root)
        add_cyl_m(f"{name}_PlushHead_{idx+1}", px, py, pz + r * 1.4, pz + r * 2.4, r * 0.78, r * 0.70, pmat, col, segments=8, parent=root)
        # Dos orejitas pixel arriba
        add_box_m(f"{name}_PlushEarL_{idx+1}", px - r * 0.65, px - r * 0.22, py - 0.03, py + 0.03, pz + r * 2.3, pz + r * 2.75, pmat, col, parent=root)
        add_box_m(f"{name}_PlushEarR_{idx+1}", px + r * 0.22, px + r * 0.65, py - 0.03, py + 0.03, pz + r * 2.3, pz + r * 2.75, pmat, col, parent=root)

    # Garra colgante
    add_box_m(f"{name}_GantryRail", -hw + 0.12, hw - 0.12, -0.04, 0.04, 2.66, 2.74, mats["chrome"], col, parent=root)
    add_cyl_m(f"{name}_ClawCord", 0.04, 0.0, 2.22, 2.68, 0.018, 0.018, mats["chrome"], col, segments=6, parent=root)
    add_cyl_m(f"{name}_ClawHead", 0.04, 0.0, 2.10, 2.24, 0.08, 0.055, mats["silver"], col, segments=8, parent=root)
    for idx, ang_deg in enumerate((0, 120, 240)):
        ang = math.radians(ang_deg)
        tx = 0.04 + math.cos(ang) * 0.11
        ty = math.sin(ang) * 0.11
        add_box_m(f"{name}_Prong_{idx+1}", tx - 0.022, tx + 0.022, ty - 0.022, ty + 0.022, 1.94, 2.12, mats["chrome"], col, parent=root)

    # Corona con marquee luminoso
    add_box_m(f"{name}_TopCrown", -hw - 0.03, hw + 0.03, -hd - 0.04, hd + 0.04, 2.84, 3.22, mats["cab_crimson"], col, parent=root)
    add_quad_uv(
        f"{name}_CrownSign",
        (-hw + 0.08, -hd - 0.05, 2.89),
        (hw - 0.08, -hd - 0.05, 2.89),
        (hw - 0.08, -hd - 0.05, 3.17),
        (-hw + 0.08, -hd - 0.05, 3.17),
        mats["marq_gold"],
        col,
        parent=root,
    )
    return root


def build_arcade_stool(name, loc, cushion_mat, mats, col):
    root = make_group_root(name, (loc[0], loc[1], FLOOR_Z), 0.0, col)
    add_cyl_m(f"{name}_Base", 0.0, 0.0, 0.0, 0.06, 0.32, 0.22, mats["silver"], col, segments=12, parent=root)
    add_cyl_m(f"{name}_Pole", 0.0, 0.0, 0.06, 1.02, 0.045, 0.045, mats["chrome"], col, segments=10, parent=root)
    add_cyl_m(f"{name}_FootRing", 0.0, 0.0, 0.36, 0.41, 0.24, 0.24, mats["chrome"], col, segments=12, parent=root)
    add_cyl_m(f"{name}_SeatTrim", 0.0, 0.0, 1.00, 1.08, 0.32, 0.32, mats["chrome"], col, segments=14, parent=root)
    add_cyl_m(f"{name}_Cushion", 0.0, 0.0, 1.08, 1.20, 0.31, 0.29, cushion_mat, col, segments=14, parent=root)
    return root


def build_arcade_machines(mats, col):
    # --- Flanco IZQUIERDO ---
    build_neighbor_pinball(
        "NeighborPinball_Left",
        loc=(-2.65, 0.08),
        rot_z_deg=0.0,
        body_mat=mats["cab_navy"],
        trim_mat=mats["neon_pink"],
        backglass_mat=mats["backglass"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_Left_Outer",
        loc=(-4.78, 0.65),
        rot_z_deg=-10.0,
        body_mat=mats["cab_purple"],
        trim_mat=mats["neon_cyan"],
        crt_mat=mats["crt_space"],
        marq_mat=mats["marq_pink"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_LeftWall_Side",
        loc=(-5.38, -2.05),
        rot_z_deg=-86.0,
        body_mat=mats["cab_teal"],
        trim_mat=mats["neon_amber"],
        crt_mat=mats["crt_maze"],
        marq_mat=mats["marq_green"],
        mats=mats,
        col=col,
    )

    # --- Flanco DERECHO (un poco mas atras/abierto para no estorbar en 3/4 y mostrar pantalla distinta!) ---
    build_upright_arcade_cabinet(
        "Cab_Right_1",
        loc=(2.58, 1.22),
        rot_z_deg=14.0,
        body_mat=mats["cab_teal"],
        trim_mat=mats["neon_green"],
        crt_mat=mats["crt_maze"],
        marq_mat=mats["marq_green"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_Right_2",
        loc=(4.32, 1.45),
        rot_z_deg=18.0,
        body_mat=mats["cab_purple"],
        trim_mat=mats["neon_pink"],
        crt_mat=mats["crt_synth"],
        marq_mat=mats["marq_pink"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_RightWall_Side",
        loc=(5.38, -1.65),
        rot_z_deg=88.0,
        body_mat=mats["cab_crimson"],
        trim_mat=mats["neon_amber"],
        crt_mat=mats["crt_dungeon"],
        marq_mat=mats["marq_gold"],
        mats=mats,
        col=col,
    )

    # --- FILA TRASERA (al fondo del pasillo, detras del respaldo de PinReddit) ---
    back_y = 5.75
    build_upright_arcade_cabinet(
        "Cab_Back_1",
        loc=(-4.20, back_y),
        rot_z_deg=-4.0,
        body_mat=mats["cab_teal"],
        trim_mat=mats["neon_green"],
        crt_mat=mats["crt_maze"],
        marq_mat=mats["marq_green"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_Back_2",
        loc=(-2.18, back_y),
        rot_z_deg=0.0,
        body_mat=mats["cab_purple"],
        trim_mat=mats["neon_pink"],
        crt_mat=mats["crt_synth"],
        marq_mat=mats["marq_pink"],
        mats=mats,
        col=col,
    )
    build_claw_machine("ClawMachine_BackCenter", loc=(0.05, back_y), rot_z_deg=0.0, mats=mats, col=col)
    build_upright_arcade_cabinet(
        "Cab_Back_3",
        loc=(2.28, back_y),
        rot_z_deg=0.0,
        body_mat=mats["cab_cobalt"],
        trim_mat=mats["neon_cyan"],
        crt_mat=mats["crt_space"],
        marq_mat=mats["marq_cyan"],
        mats=mats,
        col=col,
    )
    build_upright_arcade_cabinet(
        "Cab_Back_4",
        loc=(4.30, back_y),
        rot_z_deg=5.0,
        body_mat=mats["cab_crimson"],
        trim_mat=mats["neon_amber"],
        crt_mat=mats["crt_dungeon"],
        marq_mat=mats["marq_gold"],
        mats=mats,
        col=col,
    )

    # Bancos arcade retro
    build_arcade_stool("Stool_Right1", (2.82, -0.35), mats["vinyl_red"], mats, col)
    build_arcade_stool("Stool_BackL", (-2.12, 4.18), mats["vinyl_purple"], mats, col)
    build_arcade_stool("Stool_BackR", (2.35, 4.22), mats["vinyl_red"], mats, col)


# ---------------------------------------------------------------------------
# 3. Paredes, Pilastras con Neon, Letrero 3D "ARCADE", Iconos Neon y Posters
# ---------------------------------------------------------------------------
GLYPHS_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
}


def build_neon_text_block(name, text, center_x, wall_y, center_z, cell, depth, mat, col):
    bm = bmesh.new()
    cols_per_char = 6
    total_cols = len(text) * cols_per_char - 1
    x_start = center_x - 0.5 * total_cols * cell
    z_top = center_z + 3.5 * cell
    for ci, ch in enumerate(text):
        grid = GLYPHS_5X7.get(ch)
        if not grid:
            continue
        gx0 = x_start + ci * cols_per_char * cell
        for r_idx, row in enumerate(grid):
            c = 0
            while c < len(row):
                if row[c] == "1":
                    c0 = c
                    while c < len(row) and row[c] == "1":
                        c += 1
                    x0 = gx0 + c0 * cell
                    x1 = gx0 + c * cell
                    z1 = z_top - r_idx * cell
                    z0 = z1 - cell * 0.96
                    xf = Matrix.Translation((0.5 * (x0 + x1), wall_y, 0.5 * (z0 + z1))) @ Matrix.Diagonal((x1 - x0, depth, z1 - z0, 1.0))
                    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
                else:
                    c += 1
    return finalize_bmesh(name, bm, mat, col)


def build_pixel_neon_icon(name, rows, center_x, wall_y, center_z, cell, depth, mat, col):
    bm = bmesh.new()
    h_rows = len(rows)
    w_cols = len(rows[0])
    x_start = center_x - 0.5 * w_cols * cell
    z_top = center_z + 0.5 * h_rows * cell
    for r_idx, row in enumerate(rows):
        c = 0
        while c < w_cols:
            if row[c] == "1":
                c0 = c
                while c < w_cols and row[c] == "1":
                    c += 1
                x0 = x_start + c0 * cell
                x1 = x_start + c * cell
                z1 = z_top - r_idx * cell
                z0 = z1 - cell
                xf = Matrix.Translation((0.5 * (x0 + x1), wall_y, 0.5 * (z0 + z1))) @ Matrix.Diagonal((x1 - x0, depth, cell, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
            else:
                c += 1
    return finalize_bmesh(name, bm, mat, col)


def build_walls_and_neons(mats, col):
    wall_y = 6.72
    wall_x = 6.38
    wall_top = 4.65

    add_box_m("Arcade_Wall_Back", -wall_x, wall_x, wall_y, wall_y + 0.25, FLOOR_Z, wall_top, mats["wall_dark"], col)
    add_box_m("Arcade_Wall_Left", -wall_x - 0.25, -wall_x, -6.00, wall_y + 0.25, FLOOR_Z, wall_top, mats["wall_dark"], col)
    add_box_m("Arcade_Wall_Right", wall_x, wall_x + 0.25, -6.00, wall_y + 0.25, FLOOR_Z, wall_top, mats["wall_dark"], col)

    # Paneles acusticos oscuros
    for px in (-4.4, -1.4, 1.5, 4.4):
        add_box_m(f"WallBack_Panel_{px:.1f}", px - 1.25, px + 1.25, wall_y - 0.04, wall_y + 0.01, FLOOR_Z + 0.20, 2.05, mats["wall_panel"], col)
    for py in (-2.6, 0.4, 3.6):
        add_box_m(f"WallLeft_Panel_{py:.1f}", -wall_x - 0.01, -wall_x + 0.04, py - 1.25, py + 1.25, FLOOR_Z + 0.20, 2.05, mats["wall_panel"], col)
        add_box_m(f"WallRight_Panel_{py:.1f}", wall_x - 0.04, wall_x + 0.01, py - 1.25, py + 1.25, FLOOR_Z + 0.20, 2.05, mats["wall_panel"], col)

    # Pilastras en muro trasero (espacio central libre de -2.65 a +2.75 para el letrero ARCADE!)
    for idx, px in enumerate((-6.15, -2.75, 2.85, 6.15)):
        add_box_m(f"Pilaster_Back_{idx+1}", px - 0.16, px + 0.16, wall_y - 0.14, wall_y + 0.02, FLOOR_Z, wall_top, mats["wall_pilaster"], col)
        nmat = mats["neon_cyan"] if idx % 2 == 0 else mats["neon_pink"]
        add_box_m(f"Pilaster_BackNeon_{idx+1}", px - 0.03, px + 0.03, wall_y - 0.17, wall_y - 0.13, 1.75, 4.35, nmat, col)

    for idx, py in enumerate((-3.8, -1.0, 1.8, 4.8)):
        nmat = mats["neon_pink"] if idx % 2 == 0 else mats["neon_cyan"]
        add_box_m(f"Pilaster_Left_{idx+1}", -wall_x - 0.02, -wall_x + 0.14, py - 0.16, py + 0.16, FLOOR_Z, wall_top, mats["wall_pilaster"], col)
        add_box_m(f"Pilaster_LeftNeon_{idx+1}", -wall_x + 0.13, -wall_x + 0.17, py - 0.03, py + 0.03, 0.80, 4.35, nmat, col)
        add_box_m(f"Pilaster_Right_{idx+1}", wall_x - 0.14, wall_x + 0.02, py - 0.16, py + 0.16, FLOOR_Z, wall_top, mats["wall_pilaster"], col)
        add_box_m(f"Pilaster_RightNeon_{idx+1}", wall_x - 0.17, wall_x - 0.13, py - 0.03, py + 0.03, 0.80, 4.35, nmat, col)

    # Rieles dobles de neon horizontales 80s (lineas de perspectiva convergentes)
    for z_rail, tag, nmat in [(1.94, "Cyan", mats["neon_cyan"]), (2.11, "Pink", mats["neon_pink"])]:
        add_box_m(f"NeonRail_Back_{tag}", -wall_x + 0.15, wall_x - 0.15, wall_y - 0.12, wall_y - 0.05, z_rail, z_rail + 0.06, nmat, col)
        add_box_m(f"NeonRail_Left_{tag}", -wall_x + 0.05, -wall_x + 0.12, -5.80, wall_y - 0.10, z_rail, z_rail + 0.06, nmat, col)
        add_box_m(f"NeonRail_Right_{tag}", wall_x - 0.12, wall_x - 0.05, -5.80, wall_y - 0.10, z_rail, z_rail + 0.06, nmat, col)

    # --- Letrero 3D NEON PRINCIPAL "ARCADE" centrado y enmarcado limpio ---
    sign_cx = 0.05
    sign_cz = 2.92
    add_box_m("SignArcade_Backing", sign_cx - 2.15, sign_cx + 2.15, wall_y - 0.14, wall_y - 0.02, sign_cz - 0.56, sign_cz + 0.56, mats["wall_dark"], col)
    add_box_m("SignArcade_FrameTop", sign_cx - 2.12, sign_cx + 2.12, wall_y - 0.20, wall_y - 0.13, sign_cz + 0.49, sign_cz + 0.55, mats["neon_pink"], col)
    add_box_m("SignArcade_FrameBot", sign_cx - 2.12, sign_cx + 2.12, wall_y - 0.20, wall_y - 0.13, sign_cz - 0.55, sign_cz - 0.49, mats["neon_pink"], col)
    add_box_m("SignArcade_FrameL", sign_cx - 2.12, sign_cx - 2.05, wall_y - 0.20, wall_y - 0.13, sign_cz - 0.55, sign_cz + 0.55, mats["neon_pink"], col)
    add_box_m("SignArcade_FrameR", sign_cx + 2.05, sign_cx + 2.12, wall_y - 0.20, wall_y - 0.13, sign_cz - 0.55, sign_cz + 0.55, mats["neon_pink"], col)
    build_neon_text_block("SignArcade_Letters", "ARCADE", sign_cx, wall_y - 0.19, sign_cz, cell=0.102, depth=0.08, mat=mats["neon_cyan"], col=col)

    # Icono neon izquierdo: marcianito pixel verde
    invader_grid = [
        "00100000100",
        "00010001000",
        "00111111100",
        "01101110110",
        "11111111111",
        "10111111101",
        "10100000101",
        "00011011000",
    ]
    add_box_m("SignInvader_Back", -5.20, -3.55, wall_y - 0.12, wall_y - 0.02, 2.40, 3.44, mats["wall_dark"], col)
    build_pixel_neon_icon("SignInvader_Neon", invader_grid, -4.38, wall_y - 0.17, 2.92, cell=0.10, depth=0.07, mat=mats["neon_green"], col=col)

    # Letrero neon derecho: "1UP"
    add_box_m("Sign1UP_Back", 3.60, 5.25, wall_y - 0.12, wall_y - 0.02, 2.40, 3.44, mats["wall_dark"], col)
    add_box_m("Sign1UP_BarTop", 3.68, 5.17, wall_y - 0.18, wall_y - 0.12, 3.34, 3.40, mats["neon_cyan"], col)
    add_box_m("Sign1UP_BarBot", 3.68, 5.17, wall_y - 0.18, wall_y - 0.12, 2.44, 2.50, mats["neon_cyan"], col)
    build_neon_text_block("Sign1UP_Letters", "1UP", 4.42, wall_y - 0.18, 2.92, cell=0.082, depth=0.07, mat=mats["neon_yellow"], col=col)

    # Posters retro en paredes laterales
    for idx, (py, pmat) in enumerate([(3.35, mats["poster_synth"]), (-0.25, mats["poster_space"])]):
        add_box_m(f"PosterFrame_L_{idx+1}", -wall_x + 0.02, -wall_x + 0.08, py - 0.52, py + 0.52, 0.62, 1.88, mats["dark_metal"], col)
        add_quad_uv(
            f"PosterArt_L_{idx+1}",
            (-wall_x + 0.09, py - 0.46, 0.68),
            (-wall_x + 0.09, py + 0.46, 0.68),
            (-wall_x + 0.09, py + 0.46, 1.82),
            (-wall_x + 0.09, py - 0.46, 1.82),
            pmat,
            col,
        )
        pmat_r = mats["poster_space"] if idx == 0 else mats["poster_synth"]
        add_box_m(f"PosterFrame_R_{idx+1}", wall_x - 0.08, wall_x - 0.02, py - 0.52, py + 0.52, 0.62, 1.88, mats["dark_metal"], col)
        add_quad_uv(
            f"PosterArt_R_{idx+1}",
            (wall_x - 0.09, py + 0.46, 0.68),
            (wall_x - 0.09, py - 0.46, 0.68),
            (wall_x - 0.09, py - 0.46, 1.82),
            (wall_x - 0.09, py + 0.46, 1.82),
            pmat_r,
            col,
        )

    # Vigas de techo SOLO sobre el pasillo trasero (Y > +3.0 m) para nunca tapar camaras superiores
    add_box_m("Ceiling_BackSlab", -wall_x, wall_x, 3.00, wall_y + 0.25, wall_top - 0.14, wall_top + 0.08, mats["ceiling"], col)
    for idx, cy in enumerate((3.35, 4.95, 6.25)):
        add_box_m(f"Ceiling_Beam_{idx+1}", -wall_x, wall_x, cy - 0.16, cy + 0.16, wall_top - 0.36, wall_top - 0.12, mats["wall_panel"], col)
    add_box_m("Ceiling_NeonTube_1", -4.80, 4.80, 3.49, 3.57, wall_top - 0.34, wall_top - 0.28, mats["neon_magenta"], col)
    add_box_m("Ceiling_NeonTube_2", -4.80, 4.80, 5.09, 5.17, wall_top - 0.34, wall_top - 0.28, mats["neon_cyan"], col)


# ---------------------------------------------------------------------------
# 4. Importacion de la Mesa PinReddit + Iluminacion Arcade + 3 Camaras
# ---------------------------------------------------------------------------
def append_pinball_mockup():
    if not os.path.exists(PINBALL_BLEND):
        raise FileNotFoundError(f"No se encontro el mockup de pinball: {PINBALL_BLEND}")
    with bpy.data.libraries.load(PINBALL_BLEND, link=False) as (data_from, data_to):
        data_to.collections = list(data_from.collections)
    for col in data_to.collections:
        if col is not None and col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    for mat in bpy.data.materials:
        ensure_nodes(mat)


def setup_arcade_lighting_and_cameras(col):
    world = bpy.data.worlds.new("PinReddit_ArcadeWorld")
    ensure_nodes(world)
    bpy.context.scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_to_linear_rgba(E32["void"], 1.0)
        bg.inputs["Strength"].default_value = 0.40

    def add_area(name, loc, target, energy, color_hex, size_x, size_y=None):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = hex_to_linear_rgba(color_hex)[:3]
        if size_y is not None:
            ldata.shape = "RECTANGLE"
            ldata.size = size_x
            ldata.size_y = size_y
        else:
            ldata.size = size_x
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (Vector(target) - lobj.location).to_track_quat("-Z", "Y").to_euler()
        link_obj(lobj, col)
        return lobj

    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" and obj.name.startswith("Light_"):
            obj.data.energy *= 0.88

    # Banos de luz neon y relleno suave al pasillo/alfombra
    add_area("ArcadeLight_NeonCyanWash", (-3.8, 3.8, 3.6), (-1.5, 1.5, -1.0), 290.0, E32["cyan"], 3.5, 1.4)
    add_area("ArcadeLight_NeonPinkWash", (4.0, 3.6, 3.5), (1.8, 1.2, -1.0), 270.0, E32["hotpink"], 3.5, 1.4)
    add_area("ArcadeLight_BackWallSign", (0.05, 3.6, 3.8), (0.05, 6.0, 1.2), 340.0, "#c8d8ff", 5.5, 1.8)
    add_area("ArcadeLight_FrontFill", (0.0, -4.6, 2.2), (0.0, -1.6, -0.8), 140.0, "#ffe4c8", 2.6, 1.4)

    def add_camera(name, loc, target, lens=None, fov_v_deg=None):
        cdata = bpy.data.cameras.new(name)
        cdata.clip_start = 0.05
        cdata.clip_end = 50.0
        if fov_v_deg is not None:
            cdata.sensor_fit = "VERTICAL"
            cdata.lens_unit = "FOV"
            cdata.angle = math.radians(fov_v_deg)
        else:
            cdata.lens = lens or 26.0
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = Vector(loc)
        cobj.rotation_euler = (Vector(target) - cobj.location).to_track_quat("-Z", "Y").to_euler()
        link_obj(cobj, col)
        return cobj

    # 1) Camara principal 3/4 de presentacion (encuadra "ARCADE" completo + 1UP + mesa + patas/alfombra!)
    cam_mockup = add_camera(
        "Camera_Arcade_Mockup",
        loc=(-1.45, -4.65, 2.55),
        target=(0.12, 1.45, 0.38),
        lens=24.0,
    )

    # 2) Camara jugador arcade (tablero completo jugable abajo + pasillo, maquinas y letrero "ARCADE" arriba!)
    add_camera(
        "Camera_Jugador_Arcade",
        loc=(0.045, -5.55, 3.05),
        target=(0.045, 1.55, 0.62),
        fov_v_deg=41.0,
    )

    # 3) Camara exacta 1:1 de juegoGemini.js (Three.js: pos(0, 980, 860), lookAt(0, 0, 30), FOV_v=29.5)
    add_camera(
        "Camera_Juego_ThreeJS",
        loc=(0.0, -4.30, 4.90),
        target=(0.0, -0.15, 0.0),
        fov_v_deg=29.5,
    )

    bpy.context.scene.camera = cam_mockup


# ---------------------------------------------------------------------------
# 5. Exportacion Optimizada (fusionada por material para 60fps movil en Three.js)
# ---------------------------------------------------------------------------
def export_arcade_merged(arcade_cols):
    """
    Crea una copia temporal fusionada por material de todas las mallas del
    entorno arcade para exportar fondo_arcade.glb con ~35 draw calls en vez de 450+,
    dejando PinReddit_EscenaArcade.blend intacto y editable.
    """
    bpy.context.view_layer.update()
    buckets = {}  # mat_name -> (mat, bmesh)
    total_src_meshes = 0

    for col in arcade_cols:
        for obj in col.all_objects:
            if obj.type != "MESH":
                continue
            total_src_meshes += 1
            mat = obj.data.materials[0] if obj.data.materials else None
            key = mat.name if mat else "__NONE__"
            if key not in buckets:
                buckets[key] = (mat, bmesh.new())
            _, bm_dst = buckets[key]

            bm_tmp = bmesh.new()
            bm_tmp.from_mesh(obj.data)
            bmesh.ops.transform(bm_tmp, matrix=obj.matrix_world, verts=bm_tmp.verts)
            # Asegurar capa UV para que no se pierdan al combinar con meshes que si la usan
            if not bm_tmp.loops.layers.uv:
                bm_tmp.loops.layers.uv.new("UVMap")
            if not bm_dst.loops.layers.uv:
                bm_dst.loops.layers.uv.new("UVMap")

            uv_src = bm_tmp.loops.layers.uv.active
            uv_dst = bm_dst.loops.layers.uv.active
            vmap = {}
            for v in bm_tmp.verts:
                vmap[v.index] = bm_dst.verts.new(v.co)
            for f in bm_tmp.faces:
                try:
                    nf = bm_dst.faces.new([vmap[v.index] for v in f.verts])
                    nf.smooth = f.smooth
                    for l_old, l_new in zip(f.loops, nf.loops):
                        l_new[uv_dst].uv = l_old[uv_src].uv
                except ValueError:
                    pass
            bm_tmp.free()

    tmp_col = bpy.data.collections.new("__ExportMergedArcade")
    bpy.context.scene.collection.children.link(tmp_col)
    merged_objs = []
    total_tris = 0
    for key, (mat, bm) in buckets.items():
        mesh = bpy.data.meshes.new(f"Arcade_{key}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.calc_loop_triangles()
        total_tris += len(mesh.loop_triangles)
        obj = bpy.data.objects.new(f"Arcade_{key}", mesh)
        if mat is not None:
            obj.data.materials.append(mat)
        tmp_col.objects.link(obj)
        merged_objs.append(obj)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in merged_objs:
        obj.select_set(True)

    bpy.ops.export_scene.gltf(
        filepath=ARCADE_GLB,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
    )

    bpy.ops.export_scene.fbx(
        filepath=ARCADE_FBX,
        use_selection=True,
        object_types={"MESH"},
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        mesh_smooth_type="FACE",
        path_mode="COPY",
        embed_textures=True,
    )

    # Limpiar objetos temporales fusionados
    for obj in merged_objs:
        me = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    bpy.data.collections.remove(tmp_col)

    return total_src_meshes, len(buckets), total_tris


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    append_pinball_mockup()

    with tempfile.TemporaryDirectory(prefix="pinreddit_arcade_tex_") as tmp_dir:
        tex = build_textures(tmp_dir)
        mats = build_arcade_materials(tex)

        col_floor = get_or_create_collection("09_Arcade_Piso_y_Patas")
        col_cabs = get_or_create_collection("10_Arcade_Maquinas_Vecinas")
        col_walls = get_or_create_collection("11_Arcade_Paredes_y_Neones")
        col_cam = get_or_create_collection("12_Arcade_Camaras_y_Luces")

        build_floor_and_hero_stand(mats, col_floor)
        build_arcade_machines(mats, col_cabs)
        build_walls_and_neons(mats, col_walls)
        setup_arcade_lighting_and_cameras(col_cam)

        sc = bpy.context.scene
        engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
        sc.render.resolution_x = 720
        sc.render.resolution_y = 1280

        # Guardar .blend editable (con texturas PNG empaquetadas y emision completa para EEVEE)
        bpy.ops.wm.save_as_mainfile(filepath=SCENE_BLEND)

        # Para GLB en Three.js (juegoGemini.js no pasa emissiveMap a MeshToonMaterial):
        # quitar Emission Color en materiales con textura para evitar que salgan blancos planos;
        # sus colores base ya son vivos y la luz ambiental de Three.js los dibuja nitidos.
        for mat in mats.values():
            if not mat or not mat.node_tree:
                continue
            nt = mat.node_tree
            has_tex = any(n.type == "TEX_IMAGE" for n in nt.nodes)
            bsdf = nt.nodes.get("Principled BSDF")
            if has_tex and bsdf:
                if "Emission Color" in bsdf.inputs:
                    for link in list(bsdf.inputs["Emission Color"].links):
                        nt.links.remove(link)
                    bsdf.inputs["Emission Color"].default_value = (0.0, 0.0, 0.0, 1.0)
                if "Emission Strength" in bsdf.inputs:
                    bsdf.inputs["Emission Strength"].default_value = 0.0

        # Exportar GLB/FBX optimizados (fusionados por material, ~44 draw calls)
        src_meshes, merged_batches, tris = export_arcade_merged([col_floor, col_cabs, col_walls])

    glb_kb = os.path.getsize(ARCADE_GLB) / 1024.0 if os.path.exists(ARCADE_GLB) else 0.0
    print(f"SUCCESS: Escena combinada -> {SCENE_BLEND}")
    print(f"SUCCESS: Fondo GLB ({glb_kb:.1f} KB, {merged_batches} draw calls desde {src_meshes} piezas, {tris} tris) -> {ARCADE_GLB}")
    print(f"SUCCESS: Fondo FBX -> {ARCADE_FBX}")


if __name__ == "__main__":
    main()
