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
    # ---- Block 2: advanced table mechanics (one file each) ----
    # Recipe 2.2: double metallic tick + short filtered tone when the charge hits 100 %
    Sound("plunger_max", "mecanica", 2, 2, False, 1, 1, 0.1, (
        Layer("tick", "Fruity DX10", (Note(C5 + 12, 0, 20, 1.0), Note(C5 + 12, 30, 20, 0.85)), (0,), (1.0,)),
        Layer("tono", "Fruity DX10", (Note(C5 + 12, 0, 70, 0.4),), (0,), (1.0,)),
    )),
    # Recipe 7: dry metal hit at the mouth + noise whoosh rising 500 -> 3,500 Hz
    Sound("rail_in", "mecanica", 2, 4, False, 1, 1, 0.2, (
        Layer("golpe", "Fruity DX10", (Note(C5 + 12, 0, 30, 1.0),), (0,), (1.0,)),
        Layer("whoosh", "3x Osc", (Note(C5, 0, 160, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 7: wire rolling noise with narrow resonances; the processor closes the loop
    Sound("rail_loop", "mecanica", 2, 1, False, 1, 2, 1.7, (
        Layer("rodar", "3x Osc", (Note(C5, 0, 1600, 1.0),), (0,), (1.0,)),
    ), loop=True),
    # Recipe 7: falling tone (5 semitones in 180 ms) + band-pass sweep down: the ball rolled back
    Sound("rail_back", "mecanica", 2, 3, False, 1, 1, 0.25, (
        Layer("caida", "Fruity DX10", (Note(C5 + 7, 0, 180, 1.0),), (0,), (1.0,)),
        Layer("ruido", "3x Osc", (Note(C5, 0, 180, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 7: metal drop + quick C5 E5 G5 arpeggio
    Sound("rail_out", "mecanica", 2, 4, False, 1, 1, 0.35, (
        Layer("golpe", "Fruit Kick", (Note(C5, 0, 40, 1.0),), (0,), (1.0,)),
        Layer("arpegio", "Fruity DX10", (Note(C5, 0, 80, 1.0), Note(C5 + 4, 50, 80, 1.0), Note(C5 + 7, 100, 150, 1.0)),
              (0,), (1.0,)),
    )),
    # Recipe 8: hollow capture thud + charge pulses speeding up and rising, exactly 0.80 s
    Sound("lock_in", "mecanica", 2, 4, False, 1, 1, 0.8, (
        Layer("captura", "Fruit Kick", (Note(C5, 0, 60, 1.0),), (0,), (1.0,)),
        Layer("carga", "Fruity DX10", tuple(Note(48 + k, t, 22, 0.55 + 0.03 * k) for k, t in enumerate(
            (50, 170, 270, 350, 420, 480, 530, 575, 615, 650, 685, 715, 745))), (0,), (1.0,)),
    ), exact_s=0.80),
    # Recipe 8: solenoid hit + bright C major chord when the lock fires
    Sound("lock_fire", "mecanica", 2, 4, False, 1, 1, 0.3, (
        Layer("solenoide", "Fruit Kick", (Note(C5, 0, 50, 1.0),), (0,), (1.0,)),
        Layer("acorde", "Fruity DX10", (Note(C5, 0, 220, 0.8), Note(C5 + 4, 0, 220, 0.8), Note(C5 + 7, 0, 220, 0.8)),
              (0,), (1.0,)),
    )),
    # Recipe 8: drop into the hole + coil buzz charging, exactly 0.90 s
    Sound("kickout_in", "mecanica", 2, 4, False, 1, 1, 0.9, (
        Layer("caida", "Fruit Kick", (Note(C5, 0, 60, 1.0),), (0,), (1.0,)),
        Layer("bobina", "Fruity DX10", (Note(45, 100, 780, 0.7),), (0,), (1.0,)),
    ), exact_s=0.90),
    # Recipe 8: dry piston shot + noise burst + chime
    Sound("kickout_fire", "mecanica", 2, 4, False, 1, 1, 0.3, (
        Layer("piston", "Fruit Kick", (Note(C5, 0, 45, 1.0),), (0,), (1.0,)),
        Layer("ruido", "3x Osc", (Note(C5, 0, 40, 1.0),), (0,), (1.0,)),
        Layer("chime", "Fruity DX10", (Note(C5 + 7, 20, 180, 0.8),), (0,), (1.0,)),
    )),
    # Recipe 9: vibrating metal clash (ratio ~3.14) + bright C5 -> G5 pulse: saved by the gate
    Sound("valla_save", "mecanica", 2, 3, False, 1, 1, 0.25, (
        Layer("choque", "Fruity DX10", (Note(C5 + 12, 0, 60, 1.0),), (0,), (1.0,)),
        Layer("pulso", "Fruity DX10", (Note(C5, 0, 70, 0.8), Note(C5 + 7, 80, 110, 0.8)), (0,), (1.0,)),
    )),
    # Recipe 9: same clash + gate going down an octave + final clunk at 250 ms
    Sound("valla_break", "mecanica", 2, 4, False, 1, 1, 0.4, (
        Layer("choque", "Fruity DX10", (Note(C5 + 12, 0, 60, 1.0),), (0,), (1.0,)),
        Layer("baja", "Fruity DX10", (Note(55, 30, 220, 0.9),), (0,), (1.0,)),
        Layer("clunk", "Fruit Kick", (Note(C5, 250, 60, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 10: noise crack + heavy plunger hit, saturated
    Sound("knocker", "mecanica", 2, 5, False, 1, 1, 0.15, (
        Layer("crack", "3x Osc", (Note(C5, 0, 30, 1.0),), (0,), (1.0,)),
        Layer("golpe", "Fruit Kick", (Note(C5, 0, 80, 1.0),), (0,), (1.0,)),
    )),
    # Recipe 10: softer knocker + bright C5 E5 G5 C6 arpeggio
    Sound("skill_shot", "mecanica", 2, 5, True, 1, 1, 0.6, (
        Layer("golpe", "Fruit Kick", (Note(C5, 0, 70, 0.7),), (0,), (1.0,)),
        Layer("arpegio", "Fruity DX10", (Note(C5, 0, 65, 1.0), Note(C5 + 4, 65, 65, 1.0), Note(C5 + 7, 130, 65, 1.0),
                                         Note(C5 + 12, 195, 300, 1.0)), (0,), (1.0,)),
    )),
    # Recipe 10: full knocker + five-note arcade fanfare C5 G5 E5 G5 C6
    Sound("new_record", "mecanica", 2, 5, True, 1, 1, 1.0, (
        Layer("golpe", "Fruit Kick", (Note(C5, 0, 80, 1.0),), (0,), (1.0,)),
        Layer("fanfarria", "Fruity DX10", (Note(C5, 0, 110, 1.0), Note(C5 + 7, 120, 110, 1.0), Note(C5 + 4, 240, 110, 1.0),
                                           Note(C5 + 7, 360, 110, 1.0), Note(C5 + 12, 480, 420, 1.0)), (0,), (1.0,)),
    )),
    # Recipe 11: trough coil + the ball bouncing twice on the plunger (90 ms softer, 145 ms very soft)
    Sound("ball_serve", "mecanica", 2, 3, False, 1, 1, 0.3, (
        Layer("bobina", "Fruit Kick", (Note(C5, 0, 30, 1.0),), (0,), (1.0,)),
        Layer("rebote", "Fruit Kick", (Note(C5, 90, 25, 0.6), Note(C5, 145, 20, 0.35)), (0,), (1.0,)),
    )),
    # UI: comic pop when the combo bubble bursts
    Sound("combo_pop", "interfaz", 1, 3, False, 3, 1, 0.08, (
        Layer("cuerpo", "Fruit Kick", (Note(C5 + 3, 0, 45, 1.0),), (0, 0, 0), (1.0, 0.9, 0.95)),
        Layer("clic", "3x Osc", (Note(C5, 0, 6, 0.7),), (0, 0, 0), (1.0, 0.85, 0.95)),
    )),
    # ---- Menu buttons (recipe 12): played by build_menu_sfx.py on tuned mecanica.flp channels ----
    # ui_move: soft micro-switch + quiet A5 (880 Hz) ping
    Sound("ui_move", "menu", 1, 1, False, 1, 1, 0.1, (
        Layer("clic", "3x Osc", (Note(C5, 0, 12, 0.6),), (0,), (1.0,)),
        Layer("tono", "Fruity DX10", (Note(C5 + 9, 0, 18, 0.35),), (0,), (1.0,)),
    )),
    # ui_confirm: micro-switch + quick perfect fourth up C5 -> F5
    Sound("ui_confirm", "menu", 1, 2, False, 1, 1, 0.3, (
        Layer("clic", "3x Osc", (Note(C5, 0, 12, 0.7),), (0,), (1.0,)),
        Layer("salto", "Fruity DX10", (Note(C5, 0, 50, 0.8), Note(C5 + 5, 55, 80, 0.8)), (0,), (1.0,)),
    )),
    # ui_back: softer fourth down F5 -> C5
    Sound("ui_back", "menu", 1, 2, False, 1, 1, 0.3, (
        Layer("clic", "3x Osc", (Note(C5, 0, 12, 0.5),), (0,), (1.0,)),
        Layer("salto", "Fruity DX10", (Note(C5 + 5, 0, 45, 0.6), Note(C5, 50, 70, 0.6)), (0,), (1.0,)),
    )),
    # ui_ball_select: bright metal ping on C6 + the steel ball dropping in its slot
    Sound("ui_ball_select", "menu", 1, 2, False, 1, 1, 0.3, (
        Layer("aro", "Fruity DX10", (Note(C5 + 12, 0, 90, 0.9),), (0,), (1.0,)),
        Layer("golpe", "Fruit Kick", (Note(C5, 0, 25, 0.7),), (0,), (1.0,)),
    )),
)


def by_project(project: str) -> list[Sound]:
    return [s for s in SOUNDS if s.project == project]
