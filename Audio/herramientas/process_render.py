"""Turn FL Studio's "Split mixer tracks" render into game-ready sound files.

Usage: python Audio/herramientas/process_render.py <project>
Reads Audio/render/<project>/, writes Audio/masters_wav/ and
pindungeon-daily/public/assets/sfx/ (.m4a + sfx_manifest.json).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from sounds import Sound, by_project

ROOT = Path(__file__).resolve().parents[2]
THRESH_DB = -60.0
GAP_S = 0.6
FADE_MS = 5.0
SR = 48000                 # every file is decoded (and resampled) to this rate
CLIP_DB = -1.0
# peak target per level (dBFS), GUIA_SFX_PINBALL_FL_STUDIO.md section 8.1
LEVEL_RANGES = {1: (-10.0, -7.0), 2: (-6.0, -4.0), 3: (-4.0, -2.5), 4: (-2.5, -1.5), 5: (-3.0, -1.0)}


def _db_to_amp(db: float) -> float:
    return 10 ** (db / 20)


def read_audio(path: Path) -> tuple[np.ndarray, int]:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=channels", "-of", "json", str(path)],
        capture_output=True, check=True, text=True)
    channels = int(json.loads(probe.stdout)["streams"][0]["channels"])
    # FL on a DirectSound device renders at the device rate (44.1 kHz); resample here
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-f", "f32le", "-acodec", "pcm_f32le", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, channels).copy(), SR


def write_wav(path: Path, x: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", str(x.shape[1]),
         "-i", "-", "-c:a", "pcm_s24le", str(path)],
        input=np.ascontiguousarray(x, dtype=np.float32).tobytes(), check=True)


def _encode_m4a(src: Path, dst: Path, channels: int) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    rate = "96k" if channels == 2 else "64k"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:a", "aac", "-b:a", rate, "-ar", "48000",
         "-ac", str(channels), "-movflags", "+faststart", str(dst)], check=True)


def _envelope(x: np.ndarray) -> np.ndarray:
    return np.abs(x).max(axis=1)


def segments(x: np.ndarray, sr: int, thresh_db: float = THRESH_DB, gap_s: float = GAP_S) -> list[tuple[int, int]]:
    loud = np.flatnonzero(_envelope(x) > _db_to_amp(thresh_db))
    if len(loud) == 0:
        return []
    breaks = np.flatnonzero(np.diff(loud) >= gap_s * sr)
    starts = np.concatenate([[loud[0]], loud[breaks + 1]])
    ends = np.concatenate([loud[breaks], [loud[-1]]]) + 1
    return list(zip(starts.tolist(), ends.tolist()))


def _fade_out(x: np.ndarray, sr: int, fade_ms: float = FADE_MS) -> np.ndarray:
    n = min(len(x), round(sr * fade_ms / 1000))
    out = x.copy()
    if n:
        out[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)[:, None]
    return out


def trim(seg: np.ndarray, sr: int, thresh_db: float = THRESH_DB, fade_ms: float = FADE_MS) -> np.ndarray:
    loud = np.flatnonzero(_envelope(seg) > _db_to_amp(thresh_db))
    if len(loud) == 0:
        return seg[:0]
    return _fade_out(seg[loud[0]:loud[-1] + 1], sr, fade_ms)


def fit_exact(seg: np.ndarray, sr: int, seconds: float) -> np.ndarray:
    n = round(seconds * sr)
    if len(seg) >= n:
        return _fade_out(seg[:n], sr)
    return np.concatenate([seg, np.zeros((n - len(seg), seg.shape[1]), seg.dtype)])


def close_loop(seg: np.ndarray, sr: int, xfade_s: float = 0.15) -> np.ndarray:
    # equal-power crossfade of the tail over the head; the loop point is seamless
    n = round(xfade_s * sr)
    t = np.linspace(0.0, 1.0, n, endpoint=False, dtype=np.float32)[:, None]
    out = seg[:-n].copy()
    out[:n] = seg[:n] * np.sin(t * np.pi / 2) + seg[-n:] * np.cos(t * np.pi / 2)
    return out


def peak_db(seg: np.ndarray) -> float:
    peak = float(np.abs(seg).max()) if seg.size else 0.0
    return 20 * np.log10(peak) if peak > 0 else -200.0


def check_level(level: int, peak: float) -> str | None:
    if peak > CLIP_DB:
        return f"CLIP: pico {peak:.1f} dBFS (techo {CLIP_DB})"
    lo, hi = LEVEL_RANGES[level]
    if not lo <= peak <= hi:
        return f"nivel {level}: pico {peak:.1f} dBFS fuera de [{lo}, {hi}]"
    return None


def find_bus(render_dir: Path, name: str) -> Path:
    pattern = re.compile(rf"(^|[^A-Za-z0-9])sfx_{re.escape(name)}$")
    hits = sorted(p for p in Path(render_dir).glob("*.wav") if pattern.search(p.stem))
    if len(hits) != 1:
        found = ", ".join(p.name for p in hits) or "ninguno"
        raise ValueError(f"{name}: se esperaba 1 WAV del bus sfx_{name} en {render_dir}, hay {found}")
    return hits[0]


def leading_silence_ms(path: Path, thresh_db: float = THRESH_DB) -> float:
    x, sr = read_audio(path)
    loud = np.flatnonzero(_envelope(x) > _db_to_amp(thresh_db))
    return 1000.0 * (loud[0] if len(loud) else len(x)) / sr


def _file_names(s: Sound) -> list[str]:
    if s.variations == 1:
        return [f"sfx_{s.name}"]
    return [f"sfx_{s.name}_{i:02d}" for i in range(1, s.variations + 1)]


def _shape_channels(seg: np.ndarray, stereo: bool) -> np.ndarray:
    if not stereo:
        return seg.mean(axis=1, keepdims=True)
    return seg if seg.shape[1] == 2 else np.repeat(seg[:, :1], 2, axis=1)


def process(project: str, render_dir: Path, masters_dir: Path, sfx_dir: Path, manifest_path: Path) -> list[str]:
    warnings, entries = [], {}
    for s in by_project(project):
        x, sr = read_audio(find_bus(render_dir, s.name))
        found = segments(x, sr)
        if len(found) != s.variations:
            raise ValueError(f"{s.name}: se esperaban {s.variations} variaciones y se encontraron {len(found)}")
        files, durations, peaks = [], [], []
        for (a, b), base in zip(found, _file_names(s)):
            seg = trim(x[a:b], sr)
            if s.exact_s is not None:
                seg = fit_exact(seg, sr, s.exact_s)
            if s.loop:
                seg = close_loop(seg, sr)
            seg = _shape_channels(seg, s.stereo)
            wav = masters_dir / f"{base}.wav"
            m4a = sfx_dir / f"{base}.m4a"
            write_wav(wav, seg, sr)
            _encode_m4a(wav, m4a, seg.shape[1])
            peak = peak_db(seg)
            if (msg := check_level(s.level, peak)) is not None:
                warnings.append(f"{base}: {msg}")
            if (lead := leading_silence_ms(m4a)) > FADE_MS:
                warnings.append(f"{base}: el .m4a empieza con {lead:.1f} ms de silencio")
            files.append(m4a.name)
            durations.append(round(len(seg) / sr, 4))
            peaks.append(round(peak, 2))
        entries[s.name] = {"project": project, "files": files, "duration_s": durations, "peak_db": peaks,
                           "channels": 2 if s.stereo else 1, "level": s.level, "loop": s.loop}
    data = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"version": 1, "sounds": {}}
    data["sounds"] = {k: v for k, v in data["sounds"].items() if v.get("project") != project}
    data["sounds"].update(entries)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return warnings


if __name__ == "__main__":
    project = sys.argv[1]
    sfx = ROOT / "pindungeon-daily" / "public" / "assets" / "sfx"
    manifest = sfx / "sfx_manifest.json"
    try:
        found = process(project, ROOT / "Audio" / "render" / project, ROOT / "Audio" / "masters_wav", sfx, manifest)
    except ValueError as err:
        print(f"ERROR {err}")
        sys.exit(1)
    for name, entry in json.loads(manifest.read_text())["sounds"].items():
        if entry["project"] == project:
            for f, d, p in zip(entry["files"], entry["duration_s"], entry["peak_db"]):
                print(f"{f:40s} {d * 1000:7.1f} ms  pico {p:6.1f} dBFS")
    for w in found:
        print(f"AVISO {w}")
    sys.exit(1 if any(w.split(": ", 1)[1].startswith("CLIP") for w in found) else 0)
