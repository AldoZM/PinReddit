# Builds the blink sheet and the preview GIFs from Aldo's retouched .aseprite files (read only).
# Sheet: one row per face, 4 cells (rest, half, closed, half); faces without blink fill only cell 1.
# Usage: python export_from_aseprite.py
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

DIR = r"D:/Codigo Abierto/PinReddit/Mascota/Rubi/animacion"
ASE = r"E:/SteamLibrary/steamapps/common/Aseprite/Aseprite.exe"
ORDER = ["01_sorprendida", "02_boba", "03_burlona", "04_neutral", "05_mirada_fija", "06_sospechosa",
         "07_molesta", "08_desinteresada", "09_presumida", "10_cool", "11_sospechosa_de_lado",
         "12_riendo", "15_curiosa", "16_dulce"]
BG = (34, 32, 52, 255)
# rest, blink, long rest, blink, short rest, blink: same rhythm as the first previews
SEQ = [(0, 1600), (1, 45), (2, 90), (3, 45), (0, 2200), (1, 45), (2, 90), (3, 45), (0, 300), (1, 45), (2, 90), (3, 45)]


def frames_of(name, tmp):
    """Flattened RGBA frames of one .aseprite, exported by Aseprite itself."""
    out = os.path.join(tmp, name + "_{frame1}.png")
    subprocess.run([ASE, "-b", os.path.join(DIR, "rubi_%s.aseprite" % name), "--save-as", out], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fr, k = [], 1
    while os.path.exists(out.replace("{frame1}", str(k))):
        fr.append(np.array(Image.open(out.replace("{frame1}", str(k))).convert("RGBA")))
        k += 1
    return fr


def gif(name, fr):
    seq = SEQ if len(fr) == 4 else [(0, 1000)]
    imgs = []
    for i, _ in seq:
        bg = Image.new("RGBA", (80, 80), BG)
        bg.alpha_composite(Image.fromarray(fr[i]))
        imgs.append(bg.convert("RGB"))
    imgs[0].save(os.path.join(DIR, "rubi_%s_vista_previa.gif" % name), save_all=True, append_images=imgs[1:],
                 duration=[d for _, d in seq], loop=0)


def main():
    sheet = np.zeros((80 * len(ORDER), 320, 4), np.uint8)
    with tempfile.TemporaryDirectory() as tmp:
        for r, name in enumerate(ORDER):
            fr = frames_of(name, tmp)
            assert len(fr) in (1, 4), (name, len(fr))
            for i, a in enumerate(fr):
                sheet[r * 80:(r + 1) * 80, i * 80:(i + 1) * 80] = a
            gif(name, fr)
            print(name, len(fr), "frames")
    Image.fromarray(sheet, "RGBA").save(os.path.join(DIR, "rubi_caras_animacion_sheet.png"))
    print("sheet", sheet.shape[1], "x", sheet.shape[0])


if __name__ == "__main__":
    main()
