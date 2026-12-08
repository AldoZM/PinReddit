# Convierte las bolas propias de PinDungeon Daily en texturas para three.js. (Las 50 bolas de PinDungeon se
# reservan para ese juego: ya no se copian aqui.)
#
# Cada carpeta de origen tiene el formato del generador de bolas de PinDungeon: un mapa equirectangular de
# 256 x 128 (por cuadro de animacion) donde el canal rojo de cada pixel es el numero de material, mas un .lua con
# la lista de materiales (4 tonos de luz, o luz propia) y un indice.lua con el orden del menu. Las generan:
#   herramientas/bolas_billar.py   -> herramientas/bolas_extra   (bola blanca y bolas 1 a 15)
#   herramientas/bolas_nuevas.py   -> herramientas/bolas_nuevas  (deportes, planetas y bolas con liquido)
# Aqui se hornea en dos imagenes que three.js envuelve sobre la esfera:
#   <bola>.png       el color base de cada material (el 2o tono movido por su bias: el toon de three pone la luz
#                    y la sombra)
#   <bola>_luz.png   solo si la bola tiene materiales con luz propia: ese color, y negro en lo demas
# El vidrio de las bolas con liquido queda semitransparente (alfa 96) y los datos del liquido van en bolas.json.
# Tambien se copia <bola>_ref.png (32 x 32) como icono. El indice queda en bolas.json.
#
# Uso: python herramientas/convertir_bolas.py ORIGEN [EXTRA[@antes_de] ...] public/assets/bolas
#   python herramientas/convertir_bolas.py herramientas/bolas_extra herramientas/bolas_nuevas public/assets/bolas
#   ORIGEN: la primera carpeta, en el orden de su indice.lua (la primera bola del menu es la bola blanca)
#   EXTRA sin @: sus bolas nuevas van al final; una que ya existe se reemplaza en su lugar
#   EXTRA@antes_de: sus bolas van juntas en el menu donde esta la bola antes_de, en el orden de su indice.lua
#   Los archivos de bolas que ya no estan en el indice se borran de la carpeta destino.

import json
import os
import re
import shutil
import sys

from PIL import Image

origen, extras, destino = sys.argv[1], sys.argv[2:-1], sys.argv[-1]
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
        sesgo = re.search(r"bias = (-?\d+)", linea)
        if rampa:
            # bias moves the material along its ramp (as in PinDungeon's shader): without it, details drawn
            # with a lighter or darker copy of the body's ramp (feathers, webs, scales) vanish into the body
            tono = max(0, min(3, 1 + (int(sesgo.group(1)) if sesgo else 0)))
            base = hexa(rampa.group(tono + 1))
        elif luz:
            base = hexa(luz.group(1))
        else:
            # vidrio de las bolas con liquido: deja ver el liquido animado
            base = hexa("c0cbdc")
        materiales.append({"base": base, "luz": hexa(luz.group(1)) if luz else None, "vidrio": not rampa and not luz})
    return nombre, frames, frame_ms, inicio, materiales, leer_liquido(texto)


def claves(carpeta):
    # orden de su indice.lua si lo tiene; si no, alfabetico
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

json.dump(indice, open(os.path.join(destino, "bolas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"BOLAS: {len(indice)} -> {destino}")
