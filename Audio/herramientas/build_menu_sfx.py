"""Render the menu button sounds (project "menu" in sounds.py) on the tuned channels of mecanica.flp.

For each sound: copy mecanica.flp, keep only its notes in one pattern, render with FL64 /R and leave
Audio/render/menu/menu_sfx_<name>.wav, the name process_render.py looks for. Then the peak is set to the
middle of the sound's level range (GUIA_SFX_PINBALL_FL_STUDIO.md 8.1), like moving the bus fader in FL.

Usage: python Audio/herramientas/build_menu_sfx.py   (then: python Audio/herramientas/process_render.py menu)
"""
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

from process_render import LEVEL_RANGES, read_audio, write_wav
from sounds import Sound, by_project

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Audio" / "musica" / "tools"))
from flp_studio_engine import _decode_fl_str, parse_flp, write_flp  # noqa: E402

MECANICA = ROOT / "Audio" / "fl" / "mecanica.flp"
RENDER = ROOT / "Audio" / "render" / "menu"
FL_EXE = Path(r"C:\Program Files\Image-Line\FL Studio 2026\FL64.exe")
PATTERN = 2  # the pattern whose notes are replaced (pattern 1 has no note event in mecanica.flp)
BPM = 120.0

# (sound, layer) -> mecanica.flp channel that already has the right plugin and settings
SOURCE = {
    ("ui_move", "clic"): "flipper_down · clic",
    ("ui_move", "tono"): "sling · ping",
    ("ui_confirm", "clic"): "flipper_down · clic",
    ("ui_confirm", "salto"): "valla_save · pulso",
    ("ui_back", "clic"): "flipper_down · clic",
    ("ui_back", "salto"): "valla_save · pulso",
    ("ui_ball_select", "aro"): "bumper_mech · aro",
    ("ui_ball_select", "golpe"): "ball_serve · rebote",
}


def channel_index(events, name: str) -> int:
    # channel rack index whose name (ev 203 after ev 64) matches, -1 if none
    cur = None
    for i, v in events:
        if i == 64:
            cur = v
        elif i == 203 and cur is not None and isinstance(v, bytes) and _decode_fl_str(v) == name:
            return cur
    return -1


def sound_notes(events, s: Sound, ppq: int) -> list[tuple[int, int, int, int, float]]:
    # (channel, start tick, length tick, key, velocity) for every note of every layer
    tick = ppq * BPM / 60000.0
    out = []
    for layer in s.layers:
        ch = channel_index(events, SOURCE[(s.name, layer.name)])
        for n in layer.notes:
            out.append((ch, round(n.start_ms * tick), max(1, round(n.length_ms * tick)), n.pitch, n.vel))
    return sorted(out, key=lambda x: (x[1], x[0]))


def menu_events(events, notes):
    # one pattern with the notes, every other pattern empty, one playlist clip of it at tick 0
    recs = b"".join(struct.pack("<IHHIBBHBBBBBBBB", pos, 0x4000, ch, ln, key, 0, 0, 120, 0, 64, 0, 64,
                                max(1, min(128, round(vel * 128))), 128, 128) for ch, pos, ln, key, vel in notes)
    out, pat = [], None
    for i, v in events:
        if i == 65:
            pat = v
        if i == 224:
            if pat == PATTERN:
                out.append((i, recs))
            continue
        if i == 233:
            clip = bytearray(v[:88])
            struct.pack_into("<IHHI", clip, 0, 0, 20480, 20480 + PATTERN, 384)
            out.append((i, bytes(clip)))
            continue
        out.append((i, v))
    return out


def render(s: Sound) -> Path:
    fmt, nch, ppq, events = parse_flp(MECANICA)
    RENDER.mkdir(parents=True, exist_ok=True)
    flp = RENDER / f"menu_sfx_{s.name}.flp"
    write_flp(flp, fmt, nch, ppq, menu_events(events, sound_notes(events, s, ppq)))
    wav = flp.with_suffix(".wav")
    wav.unlink(missing_ok=True)
    subprocess.run([str(FL_EXE), "/R", "/Ewav", f"/O{RENDER}", str(flp)], timeout=180, check=False)
    flp.unlink(missing_ok=True)
    if not wav.exists():
        raise RuntimeError(f"FL did not leave {wav.name}")
    # peak to the middle of the level range, measured as the game gets it (mono sounds are a channel mean)
    x, sr = read_audio(wav)
    lo, hi = LEVEL_RANGES[s.level]
    peak = float(np.max(np.abs(x if s.stereo else x.mean(axis=1)))) or 1.0
    write_wav(wav, x * (10 ** ((lo + hi) / 2 / 20) / peak), sr)
    return wav


if __name__ == "__main__":
    for s in by_project("menu"):
        print(render(s))
