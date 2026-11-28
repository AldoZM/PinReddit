# Convierte las 50 bolas de PinDungeon (PixelArtClaude/bolas/motor) en texturas para three.js.
#
# Cada bola de PinDungeon es un mapa equirectangular de 256 x 128 (por cuadro de animacion) donde el canal
# rojo de cada pixel es el numero de material, mas una lista de materiales (4 tonos de luz, o luz propia).
# Aqui se hornea en dos imagenes que three.js envuelve sobre la esfera:
#   <bola>.png       el color base de cada material (el 2o tono: el toon de three pone la luz y la sombra)
#   <bola>_luz.png   solo si la bola tiene materiales con luz propia: ese color, y negro en lo demas
# El vidrio de las bolas con liquido queda semitransparente (alfa 96) y los datos del liquido van en bolas.json.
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
# alfa del vidrio: el menu lo usa para saber donde dibujar el liquido; la mesa 3D lo descarta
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
        if rampa:
            base = hexa(rampa.group(2))
        elif luz:
            base = hexa(luz.group(1))
        else:
            # vidrio de las bolas con liquido: deja ver el liquido animado
            base = hexa("c0cbdc")
        materiales.append({"base": base, "luz": hexa(luz.group(1)) if luz else None, "vidrio": not rampa and not luz})
    return nombre, frames, frame_ms, inicio, materiales, leer_liquido(texto)


indice = []
for archivo in sorted(os.listdir(origen)):
    if not archivo.endswith(".lua") or archivo == "indice.lua":
        continue
    clave = archivo[:-4]
    nombre, frames, frame_ms, inicio, mats, liquido = leer_lua(open(os.path.join(origen, archivo), encoding="utf-8").read())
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
    indice.append(entrada)

json.dump(indice, open(os.path.join(destino, "bolas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"BOLAS: {len(indice)} -> {destino}")
