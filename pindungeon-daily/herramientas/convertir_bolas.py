# Convierte las 50 bolas de PinDungeon (PixelArtClaude/bolas/motor) en texturas para three.js.
#
# Cada bola de PinDungeon es un mapa equirectangular de 256 x 128 (por cuadro de animacion) donde el canal
# rojo de cada pixel es el numero de material, mas una lista de materiales (4 tonos de luz, o luz propia).
# Aqui se hornea en dos imagenes que three.js envuelve sobre la esfera:
#   <bola>.png       el color base de cada material (el 2o tono: el toon de three pone la luz y la sombra)
#   <bola>_luz.png   solo si la bola tiene materiales con luz propia: ese color, y negro en lo demas
# El vidrio de las bolas con liquido queda como vidrio claro (el liquido animado es para despues).
# Tambien se copia <bola>_ref.png (32 x 32) como icono. El indice queda en bolas.json.
#
# Uso: python herramientas/convertir_bolas.py RUTA/PinDungeon/PixelArtClaude/bolas/motor public/assets/bolas

import json
import os
import re
import shutil
import sys

from PIL import Image

origen, destino = sys.argv[1], sys.argv[2]
os.makedirs(destino, exist_ok=True)


def hexa(h):
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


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
        if rampa:
            base = hexa(rampa.group(2))
        elif luz:
            base = hexa(luz.group(1))
        else:
            # vidrio de las bolas con liquido: en PinDungeon deja ver el liquido animado; aqui, vidrio claro
            base = hexa("c0cbdc")
        materiales.append({"base": base, "luz": hexa(luz.group(1)) if luz else None})
    return nombre, frames, frame_ms, inicio, materiales


indice = []
for archivo in sorted(os.listdir(origen)):
    if not archivo.endswith(".lua") or archivo == "indice.lua":
        continue
    clave = archivo[:-4]
    nombre, frames, frame_ms, inicio, mats = leer_lua(open(os.path.join(origen, archivo), encoding="utf-8").read())
    mapa = Image.open(os.path.join(origen, clave + ".png")).convert("RGBA")
    color = Image.new("RGB", mapa.size)
    luz = Image.new("RGB", mapa.size)
    pc, pl, pm = color.load(), luz.load(), mapa.load()
    hay_luz = False
    for y in range(mapa.size[1]):
        for x in range(mapa.size[0]):
            i = min(pm[x, y][0], len(mats) - 1)
            pc[x, y] = mats[i]["base"]
            if mats[i]["luz"]:
                pl[x, y] = mats[i]["luz"]
                hay_luz = True
    color.save(os.path.join(destino, clave + ".png"), optimize=True)
    if hay_luz:
        luz.save(os.path.join(destino, clave + "_luz.png"), optimize=True)
    shutil.copy(os.path.join(origen, clave + "_ref.png"), os.path.join(destino, clave + "_ref.png"))
    indice.append({"id": clave, "nombre": nombre, "frames": frames, "frameMs": frame_ms, "luz": hay_luz, "inicio": inicio})

json.dump(indice, open(os.path.join(destino, "bolas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"BOLAS: {len(indice)} -> {destino}")
