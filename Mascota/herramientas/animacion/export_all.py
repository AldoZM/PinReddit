# OBSOLETE since 2026-11-26: it regenerates from the PNG faces and would erase Aldo's retouches. Use export_from_aseprite.py.
# Writes one .aseprite per face (layers cara/ojos/boca, tags reposo/parpadeo/hablar),
# a preview GIF per face and one combined sheet (rows = faces, 8 frames each) for Aldo to edit.
import subprocess, numpy as np
from PIL import Image
from caras import FACES, frames, compose, MS, TAGS

OUT = r"D:/Codigo Abierto/PinReddit/Mascota/Rubi/animacion"
ASE = r"E:/SteamLibrary/steamapps/common/Aseprite/Aseprite.exe"
ORDER = ["01_sorprendida", "02_boba", "03_burlona", "04_neutral", "05_mirada_fija", "06_sospechosa",
         "07_molesta", "08_desinteresada", "09_presumida", "10_cool", "11_sospechosa_de_lado",
         "12_riendo", "15_curiosa", "16_dulce"]

def lua_px(a):
    ys, xs = np.nonzero(a)
    return "{" + ",".join(f"{x},{y},{a[y, x]}" for y, x in zip(ys, xs)) + "}"

def write_aseprite(name, a, pal, L):
    n = len(pal) // 3
    lines = ["local spr = Sprite(80, 80, ColorMode.INDEXED)", f"local pal = Palette({n})"]
    for i in range(n):
        r, g, b = pal[i * 3:i * 3 + 3]
        lines.append(f"pal:setColor({i}, Color{{r={r},g={g},b={b},a={0 if i == 0 else 255}}})")
    lines += ["spr:setPalette(pal)", "spr.transparentColor = 0",
              "local function img(t) local im = Image(80, 80, ColorMode.INDEXED); im:clear(0)",
              "  for i = 1, #t, 3 do im:drawPixel(t[i], t[i+1], t[i+2]) end return im end",
              "local cara = spr.layers[1]; cara.name = 'cara'",
              "local ojos = spr:newLayer(); ojos.name = 'ojos'",
              "local boca = spr:newLayer(); boca.name = 'boca'",
              f"local base = img({lua_px(a)})"]
    for f in range(1, 9):
        if f > 1: lines.append("spr:newEmptyFrame()")
        lines.append(f"spr:newCel(cara, {f}, base, Point(0, 0))")
        e, m = L[f]
        if e is not None and e.any(): lines.append(f"spr:newCel(ojos, {f}, img({lua_px(e)}), Point(0, 0))")
        if m is not None and m.any(): lines.append(f"spr:newCel(boca, {f}, img({lua_px(m)}), Point(0, 0))")
        lines.append(f"spr.frames[{f}].duration = {MS[f - 1] / 1000}")
    for t, a0, b0 in TAGS:
        lines.append(f"local t_{t} = spr:newTag({a0}, {b0}); t_{t}.name = '{t}'")
    lines.append(f"spr:saveAs('{OUT}/rubi_{name}.aseprite')")
    open("build.lua", "w", encoding="utf-8").write("\n".join(lines))
    subprocess.run([ASE, "-b", "--script", "build.lua"], check=True)

def gif(name, fr, pal):
    def f(i): return fr[i]
    seq = [(0, 1600), (1, 45), (2, 90), (3, 45), (0, 2200), (1, 45), (2, 90), (3, 45), (0, 300),
           (1, 45), (2, 90), (3, 45)]          # blink only: the mouths are Aldo's
    imgs = []
    for i, _ in seq:
        im = Image.fromarray(fr[i].astype(np.uint8), "P"); im.putpalette(pal); im.info["transparency"] = 0
        bg = Image.new("RGBA", (80, 80), (34, 32, 52, 255)); bg.alpha_composite(im.convert("RGBA"))
        imgs.append(bg.convert("RGB"))
    imgs[0].save(f"{OUT}/rubi_{name}_vista_previa.gif", save_all=True, append_images=imgs[1:],
                 duration=[d for _, d in seq], loop=0)

sheet = None
aldo04 = np.array(Image.open(f"{OUT}/rubi_04_neutral_sheet.png"))   # Aldo's approved 04
for r, name in enumerate(ORDER):
    if name == "04_neutral":
        fr = [aldo04[:, i * 80:(i + 1) * 80] for i in range(8)]
        pal = Image.open(f"{OUT}/rubi_04_neutral_sheet.png").getpalette()
    else:
        a, pal, L = frames(name)
        fr = [compose(a, *L[f]) for f in range(1, 9)]
        write_aseprite(name, a, pal, L)
        gif(name, fr, pal)
    if sheet is None:
        sheet = np.zeros((80 * len(ORDER), 640), np.uint8); sheet_pal = pal
    for i in range(8):
        sheet[r * 80:(r + 1) * 80, i * 80:(i + 1) * 80] = fr[i]
im = Image.fromarray(sheet, "P"); im.putpalette(sheet_pal)
im.save(f"{OUT}/rubi_caras_animacion_sheet.png", transparency=0)
im.save("sheet_todas_original.png", transparency=0)
print("ok", im.size)
