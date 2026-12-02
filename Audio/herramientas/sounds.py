"""Catalog of every sound effect: layers, notes, variations, level and length.

One layer = one FL channel and mixer insert ("<sound> · <layer>").
One sound = one bus insert "sfx_<sound>", one pattern and one playlist track.
Pitches follow FL Studio: 60 = C5.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    pitch: int
    start_ms: float
    length_ms: float
    vel: float  # 0..1


@dataclass(frozen=True)
class Layer:
    name: str
    plugin: str
    notes: tuple[Note, ...]
    offsets_ms: tuple[float, ...]  # one per variation
    vels: tuple[float, ...]  # velocity multiplier, one per variation


@dataclass(frozen=True)
class Sound:
    name: str
    project: str
    block: int
    level: int  # 1..5, level table in GUIA_SFX_PINBALL_FL_STUDIO.md section 8.1
    stereo: bool
    variations: int
    bars: int  # bars per variation (2 s each at 120 BPM)
    max_s: float  # longest expected length of one variation
    layers: tuple[Layer, ...]
    exact_s: float | None = None  # forced final length (lock_in, kickout_in)
    loop: bool = False


C5 = 60

SOUNDS: tuple[Sound, ...] = (
    Sound("flipper_up", "mecanica", 1, 2, False, 3, 1, 0.065, (
        Layer("clic", "3x Osc", (Note(C5, 0, 15, 1.0),), (0, 1.5, 3), (1.0, 0.92, 0.97)),
        Layer("bobina", "Fruit Kick", (Note(C5, 0, 40, 1.0),), (0, 0, 0), (1.0, 0.94, 1.0)),
    )),
)


def by_project(project: str) -> list[Sound]:
    return [s for s in SOUNDS if s.project == project]
