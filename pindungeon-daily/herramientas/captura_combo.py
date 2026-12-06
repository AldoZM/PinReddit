# Records the comic combo bubble on one table: N bumper hits every 0.42 s (default 11), lets the combo expire
# (pop + summary), then writes a webm, a GIF of the bubble corner (x4, nearest) and crisp PNG
# snapshots of the #fx layer. dist/client is served inside this process; nothing stays running.
# Usage: python herramientas/captura_combo.py <out_dir> <mesa> [movil|ancho] [golpes]
import base64, functools, glob, http.server, io, os, shutil, socketserver, subprocess, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "dist" / "client"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "captura_combo")
MESA = sys.argv[2] if len(sys.argv) > 2 else "nocturna"
MODO = sys.argv[3] if len(sys.argv) > 3 else "movil"
VISTA = {"movil": (390, 844), "ancho": (1280, 720)}[MODO]
GOLPES = int(sys.argv[4]) if len(sys.argv) > 4 else 11
PASO = 0.42  # seconds between hits
ULTIMO = (GOLPES - 1) * PASO  # last hit; the combo expires 2.4 s later
FIN = ULTIMO + 2.4 + 2.0  # end of the recording, after the summary
CROP = (0, 0, 168, 84)  # bubble corner in #fx logical pixels
ZOOM = 4
NOMBRE = f"{MESA}_{MODO}"

# snapshot times in seconds after the first hit (hits land at 0, 0.42, ... 4.2; combo ends at 6.6)
FOTOS = [0.45, 0.62, 0.86, 1.0, 2.13, 2.3, 3.81, 3.95, 4.25, 4.5, 5.4, 6.1, 6.35, 6.55,
         6.65, 6.72, 6.8, 7.0, 7.6, 8.0]
if GOLPES != 11:
    # one settled frame per hit count (0.2 s after each hit), then the drain, the pop and the summary
    FOTOS = [round(i * PASO + 0.2, 2) for i in range(GOLPES)]
    FOTOS += [round(ULTIMO + d, 2) for d in (0.05, 1.2, 1.9, 2.15, 2.35, 2.45, 2.52, 2.6, 2.8, 3.4, 3.8)]

SECUENCIA = """
async ([fotos, golpes, fin]) => {
  const t = window.__mesa, bs = t.bumpers, fx = document.getElementById('fx');
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const K = 1.28, out = [], t0 = performance.now();
  const foto = (at) => setTimeout(() => {
    const e = window.__efectos;
    out.push({ at, url: fx.toDataURL('image/png'), combo: e.combo, timer: e.comboTimer,
               resumen: e.resumen ? e.resumen.t : null });
  }, at * 1000);
  fotos.forEach(foto);
  for (let i = 0; i < golpes; i++) {
    const b = bs[i % bs.length];
    window.__efecto({ kind: 'bumper', puntos: 100, x: b.x, y: b.y, z: 18 * K, nombre: b.nombre });
    if (i < golpes - 1) await sleep(t0 + (i + 1) * 420 - performance.now());
  }
  await sleep(t0 + fin * 1000 - performance.now());
  const r = fx.getBoundingClientRect();
  return { fotos: out, rect: { x: r.left, y: r.top, w: r.width, h: r.height } };
}
"""


def main():
    if not (ROOT / "game.html").exists():
        sys.exit(f"missing {ROOT / 'game.html'}; run npm run build first")
    OUT.mkdir(parents=True, exist_ok=True)
    cuadros = OUT / "cuadros"
    cuadros.mkdir(exist_ok=True)
    vids = OUT / "_video"
    shutil.rmtree(vids, ignore_errors=True)

    class Silencioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Silencioso, directory=str(ROOT)))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errores = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--use-angle=d3d11", "--enable-gpu"])
            ctx = b.new_context(viewport={"width": VISTA[0], "height": VISTA[1]},
                                record_video_dir=str(vids), record_video_size={"width": VISTA[0], "height": VISTA[1]})
            pg = ctx.new_page()
            t_video = time.time()
            pg.on("pageerror", lambda e: errores.append(f"pageerror: {e}"))
            pg.on("console", lambda m: m.type == "error" and errores.append(f"console: {m.text}"))
            pg.goto(f"http://127.0.0.1:{port}/game.html?mesa={MESA}")
            pg.wait_for_function("window.__ready === true", timeout=60000)
            pg.wait_for_timeout(1200)
            t_inicio = time.time() - t_video
            res = pg.evaluate(SECUENCIA, [FOTOS, GOLPES, FIN])
            fps = pg.evaluate("() => window.__stats && window.__stats.fps")
            ctx.close()
            b.close()
    finally:
        srv.shutdown()
        srv.server_close()

    # crisp #fx snapshots, cropped to the bubble corner, over a dark backdrop
    for f in res["fotos"]:
        im = Image.open(io.BytesIO(base64.b64decode(f["url"].split(",", 1)[1]))).convert("RGBA")
        fondo = Image.new("RGBA", im.size, (90, 105, 136, 255))
        fondo.alpha_composite(im)
        fondo = fondo.crop(CROP).resize(((CROP[2] - CROP[0]) * ZOOM, (CROP[3] - CROP[1]) * ZOOM), Image.NEAREST)
        estado = f"c{f['combo']}_t{f['timer']:.2f}" if f["resumen"] is None else f"resumen{f['resumen']:.2f}"
        fondo.convert("RGB").save(cuadros / f"{NOMBRE}_{f['at']:.2f}s_{estado}.png")

    webm = OUT / f"{NOMBRE}.webm"
    shutil.move(sorted(glob.glob(str(vids / "*.webm")), key=os.path.getmtime)[-1], webm)
    shutil.rmtree(vids, ignore_errors=True)

    # GIF of the bubble corner: #fx css rect -> logical crop, x4 nearest
    r = res["rect"]
    s = r["w"] / 288
    cx, cy = r["x"] + CROP[0] * s, r["y"] + CROP[1] * s
    cw, ch = (CROP[2] - CROP[0]) * s, (CROP[3] - CROP[1]) * s
    gw, gh = (CROP[2] - CROP[0]) * ZOOM, (CROP[3] - CROP[1]) * ZOOM
    gif = OUT / f"{NOMBRE}.gif"
    vf = (f"crop={int(cw)}:{int(ch)}:{int(cx)}:{int(cy)},scale={gw}:{gh}:flags=neighbor,fps=20,"
          "split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0.0, t_inicio - 0.3):.2f}", "-t", f"{FIN + 0.6:.2f}",
                    "-i", str(webm), "-vf", vf, str(gif)], check=True)

    print("page errors:", len(errores))
    for e in errores:
        print("  ", e)
    print("fps:", fps)
    print("fx rect:", r)
    print("snapshots:", len(res["fotos"]), cuadros)
    print("webm:", webm)
    print("gif:", gif)


if __name__ == "__main__":
    main()
