"""Slowed + reverb version of a finished game loop, still seamless.

Plays the loop slower like a slowed-down record (tempo and pitch drop together), then adds a long, dark reverb.
Both steps are circular (the loop is tiled before resampling, the reverb tail wraps onto the start), so the
result loops without a seam. Leveling is the usual one of flp_studio_engine.

Usage: python make_slowed.py <slug> <bpm> <bars> <new_bpm> [--wet 0.32] [--out <new_slug>] [--web] [--web-as <name>]
       [--soft-limit]
  e.g. python make_slowed.py bgm_templo_dark 138 32 115      ->  masters_wav/bgm_templo_dark_slowed.wav
  --web-as names the game files differently from the master, so the source master is not overwritten:
       python make_slowed.py bgm_ciberciudad 100 32 85 --web --web-as bgm_ciberciudad
"""
import argparse
import pathlib
import sys
import wave
from fractions import Fraction

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from flp_studio_engine import encode_web_loop, slice_seamless_loop_wav  # noqa: E402
from loop_from_render import load_48k  # noqa: E402

MUSIC_ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB_MUSIC = MUSIC_ROOT.parents[1] / "pindungeon-daily" / "public" / "assets" / "music"
SR = 48000


def slow_down(loop: np.ndarray, factor: Fraction) -> np.ndarray:
    # factor < 1 slows; resample the middle of three copies so both ends see real neighbours
    up, down = factor.denominator, factor.numerator
    tiled = np.vstack([loop, loop, loop])
    out = np.stack([resample_poly(tiled[:, c], up, down) for c in range(2)], axis=1)
    n = int(round(len(loop) * up / down))
    return out[n:2 * n]


def reverb_ir(seconds: float = 3.2, seed: int = 7) -> np.ndarray:
    # decorrelated stereo noise with an exponential decay, darker as it fades (low-passed tail)
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 6.9 / seconds)  # -60 dB at the end
    ir = rng.standard_normal((n, 2)) * env[:, None]
    sos = butter(2, 3200, "low", fs=SR, output="sos")
    ir = sosfilt(sos, ir, axis=0)
    pre = int(0.025 * SR)  # 25 ms pre-delay
    ir = np.vstack([np.zeros((pre, 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0, keepdims=True))


def circular_reverb(loop: np.ndarray, wet: float) -> np.ndarray:
    ir = reverb_ir()
    n = len(loop)
    size = 1 << int(np.ceil(np.log2(n + len(ir))))
    wet_sig = np.fft.irfft(np.fft.rfft(loop, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)
    # wrap the tail past the loop end back onto its start
    folded = wet_sig[:n].copy()
    tail = wet_sig[n:n + len(ir)]
    folded[:len(tail)] += tail
    dry_rms = np.sqrt((loop ** 2).mean())
    folded *= dry_rms / (np.sqrt((folded ** 2).mean()) + 1e-12)
    return (1 - wet) * loop + wet * folded


def soft_limit(audio: np.ndarray, rms_db: float, knee_db: float = -7.0, ceiling_db: float = -1.5) -> np.ndarray:
    # raise to the target RMS and round off only the peaks over the knee; one sample at a time, so the seam stays clean
    x = audio * (10 ** (rms_db / 20) / (np.sqrt((audio ** 2).mean()) + 1e-12))
    k, c = 10 ** (knee_db / 20), 10 ** (ceiling_db / 20)
    a = np.abs(x)
    over = a > k
    x[over] = np.sign(x[over]) * (k + (c - k) * np.tanh((a[over] - k) / (c - k)))
    return x


def write_wav(path: pathlib.Path, audio: np.ndarray) -> None:
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("bpm", type=float)
    ap.add_argument("bars", type=int)
    ap.add_argument("new_bpm", type=float)
    ap.add_argument("--wet", type=float, default=0.32)
    ap.add_argument("--out")
    ap.add_argument("--lufs", type=float, default=-15.5)
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--web-as")
    ap.add_argument("--soft-limit", action="store_true", help="tame drum peaks when the loop ends under --lufs")
    a = ap.parse_args()

    src = load_48k(MUSIC_ROOT / "masters_wav" / f"{a.slug}.wav").astype(np.float64)
    loop_n = int(round(a.bars * 4 * 60 / a.bpm * SR))
    loop = src[:loop_n]
    factor = Fraction(a.new_bpm / a.bpm).limit_denominator(256)  # 112/134 needs 56/67
    slowed = circular_reverb(slow_down(loop, factor), a.wet)
    if a.soft_limit:
        slowed = soft_limit(slowed, a.lufs)
    out_slug = a.out or f"{a.slug}_slowed"
    tmp = MUSIC_ROOT / "_render_tmp" / f"{out_slug}_2x.wav"
    tmp.parent.mkdir(exist_ok=True)
    peak = np.abs(slowed).max()
    write_wav(tmp, np.vstack([slowed, slowed]) / max(1.0, peak / 0.95))
    master = MUSIC_ROOT / "masters_wav" / f"{out_slug}.wav"
    res = slice_seamless_loop_wav(tmp, master, a.new_bpm, a.bars, target_lufs=a.lufs)
    res["factor"] = str(factor)
    res["semitones"] = round(12 * np.log2(float(factor)), 2)
    if a.web:
        res["web"] = encode_web_loop(master, WEB_MUSIC, a.web_as or out_slug)
    print(res)


if __name__ == "__main__":
    main()
