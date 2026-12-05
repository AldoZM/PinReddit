"""Music theory, phrasing, groove, and drum arrangement helpers for PinReddit FL Studio compositions."""

from __future__ import annotations

from typing import Iterable, Sequence
from flp_studio_engine import Note

_NOTE_SEMITONES = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11, "B#": 0,
}


def n(name: str) -> int:
    """Convert scientific pitch name like 'C4', 'F#3', 'Bb5' to concert MIDI number (C4=60, A4=69)."""
    s = name.strip()
    if len(s) >= 2 and s[1] in ("#", "b"):
        pc, oct_s = s[:2], s[2:]
    else:
        pc, oct_s = s[:1], s[1:]
    return (int(oct_s) + 1) * 12 + _NOTE_SEMITONES[pc]


def chord(names: Sequence[str], transpose: int = 0) -> list[int]:
    return [n(x) + transpose for x in names]


def add_chord(
    out: list[Note],
    ch: int,
    beat: float,
    dur: float,
    pitches: Sequence[int | str],
    vel: float = 0.72,
    pan: float = 0.0,
    strum: float = 0.0,
    transpose: int = 0,
) -> None:
    """Add a block or lightly strummed chord."""
    for i, p in enumerate(pitches):
        midi = (n(p) if isinstance(p, str) else p) + transpose
        st = beat + i * strum
        d = max(0.08, dur - i * strum)
        out.append(Note(ch, st, d, midi, vel, pan))


def add_melody(
    out: list[Note],
    ch: int,
    start_beat: float,
    events: Sequence[tuple[str | int | None, float] | tuple[str | int | None, float, float]],
    base_vel: float = 0.84,
    legato: float = 0.90,
    pan: float = 0.0,
    transpose: int = 0,
    swing: float = 0.0,
) -> float:
    """Append sequential melody notes. Each tuple is (pitch_or_None, dur_beats[, vel_scale]).
    Returns ending beat position.
    """
    t = start_beat
    for ev in events:
        pitch = ev[0]
        dur = float(ev[1])
        vscale = float(ev[2]) if len(ev) > 2 else 1.0
        if pitch is not None:
            midi = (n(pitch) if isinstance(pitch, str) else int(pitch)) + transpose
            t_sw = apply_swing(t, swing)
            vel = max(0.08, min(1.0, base_vel * vscale))
            out.append(Note(ch, t_sw, max(0.06, dur * legato), midi, vel, pan))
        t += dur
    return t


def apply_swing(beat: float, swing: float = 0.0, grid: float = 0.25) -> float:
    """Delay odd 16th-note (or 8th-note) subdivisions by `swing` fraction of grid (e.g. 0.18 for jazz-funk)."""
    if swing <= 0.0:
        return beat
    step = round(beat / grid)
    if abs(beat - step * grid) < 1e-4 and (step % 2 == 1):
        return beat + swing * grid
    return beat


def add_arp(
    out: list[Note],
    ch: int,
    start_beat: float,
    total_beats: float,
    pitches: Sequence[int | str],
    step: float = 0.25,
    pattern: Sequence[int] | None = None,
    vel: float = 0.68,
    gate: float = 0.72,
    pan: float = 0.0,
    transpose: int = 0,
    swing: float = 0.0,
    accent_every: int = 4,
) -> None:
    """Generate a rhythmic arpeggio over total_beats."""
    midis = [(n(p) if isinstance(p, str) else int(p)) + transpose for p in pitches]
    if not midis:
        return
    pat = list(pattern) if pattern is not None else list(range(len(midis)))
    steps = int(round(total_beats / step))
    for i in range(steps):
        idx = pat[i % len(pat)] % len(midis)
        t = apply_swing(start_beat + i * step, swing, step)
        v = vel * (1.08 if (accent_every and i % accent_every == 0) else 0.88 if i % 2 == 1 else 0.96)
        out.append(Note(ch, t, step * gate, midis[idx], min(1.0, v), pan))


def add_steps(
    out: list[Note],
    ch: int,
    bar_start_beat: float,
    grid_str: str,
    midi: int = 60,
    base_vel: float = 0.85,
    step: float = 0.25,
    dur: float = 0.20,
    pan: float = 0.0,
    swing: float = 0.0,
) -> None:
    """Step-sequencer string parser (16 chars = 1 bar of 16ths).
    'X' = accent (1.0), 'x' = normal (0.82), 'o' = soft/ghost (0.52), '.' / ' ' = rest.
    Spaces and '|' separators are ignored for readability.
    """
    clean = [c for c in grid_str if c not in (" ", "|", "_")]
    vel_map = {"X": 1.0, "x": 0.82, "o": 0.50, "g": 0.35}
    for i, c in enumerate(clean):
        if c in vel_map:
            t = apply_swing(bar_start_beat + i * step, swing, step)
            out.append(Note(ch, t, dur, midi, min(1.0, base_vel * vel_map[c]), pan))
