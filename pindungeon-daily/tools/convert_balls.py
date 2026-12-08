# Turns PinDungeon Daily's own balls into textures for three.js. (The 50 PinDungeon balls are
# kept for that game: they are no longer copied here.)
#
# Each source folder has the format of PinDungeon's ball generator: an equirectangular map of
# 256 x 128 (per animation frame) where the red channel of each pixel is the material number, plus a .lua with
# the list of materials (4 light tones, or their own light) and an indice.lua with the menu order. Made by:
#   tools/balls_pool.py   -> tools/balls_extra   (cue ball and balls 1 to 15)
#   tools/balls_new.py   -> tools/balls_new  (sports, planets and balls with liquid)
# Here it is baked into two images that three.js wraps over the sphere:
#   <ball>.png       the base color of each material (the 2nd tone moved by its bias: three's toon adds the light
#                    and the shadow)
#   <ball>_luz.png   only if the ball has materials with their own light: that color, and black elsewhere
# The glass of the balls with liquid stays half transparent (alpha 96) and the liquid data goes in balls.json.
# <ball>_ref.png (32 x 32) is also copied as an icon. The index is kept in balls.json.
#
# Usage: python tools/convert_balls.py SOURCE [EXTRA[@before] ...] public/assets/balls
#   python tools/convert_balls.py tools/balls_extra tools/balls_new public/assets/balls
#   SOURCE: the first folder, in the order of its indice.lua (the first ball of the menu is the cue ball)
#   EXTRA without @: its new balls go at the end; one that already exists is replaced in its place
#   EXTRA@before: its balls go together in the menu where the ball `before` is, in the order of its indice.lua
#   Ball files no longer in the index are deleted from the target folder.

import json
import os
import re
import shutil
import sys

from PIL import Image

origen, extras, destino = sys.argv[1], sys.argv[2:-1], sys.argv[-1]
# glass alpha: the menu uses it to know where to draw the liquid; the 3D table drops it
VIDRIO_ALFA = 96
os.makedirs(destino, exist_ok=True)


def hexa(h):
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def leer_liquido(texto):
    # liquid = { fill = 0.75, ramp = {...}, floaters = { { shape = ..., cols = {..}, off = .., pos = .. }, ... } }
    linea = re.search(r"^\s*liquid = (.*)$", texto, re.M)
    if not linea:
        return None
    linea = linea.group(1)
    fill = float(re.search(r"fill = ([-\d.]+)", linea).group(1))
    ramp = list(re.search(r'ramp = \{"(\w+)", "(\w+)", "(\w+)", "(\w+)"\}', linea).groups())
    floaters = [
        {"shape": f[0], "cols": [f[1], f[2]], "off": float(f[3]), "pos": float(f[4])}
        for f in re.findall(r'shape = "(\w+)", cols = \{"(\w+)", "(\w+)"\}, off = ([-\d.]+), pos = ([-\d.]+)', linea)
    ]
    return {"fill": fill, "ramp": ramp, "floaters": floaters}


def leer_lua(texto):
    nombre = re.search(r'nombre = "([^"]*)"', texto).group(1)
    frames = int(re.search(r"frames = (\d+)", texto).group(1))
    frame_ms = int(re.search(r"frame_ms = (\d+)", texto).group(1))
    inicio = [[float(v) for v in fila.split(",")] for fila in re.findall(r"\{([-\d., ]+)\}", re.search(r"start = \{(.*?)\}\},", texto, re.S).group(1) + "}")]
    bloque = texto[texto.index("materials = {") :]
    materiales = []
    for linea in bloque.splitlines()[1:]:
        linea = linea.strip()
        if not linea.startswith("{"):
            continue
        rampa = re.search(r'ramp = \{"(\w+)", "(\w+)", "(\w+)", "(\w+)"\}', linea)
        luz = re.search(r'emit = "(\w+)"', linea)
        sesgo = re.search(r"bias = (-?\d+)", linea)
        if rampa:
            # bias moves the material along its ramp (as in PinDungeon's shader): without it, details drawn
            # with a lighter or darker copy of the body's ramp (feathers, webs, scales) vanish into the body
            tono = max(0, min(3, 1 + (int(sesgo.group(1)) if sesgo else 0)))
            base = hexa(rampa.group(tono + 1))
        elif luz:
            base = hexa(luz.group(1))
        else:
            # glass of the balls with liquid: lets the animated liquid show
            base = hexa("c0cbdc")
        materiales.append({"base": base, "luz": hexa(luz.group(1)) if luz else None, "vidrio": not rampa and not luz})
    return nombre, frames, frame_ms, inicio, materiales, leer_liquido(texto)


def claves(carpeta):
    # order of its indice.lua if it has one; if not, alphabetical
    ind = os.path.join(carpeta, "indice.lua")
    if os.path.exists(ind):
        return re.findall(r'"(\w+)"', open(ind, encoding="utf-8").read())
    return sorted(a[:-4] for a in os.listdir(carpeta) if a.endswith(".lua") and a != "indice.lua")


def convertir(origen, clave):
    nombre, frames, frame_ms, inicio, mats, liquido = leer_lua(open(os.path.join(origen, clave + ".lua"), encoding="utf-8").read())
    mapa = Image.open(os.path.join(origen, clave + ".png")).convert("RGBA")
    color = Image.new("RGBA" if liquido else "RGB", mapa.size)
    luz = Image.new("RGB", mapa.size)
    pc, pl, pm = color.load(), luz.load(), mapa.load()
    hay_luz = False
    for y in range(mapa.size[1]):
        for x in range(mapa.size[0]):
            i = min(pm[x, y][0], len(mats) - 1)
            if liquido:
                pc[x, y] = mats[i]["base"] + ((VIDRIO_ALFA if mats[i]["vidrio"] else 255),)
            else:
                pc[x, y] = mats[i]["base"]
            if mats[i]["luz"]:
                pl[x, y] = mats[i]["luz"]
                hay_luz = True
    color.save(os.path.join(destino, clave + ".png"), optimize=True)
    if hay_luz:
        luz.save(os.path.join(destino, clave + "_luz.png"), optimize=True)
    shutil.copy(os.path.join(origen, clave + "_ref.png"), os.path.join(destino, clave + "_ref.png"))
    entrada = {"id": clave, "nombre": nombre, "frames": frames, "frameMs": frame_ms, "luz": hay_luz, "inicio": inicio}
    if liquido:
        entrada["liquido"] = liquido
    return entrada


indice = [convertir(origen, c) for c in claves(origen)]
for extra in extras:
    carpeta, _, antes = extra.partition("@")
    nuevas = [convertir(carpeta, c) for c in claves(carpeta)]
    if antes:
        # the whole folder goes in one block where `antes` is, in its own order (a ball that already exists,
        # like the 8 of the billiard set, moves into the block)
        ids = {e["id"] for e in nuevas}
        pos = next((i for i, e in enumerate(indice) if e["id"] == antes), len(indice))
        pos -= sum(1 for e in indice[:pos] if e["id"] in ids)
        indice = [e for e in indice if e["id"] not in ids]
        indice[pos:pos] = nuevas
        continue
    # without @: a ball that already exists is replaced in its place (redesigns); the new ones go at the end
    lugar = {e["id"]: i for i, e in enumerate(indice)}
    for e in nuevas:
        if e["id"] in lugar:
            indice[lugar[e["id"]]] = e
        else:
            indice.append(e)

# files of balls that left the index (texture, light map, icon)
vivas = {e["id"] for e in indice}
for archivo in os.listdir(destino):
    base = re.sub(r"(_luz|_ref)?\.png$", "", archivo)
    if archivo.endswith(".png") and base not in vivas:
        os.remove(os.path.join(destino, archivo))

json.dump(indice, open(os.path.join(destino, "balls.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"BALLS: {len(indice)} -> {destino}")
