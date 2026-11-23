# Empaca el build de itch.io: game.html -> index.html, quita la mesa de Gemini (copia de Space Cadet) y hace
# el .zip que se sube a itch.io. Lo llama `npm run build:itch` despues de vite.
import os, shutil, zipfile
from pathlib import Path

raiz = Path(__file__).resolve().parents[2] / "itch"
build = raiz / "build"
(build / "game.html").replace(build / "index.html")
for quitar in ["assets/mapa3d_v3.glb", "assets/cripta_atlas.png"]:
    (build / quitar).unlink(missing_ok=True)
zipf = raiz / "pindungeon-daily-itch.zip"
with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(build.rglob("*")):
        if f.is_file() and not f.name.endswith(".map"):
            z.write(f, f.relative_to(build).as_posix())
print(f"{zipf} ({zipf.stat().st_size / 1e6:.1f} MB)")
