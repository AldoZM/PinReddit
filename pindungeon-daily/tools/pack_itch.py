# Packs the itch.io build: game.html -> index.html, removes the Gemini table (a copy of Space Cadet) and makes
# the .zip uploaded to itch.io. `npm run build:itch` calls it after vite.
import os, shutil, zipfile
from pathlib import Path

raiz = Path(__file__).resolve().parents[2] / "itch"
build = raiz / "build"
(build / "game.html").replace(build / "index.html")
for quitar in ["assets/mapa3d_v3.glb", "assets/crypt_atlas.png"]:
    (build / quitar).unlink(missing_ok=True)
zipf = raiz / "pindungeon-daily-itch.zip"
with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(build.rglob("*")):
        if f.is_file() and not f.name.endswith(".map"):
            z.write(f, f.relative_to(build).as_posix())
print(f"{zipf} ({zipf.stat().st_size / 1e6:.1f} MB)")
