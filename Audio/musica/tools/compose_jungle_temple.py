"""Jungle Temple (bgm_templo): a fast jungle swing with a mysterious frame, 138 BPM, A dorian, 32 bars (55.7 s).

References Aldo gave (2026-12-07), for style only, no melody taken from them: "DK Island Swing" (Donkey Kong
Country) and Terraria "Jungle" (mystery, a flute as the voice, tribal drums, a wide wet space). After two
listens Aldo kept the dark A dorian version and asked for what Donkey Kong has: it moves fast, all the time.
So the tempo went from 118 to 138 and the hand drums never stop, not even in the mystery and the bridge.
A brighter major version was tried and rejected ("it does not have to be cheerful"). One 8-bar section each:
  A  mystery   pad and strings, kalimba ostinato, a far flute, taiko, toms and running hand drums
  B  groove    the swing in full: slap bass, marimba hook, steel drum answers, kick, rim and hand drums
  C  chorus    the flute takes the melody over the groove, steel drums double it, brass answers
  D  bridge    choir and strings, the hand drums keep running, the taiko grows, the toms roll into A
Instruments with license only: FLEX presets in flex_bank_jungle.flp (make_flex_bank_jungle.py) and FL
factory drum samples.

Dark variant (--dark, 2026-12-07, Aldo asked for "a little more dark" and to keep this one to compare): natural
minor instead of dorian (F instead of F#), an E7 at the end of the mystery, a Bb chord in the bridge, pad, brass
and steel drums an octave lower, a low choir under the chorus and the taiko marking every groove bar.
The fast version before it is kept in respaldos/templo_rapida_138/.

Usage: python compose_jungle_temple.py          (renders the loop, writes masters_wav/bgm_templo.wav)
       python compose_jungle_temple.py --dark   (the dark variant, writes masters_wav/bgm_templo_dark.wav)
       add --web to also encode the game files
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from flp_studio_engine import ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec, render_song_pipeline
from music_helpers import add_chord, n

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"
REVERB = r"Plugin presets\Effects\Fruity Reeverb 2"
DELAY = r"Plugin presets\Effects\Fruity Delay 3"
DRUMS = r"Packs\Drums"

BPM = 138
BAR = 4.0
SWING = 0.16  # the offbeat eighth lands at 0.66 of the beat: a triplet shuffle

# FLEX preset names as saved in flex_bank_jungle.flp, and octave fixes (semitones) for presets that do not
# sound at the written key
PRESET = {
    "slap": "Slap Bass 1", "marimba": "Marimba", "steel": "Steel Drums", "flute": "Pan Flute",
    "kalimba": "Kalimba", "brass": "Brass Section 1", "strings": "Strings 1", "choir": "Choir Aahs",
    "taiko": "Taiko", "pad": "Warm Pad",
}
OCT = {k: 0 for k in PRESET}

# channel indexes
(KICK, RIM, CONGA, BONGO, TOM, SHAKER, WOOD, GUIRO, TAIKO, SLAP, MARIMBA, STEEL, FLUTE, KALIMBA, BRASS,
 STRINGS, CHOIR, PAD) = range(18)

V = {
    "Am9": ["A3", "C4", "E4", "G4", "B4"],
    "Am7": ["A3", "C4", "E4", "G4"],
    "D9": ["F#3", "C4", "E4", "A4"],
    "Fmaj7": ["F3", "A3", "C4", "E4"],
    "G": ["G3", "B3", "D4", "G4"],
    "G6": ["G3", "B3", "D4", "E4"],
    "Em7": ["E3", "G3", "B3", "D4"],
    "E7": ["E3", "G#3", "B3", "D4"],
    "E7sus": ["E3", "A3", "B3", "D4"],
    "C": ["C4", "E4", "G4", "C5"],
    "G/B": ["B3", "D4", "G4", "B4"],
    "F": ["F3", "A3", "C4", "F4"],
    "Dm9": ["D3", "F3", "A3", "C4", "E4"],
    "Bbmaj7": ["Bb3", "D4", "F4", "A4"],
}
ROOT = {"Am9": "A1", "Am7": "A1", "D9": "D2", "Fmaj7": "F1", "G": "G1", "G6": "G1", "Em7": "E1", "E7": "E1",
        "E7sus": "E1", "C": "C2", "G/B": "B1", "F": "F1", "Dm9": "D2", "Bbmaj7": "Bb1"}
MYSTERY = ["Am9", "Am9", "Fmaj7", "Fmaj7", "Am9", "Am9", "Em7", "G6"]
GROOVE = ["Am7", "D9", "Am7", "D9", "Fmaj7", "G", "Am7", "E7"]
CHORUS = ["C", "G/B", "Am7", "D9", "F", "G", "Am7", "E7"]
BRIDGE = ["Fmaj7", "Em7", "Dm9", "Am9", "Fmaj7", "Em7", "Dm9", "E7sus"]
DARK_MYSTERY = ["Am9", "Am9", "Fmaj7", "Fmaj7", "Am9", "Am9", "Dm9", "E7"]
DARK_GROOVE = ["Am7", "Dm9", "Am7", "Dm9", "Fmaj7", "G", "Am7", "E7"]
DARK_CHORUS = ["Fmaj7", "Em7", "Am7", "Dm9", "F", "G", "Am7", "E7"]
DARK_BRIDGE = ["Fmaj7", "Em7", "Dm9", "Am9", "Bbmaj7", "Am9", "Dm9", "E7sus"]


def darken(events):
    # natural minor: every F# becomes F
    return [(e[0].replace("F#", "F") if isinstance(e[0], str) else e[0],) + tuple(e[1:]) for e in events]

# melodies: (pitch, beats[, velocity scale]), one line per bar
FAR_FLUTE = [(None, 2), ("E5", 1), ("A5", 1),
             ("G5", 1.5), ("F#5", .5), ("E5", 2),
             (None, 2), ("D5", .5), ("E5", .5), ("C5", 1),
             ("B4", 3), (None, 1),
             (None, 2), ("E5", 1), ("A5", 1),
             ("B5", 1.5), ("A5", .5), ("G5", 1), ("E5", 1),
             ("G5", 1), ("F#5", 1), ("D5", 1), ("E5", 1),
             ("E5", 2), (None, 2)]
HOOK = [("A4", .5), ("C5", .5), ("E5", .5), ("A5", .5), (None, .5), ("G5", .5), ("E5", 1),
        ("F#5", .5), ("E5", .5), ("D5", .5), ("C5", .5), ("A4", 1), (None, 1),
        ("A4", .5), ("C5", .5), ("E5", .5), ("A5", .5), (None, .5), ("E5", .5), ("G5", 1),
        ("A5", .5), ("F#5", .5), ("E5", .5), ("D5", .5), ("E5", 1), (None, 1),
        ("C5", .5), ("F5", .5), ("A5", .5), ("C6", .5), (None, .5), ("A5", .5), ("G5", 1),
        ("B5", .5), ("A5", .5), ("G5", .5), ("D5", .5), ("B4", 1), (None, 1),
        ("C5", .5), ("E5", .5), ("A5", 1), ("G5", .5), ("E5", .5), ("C5", 1),
        ("B4", .5), ("D5", .5), ("G#5", .5), ("B5", .5), ("E5", 1), (None, 1)]
# steel drum answers in the holes the hook leaves (beats 3-4 of the even bars)
ANSWER = [(None, 4),
          (None, 3), ("A5", .5), ("D6", .5),
          (None, 4),
          (None, 3), ("F#5", .5), ("A5", .5),
          (None, 4),
          (None, 3), ("D6", .5), ("B5", .5),
          (None, 4),
          (None, 3), ("E6", .5), ("D6", .5)]
CHORUS_TUNE = [("E5", 1), ("G5", .5), ("A5", .5), ("G5", 1), ("E5", 1),
               ("D5", 1.5), ("B4", .5), ("D5", 1), ("G5", 1),
               ("A5", 1.5), ("G5", .5), ("E5", 1), ("C5", 1),
               ("E5", 2), ("F#5", 1), ("A5", 1),
               ("C6", 1, 1.05), ("A5", .5), ("G5", .5), ("F5", 1), ("A5", 1),
               ("G5", 1.5), ("D5", .5), ("B4", 1), ("D5", 1),
               ("E5", .5), ("G5", .5), ("A5", 1), ("C6", 1, 1.05), ("B5", .5), ("A5", .5),
               ("G#5", 2), ("B5", 1), (None, 1)]
# bridge: the flute low and slow, call and answer with the choir
LOW_FLUTE = [(None, 4),
             (None, 2), ("B4", 1), ("D5", 1),
             ("C5", 3), (None, 1),
             (None, 2), ("E5", 1), ("C5", 1),
             ("A4", 4),
             (None, 2), ("G4", 1), ("B4", 1),
             ("A4", 2), ("F4", 2),
             ("E4", 3), (None, 1)]


def sw(t: float) -> float:
    # shuffle: an eighth on the offbeat comes late
    frac = t - int(t)
    return t + SWING if abs(frac - 0.5) < 1e-6 else t


def tune(out: list[Note], ch: int, start: float, events, vel: float, legato: float = 0.9, transpose: int = 0) -> None:
    t = start
    for ev in events:
        pitch, dur = ev[0], float(ev[1])
        scale = float(ev[2]) if len(ev) > 2 else 1.0
        if pitch is not None:
            on = sw(t)
            off = sw(t + dur) if dur < 1 else t + dur
            out.append(Note(ch, on, max(0.06, (off - on) * legato), n(pitch) + transpose, min(1.0, vel * scale)))
        t += dur


def eighths(out: list[Note], ch: int, start: float, grid: str, vel: float, midi: int = 60, dur: float = 0.2) -> None:
    # one bar of eighths: 'X' accent, 'x' normal, 'o' ghost, '.' rest; offbeats shuffled
    levels = {"X": 1.0, "x": 0.8, "o": 0.5}
    clean = [c for c in grid if c != " "]
    for i, c in enumerate(clean):
        if c in levels:
            out.append(Note(ch, sw(start + i * 0.5), dur, midi, min(1.0, vel * levels[c])))


def chords(out: list[Note], ch: int, start: float, names: list[str], vel: float, transpose: int = 0) -> None:
    for i, name in enumerate(names):
        add_chord(out, ch, start + i * BAR, BAR - 0.05, V[name], vel, transpose=transpose)


def kalimba(out: list[Note], start: float, names: list[str], vel: float) -> None:
    # shuffled eighths walking up and down the chord an octave over the pad
    order = (0, 2, 1, 3, 2, 1, 3, 2)
    for i, name in enumerate(names):
        notes = [n(p) + 12 + OCT["kalimba"] for p in V[name]]
        for k in range(8):
            v = vel * (1.0 if k % 2 == 0 else 0.75)
            out.append(Note(KALIMBA, sw(start + i * BAR + k * 0.5), 0.3, notes[order[k] % len(notes)], v))


def slap(out: list[Note], start: float, names: list[str], vel: float) -> None:
    # root, ghost, octave pop, fifth: the bouncing bass of the shuffle
    for i, name in enumerate(names):
        r = n(ROOT[name]) + 12 + OCT["slap"]
        fifth = r + 7
        t = start + i * BAR
        line = [(0, r, 1.0, .4), (.5, r, .5, .2), (1, r + 12, .85, .2), (1.5, fifth, .7, .3),
                (2, r, .95, .4), (2.5, r + 10, .6, .2), (3, r + 12, .85, .2), (3.5, fifth, .7, .3)]
        for off, p, v, d in line:
            out.append(Note(SLAP, sw(t + off), d, p, vel * v))


def marimba_comp(out: list[Note], start: float, names: list[str], vel: float) -> None:
    # soft offbeat chord stabs under the chorus melody
    for i, name in enumerate(names):
        t = start + i * BAR
        for off in (0.5, 1.5, 2.5, 3.5):
            add_chord(out, MARIMBA, sw(t + off), 0.25, V[name][1:], vel, transpose=12 + OCT["marimba"])


def hand_drums(out: list[Note], start: float, bars: int, vel: float) -> None:
    for bar in range(bars):
        t = start + bar * BAR
        eighths(out, CONGA, t, ". . x o . x x .", vel, midi=55)
        eighths(out, CONGA, t, ". . . . x . . .", vel, midi=60)
        eighths(out, BONGO, t, "x o . x o . . x", vel * 0.8, midi=64)
        eighths(out, SHAKER, t, "x o x o x o x o", vel * 0.7)


def running_drums(out: list[Note], start: float, bars: int, vel: float) -> None:
    # the quiet version of the hand drums for the mystery and the bridge: they keep the speed, not the weight
    for bar in range(bars):
        t = start + bar * BAR
        eighths(out, CONGA, t, "x o o x o o x o", vel, midi=55)
        eighths(out, BONGO, t, ". o x . o x . x", vel * 0.75, midi=64)
        eighths(out, SHAKER, t, "x o x o x o x o", vel * 0.8)


def build_bgm_templo(dark: bool = False) -> SongSpec:
    channels = [
        ChannelSpec("Kick", "sampler", rf"{DRUMS}\Kicks\22in Kick.wav", 1, volume=0.95, color=(150, 95, 45), is_drum=True, drum_midi_note=36),
        ChannelSpec("Rim", "sampler", rf"{DRUMS}\Snares\Stick Rim 1.wav", 2, volume=0.95, pan=0.08, color=(190, 125, 55), is_drum=True, drum_midi_note=37),
        ChannelSpec("Conga", "sampler", rf"{DRUMS}\Percussion\Linn Conga.wav", 3, volume=0.76, pan=-0.25, color=(210, 145, 65), is_drum=True, drum_midi_note=63),
        ChannelSpec("Bongo", "sampler", rf"{DRUMS}\Percussion\Industrial Bongo.wav", 3, volume=0.67, pan=0.25, color=(205, 130, 75), is_drum=True, drum_midi_note=60),
        ChannelSpec("Jungle Tom", "sampler", rf"{DRUMS}\Toms\Jung Tom.wav", 3, volume=0.62, pan=-0.1, color=(175, 105, 50), is_drum=True, drum_midi_note=45),
        ChannelSpec("Shaker", "sampler", rf"{DRUMS}\Percussion\FPC Egg 1.wav", 4, volume=0.85, pan=0.3, color=(225, 200, 95), is_drum=True, drum_midi_note=70),
        ChannelSpec("Woodblock", "sampler", rf"{DRUMS}\Percussion\RD Woodblock.wav", 4, volume=1.00, pan=-0.3, color=(240, 185, 90), is_drum=True, drum_midi_note=76),
        ChannelSpec("Guiro", "sampler", rf"{DRUMS}\Percussion\FPC Guiro.wav", 4, volume=1.00, pan=0.35, color=(230, 170, 80), is_drum=True, drum_midi_note=73),
        ChannelSpec("Taiko", "flex", PRESET["taiko"], 5, volume=0.62, color=(120, 70, 40), gm_program=116),
        ChannelSpec("Slap Bass", "flex", PRESET["slap"], 6, volume=0.70, color=(75, 130, 55), gm_program=36),
        ChannelSpec("Marimba", "flex", PRESET["marimba"], 7, volume=0.88, pan=-0.2, color=(235, 165, 50), gm_program=12),
        ChannelSpec("Steel Drums", "flex", PRESET["steel"], 8, volume=0.73, pan=0.25, color=(250, 220, 110), gm_program=114),
        ChannelSpec("Flute", "flex", PRESET["flute"], 9, volume=0.62, pan=0.05, color=(80, 210, 125), gm_program=75),
        ChannelSpec("Kalimba", "flex", PRESET["kalimba"], 10, volume=0.82, pan=-0.25, color=(170, 230, 140), gm_program=108),
        ChannelSpec("Brass", "flex", PRESET["brass"], 11, volume=0.52, pan=0.1, color=(240, 140, 60), gm_program=61),
        ChannelSpec("Strings", "flex", PRESET["strings"], 12, volume=0.52, pan=-0.1, color=(55, 165, 120), gm_program=48),
        ChannelSpec("Choir", "flex", PRESET["choir"], 13, volume=0.64, pan=0.1, color=(160, 200, 220), gm_program=52),
        ChannelSpec("Pad", "flex", PRESET["pad"], 14, volume=0.37, color=(60, 120, 90), gm_program=89),
    ]
    mixer = [
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Rim", fx_presets=[rf"{REVERB}\Drum Room.fst"]),
        MixerFxSpec(3, "Hand Drums", fx_presets=[rf"{REVERB}\Drum Room.fst"]),
        MixerFxSpec(4, "Shakers"),
        MixerFxSpec(5, "Taiko", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(6, "Bass"),
        MixerFxSpec(7, "Marimba", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(8, "Steel", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(9, "Flute", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(10, "Kalimba", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(11, "Brass", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(12, "Strings", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(13, "Choir", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(14, "Pad", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
    ]
    o = OCT
    mystery, groove, chorus, bridge = (DARK_MYSTERY, DARK_GROOVE, DARK_CHORUS, DARK_BRIDGE) if dark else \
        (MYSTERY, GROOVE, CHORUS, BRIDGE)
    far_flute, hook, answer, chorus_tune = (FAR_FLUTE, HOOK, ANSWER, CHORUS_TUNE)
    if dark:
        far_flute, hook, answer, chorus_tune = map(darken, (far_flute, hook, answer, chorus_tune))
    low = -12 if dark else 0  # pad, brass and steel drums an octave down in the dark variant

    a: list[Note] = []  # misterio
    chords(a, PAD, 0, mystery, 0.5, transpose=low + o["pad"])
    chords(a, STRINGS, 0, mystery, 0.38, transpose=-12 + o["strings"])
    kalimba(a, 0, mystery, 0.5)
    tune(a, FLUTE, 0, far_flute, 0.55, legato=0.95, transpose=o["flute"])
    running_drums(a, 0, 8, 0.6)
    for bar in range(8):
        t = bar * BAR
        a.append(Note(TAIKO, t, 1.5, n("C3") + o["taiko"], 0.7 if bar % 2 == 0 else 0.55))
        eighths(a, KICK, t, "X . . . . . . .", 0.7)
        eighths(a, TOM, t, ". . . x . . x .", 0.55)
        if bar % 2 == 1:
            eighths(a, WOOD, t, ". . . . . . x x", 0.5)
    # last bar: toms climb into the groove
    for k, p in enumerate((45, 45, 48, 48, 52, 52, 55, 57)):
        a.append(Note(TOM, sw(7 * BAR + k * 0.5), 0.2, p, 0.45 + k * 0.06))

    b: list[Note] = []  # groove
    chords(b, PAD, 0, groove, 0.32, transpose=low + o["pad"])
    slap(b, 0, groove, 0.8)
    tune(b, MARIMBA, 0, hook, 0.8, legato=0.8, transpose=o["marimba"])
    tune(b, STEEL, 0, answer, 0.65, legato=0.8, transpose=low + o["steel"])
    if dark:
        for bar in range(8):
            b.append(Note(TAIKO, bar * BAR, 1.5, n("C3") + o["taiko"], 0.7 if bar % 2 == 0 else 0.55))
    hand_drums(b, 0, 8, 0.75)
    for bar in range(8):
        t = bar * BAR
        eighths(b, KICK, t, "X . . . x . . o", 0.9)
        eighths(b, RIM, t, ". . x . . . x .", 0.75)
        if bar % 2 == 1:
            eighths(b, GUIRO, t, ". . . . . . x .", 0.6, dur=0.4)
    eighths(b, TOM, 7 * BAR, ". . . . x x X X", 0.7)  # fill into the chorus

    c: list[Note] = []  # coro
    chords(c, PAD, 0, chorus, 0.35, transpose=low + o["pad"])
    chords(c, STRINGS, 0, chorus, 0.35, transpose=o["strings"])
    if dark:
        chords(c, CHOIR, 0, chorus, 0.4, transpose=-12 + o["choir"])
    slap(c, 0, chorus, 0.85)
    marimba_comp(c, 0, chorus, 0.38)
    tune(c, FLUTE, 0, chorus_tune, 0.82, legato=0.92, transpose=o["flute"])
    tune(c, STEEL, 0, chorus_tune, 0.35, legato=0.8, transpose=12 + low + o["steel"])
    hand_drums(c, 0, 8, 0.85)
    for bar in range(8):
        t = bar * BAR
        eighths(c, KICK, t, "X . . x X . . o", 0.95)
        eighths(c, RIM, t, ". . X . . . X .", 0.8)
    for bar in (0, 4):
        c.append(Note(TAIKO, bar * BAR, 2, n("C3") + o["taiko"], 0.85))
    # brass answers at the end of each two-bar phrase
    for bar in (1, 3, 5):
        add_chord(c, BRASS, sw(bar * BAR + 3.5), 0.4, V[chorus[bar]], 0.75, transpose=low + o["brass"])
    add_chord(c, BRASS, 7 * BAR + 2, 0.4, V["E7"], 0.8, transpose=low + o["brass"])
    add_chord(c, BRASS, sw(7 * BAR + 2.5), 1.2, V["E7"], 0.85, transpose=low + o["brass"])

    d: list[Note] = []  # puente
    chords(d, CHOIR, 0, bridge, 0.5, transpose=o["choir"])
    chords(d, STRINGS, 0, bridge, 0.42, transpose=-12 + o["strings"])
    chords(d, PAD, 0, bridge, 0.4, transpose=low + o["pad"])
    kalimba(d, 0, bridge, 0.42)
    tune(d, FLUTE, 0, LOW_FLUTE, 0.6, legato=0.95, transpose=o["flute"])
    running_drums(d, 0, 8, 0.55)
    for i, name in enumerate(bridge):
        d.append(Note(SLAP, i * BAR, BAR - 0.2, n(ROOT[name]) + 12 + o["slap"], 0.5))
    for bar in range(7):
        t = bar * BAR
        hits = "X . . . . . . ." if bar < 2 else "X . . . X . . ." if bar < 4 else "X . . x X . x x"
        eighths(d, TAIKO, t, hits, 0.6 + bar * 0.04, midi=n("C3") + o["taiko"], dur=0.5)
    # last bar: the taiko and the toms roll straight into the mystery of A, no stop
    eighths(d, TAIKO, 7 * BAR, "X . X . X x X x", 0.75, midi=n("C3") + o["taiko"], dur=0.4)
    for k, p in enumerate((45, 48, 45, 48, 52, 52, 55, 57)):
        d.append(Note(TOM, sw(7 * BAR + k * 0.5), 0.2, p, 0.45 + k * 0.05))

    patterns = [
        PatternSpec(1, "A misterio", 8, a, (55, 120, 90)),
        PatternSpec(2, "B groove", 8, b, (235, 165, 50)),
        PatternSpec(3, "C coro", 8, c, (80, 210, 125)),
        PatternSpec(4, "D puente", 8, d, (120, 110, 160)),
    ]
    clips = [ClipSpec(i + 1, i * 8, 8, 1) for i in range(4)]
    return SongSpec("Jungle Temple (fast jungle swing)", BPM, channels, patterns, clips, mixer, loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    dark = "--dark" in sys.argv
    res = render_song_pipeline(build_bgm_templo(dark), "bgm_templo_dark" if dark else "bgm_templo", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
