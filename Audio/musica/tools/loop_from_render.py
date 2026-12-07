"""Build a seamless game loop from a single-pass FL Studio render (File > Export > WAV, tail left in).

Used when the .flp was edited by hand in FL (so render_song_pipeline cannot rebuild it from code).
The reverb tail past the loop end is overlap-added onto the loop start, which is what pass #2 of a
2x render contains; then the usual leveling and web encoding from flp_studio_engine run.

Usage: python loop_from_render.py <render.wav> <slug> <bpm> <bars> [--lufs -15.5]
"""
import argparse
import pathlib
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from flp_studio_engine import encode_web_loop, slice_seamless_loop_wav  # noqa: E402

MUSIC_ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB_MUSIC = MUSIC_ROOT.parents[1] / "pindungeon-daily" / "public" / "assets" / "music"
SR = 48000


def load_48k(path: pathlib.Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def fold_tail(audio: np.ndarray, loop_samples: int) -> np.ndarray:
    # loop body with everything rendered past the loop end added back at its start
    seg = audio[:loop_samples].copy()
    if len(seg) < loop_samples:
        seg = np.vstack([seg, np.zeros((loop_samples - len(seg), 2), dtype=np.float32)])
    tail = audio[loop_samples:]
    while len(tail):
        n = min(len(tail), loop_samples)
        seg[:n] += tail[:n]
        tail = tail[n:]
    return seg


def write_wav16(path: pathlib.Path, audio: np.ndarray) -> None:
    # scaled down only if the fold clips; slice_seamless_loop_wav levels it afterwards
    peak = float(np.max(np.abs(audio))) or 1.0
    scaled = audio / max(peak, 1.0)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(np.round(scaled * 32767.0).astype("<i2").tobytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("render")
    ap.add_argument("slug")
    ap.add_argument("bpm", type=float)
    ap.add_argument("bars", type=int)
    ap.add_argument("--lufs", type=float, default=-15.5)
    a = ap.parse_args()

    loop_samples = int(round(a.bars * 4 * 60.0 / a.bpm * SR))
    seg = fold_tail(load_48k(pathlib.Path(a.render)), loop_samples)
    tmp_dir = MUSIC_ROOT / "_render_tmp"
    tmp_dir.mkdir(exist_ok=True)
    doubled = tmp_dir / f"{a.slug}_2x.wav"
    write_wav16(doubled, np.vstack([seg, seg]))  # pass #2 of this file is the folded loop
    master = MUSIC_ROOT / "masters_wav" / f"{a.slug}.wav"
    stats = slice_seamless_loop_wav(doubled, master, a.bpm, a.bars, target_lufs=a.lufs)
    stats.update(encode_web_loop(master, WEB_MUSIC, a.slug))
    doubled.unlink(missing_ok=True)
    print(stats)


if __name__ == "__main__":
    main()
