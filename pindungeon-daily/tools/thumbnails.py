# Table thumbnails for the menu: each 288x512 shot (game.html?foto=1) goes down to 36x64 by averaging
# 8x8 blocks and is mapped to Endesga 32 (the game's palette, read from render.js).
# Usage: python tools/thumbnails.py <folder>   (reads <mesa>.png from that folder)
import re
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
MESAS = ["gemini", "ciberciudad", "espacio", "templo", "nocturna", "piano"]

lista = (RAIZ / "src/client/pinball/render.js").read_text(encoding="utf-8").split("const E32 = [")[1].split("]")[0]
colores = re.findall(r'"([0-9a-f]{6})"', lista)
assert len(colores) == 32, f"expected 32 colors, there are {len(colores)}"
plano = [int(h[i : i + 2], 16) for h in colores for i in (0, 2, 4)]
paleta = Image.new("P", (1, 1))
paleta.putpalette(plano + plano[:3] * (256 - 32))

origen = Path(sys.argv[1]).expanduser()
destino = RAIZ / "public/assets/tables"
destino.mkdir(parents=True, exist_ok=True)
for m in MESAS:
    toma = Image.open(origen / f"{m}.png").convert("RGB")
    assert toma.size == (288, 512), f"{m}: the shot measures {toma.size}, no 288x512"
    chica = toma.reduce(8)
    chica.quantize(palette=paleta, dither=Image.Dither.NONE).convert("RGB").save(destino / f"{m}.png")
    print(f"{m}: {destino / (m + '.png')}")
