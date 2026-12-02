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
    # Recipe 1, Down version: softer click, lower kick
    Sound("flipper_down", "mecanica", 1, 1, False, 2, 1, 0.045, (
        Layer("clic", "3x Osc", (Note(C5, 0, 12, 0.5),), (0, 1.5), (1.0, 0.94)),
        Layer("bobina", "Fruit Kick", (Note(C5, 0, 30, 1.0),), (0, 0), (1.0, 0.95)),
    )),
    # Recipe 2.1: metallic ratchet tick; the game raises its pitch every 10 %
    Sound("plunger_tick", "mecanica", 1, 2, False, 1, 1, 0.03, (
        Layer("tick", "Fruity DX10", (Note(C5 + 12, 0, 25, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 2.3: spring twang + plunger hitting the ball at 15 ms
    Sound("plunger_release_soft", "mecanica", 1, 3, False, 1, 1, 0.24, (
        Layer("resorte", "Fruity DX10", (Note(C5, 0, 200, 1.0),), (0,), (1.0,)),
        Layer("golpe", "Fruit Kick", (Note(C5, 15, 30, 1.0),), (0,), (1.0,)),
    )),
    Sound("plunger_release_hard", "mecanica", 1, 3, False, 1, 1, 0.24, (
        Layer("resorte", "Fruity DX10", (Note(C5, 0, 200, 1.0),), (0,), (1.0,)),
        Layer("golpe", "Fruit Kick", (Note(C5, 15, 30, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 3: coil kick + skirt ping on G5
    Sound("bumper_mech", "mecanica", 1, 3, False, 3, 1, 0.095, (
        Layer("bobina", "Fruit Kick", (Note(C5, 0, 65, 1.0),), (0, 0, 0), (1.0, 0.93, 0.97)),
        Layer("aro", "Fruity DX10", (Note(C5 + 7, 0, 40, 1.0),), (0, 1, 2), (1.0, 0.93, 0.97)),
    )),
    # Recipe 4: rubber snap (filter sweep inside the pattern) + short coil + quiet ping
    Sound("sling", "mecanica", 1, 2, False, 3, 1, 0.06, (
        Layer("goma", "3x Osc", (Note(C5, 0, 28, 1.0),), (0, 0, 0), (1.0, 0.94, 0.97)),
        Layer("bobina", "Fruit Kick", (Note(C5, 0, 35, 1.0),), (0, 1, 2), (1.0, 0.94, 0.97)),
        Layer("ping", "Fruity DX10", (Note(C5 + 12, 0, 30, 0.4),), (0, 0, 0), (1.0, 0.94, 0.97)),
    )),
    # Recipe 5: hollow plastic "tok" + noise
    Sound("target_mech", "mecanica", 1, 3, False, 2, 1, 0.075, (
        Layer("tok", "Fruity DX10", (Note(C5 + 12, 0, 60, 1.0),), (0, 0), (1.0, 0.93)),
        Layer("ruido", "3x Osc", (Note(C5, 0, 20, 1.0),), (0, 1.5), (1.0, 0.93)),
    )),
    # Recipe 11: falling G4 > D4 > A3 + hollow gutter thud at 300 ms
    Sound("drain", "mecanica", 1, 4, False, 1, 1, 0.45, (
        Layer("caida", "Fruity DX10", (Note(55, 0, 90, 1.0), Note(50, 95, 90, 1.0), Note(45, 190, 90, 1.0)),
              (0,), (1.0,)),
        Layer("canaleta", "Fruit Kick", (Note(C5, 300, 100, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 11: arcade cadence G4 F#4 F4 E4 + electric power-down
    Sound("game_over", "mecanica", 1, 5, True, 1, 2, 1.4, (
        Layer("melodia", "Fruity DX10", (Note(55, 0, 250, 1.0), Note(54, 280, 250, 1.0),
                                         Note(53, 560, 250, 1.0), Note(52, 840, 500, 1.0)),
              (0,), (1.0,)),
        Layer("apagado", "3x Osc", (Note(C5, 1050, 300, 1.0),), (0,), (1.0,)),
    )),
)


def by_project(project: str) -> list[Sound]:
    return [s for s in SOUNDS if s.project == project]
