"""Generate the short "cabinet" impulse response used by the Fruity Convolver on sfx_* buses.

Usage: python Audio/herramientas/make_ir.py
Writes Audio/ir/gabinete_35ms.wav (48 kHz, mono, 16-bit): band-limited noise
with an exponential decay and a few early reflections, 35 ms long.
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
LENGTH_MS = 35.0
TAU_MS = 7.0                       # decay time constant
REFLECTIONS_MS = (0.0, 2.3, 4.1, 6.8, 9.5)
OUT = Path(__file__).resolve().parents[1] / "ir" / "gabinete_35ms.wav"


def one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff_hz / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def make_ir(seed: int = 7) -> np.ndarray:
    n = round(SR * LENGTH_MS / 1000)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    # band-limit: lowpass 6 kHz minus lowpass 250 Hz (wooden box, no boom)
    body = one_pole_lowpass(noise, 6000.0) - one_pole_lowpass(noise, 250.0)
    ir = body * np.exp(-t * 1000 / TAU_MS)
    for k, ms in enumerate(REFLECTIONS_MS):
        ir[round(SR * ms / 1000)] += 0.9 * (0.7 ** k)
    fade = min(n, round(SR * 0.003))
    ir[-fade:] *= np.linspace(1.0, 0.0, fade)
    return ir / np.abs(ir).max() * 0.9


def write_wav(path: Path, x: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    write_wav(OUT, make_ir())
    print(OUT)
