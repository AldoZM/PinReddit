"""Main Theme (main_theme), second version: a witchy dungeon march, 112 BPM, D minor, 32 bars (68.6 s).

References Aldo gave (2026-12-07), for style only, no melody taken from them: Banjo-Kazooie "Gruntilda's Lair"
to start from (a mischievous, spooky minor tune with chromatic steps, short notes and an oom-pah bass of tuba
and plucked chords) and Terraria "Dungeon" for the pattern (one dark ostinato that never stops while layers
come in on top). Here the ostinato is a harpsichord in eighths whose top voice walks down D, C#, C, B (the
witch's line cliche). One 8-bar section each:
  A  ostinato  harpsichord alone over a contrabass pedal, timpani on the ones, the organ joins at bar 5
  B  verso     the tuba oom-pah and pizzicato chords come in with kick, snare and hats; the bassoon sneaks
               a chromatic tune
  C  coro      the oboe takes a higher tune, a music box doubles it, choir and organ open up
  D  puente    the drums drop to timpani, organ, choir and strings; the celesta drops fragments; the
               ostinato keeps going and a timpani roll brings back A
Instruments with license only: FLEX presets in flex_bank_main.flp (make_flex_bank_main.py) and FL factory
drum samples.

Usage: python compose_main_theme.py          (renders the loop, writes masters_wav/main_theme.wav)
       python compose_main_theme.py --web    (also encodes the game files)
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
DRUMS = r"Packs\Drums"

BPM = 112
BAR = 4.0
# octave fixes (semitones) for presets that do not sound at the written key
OCT = {"tuba": 0, "contrabass": 0, "harpsichord": 0, "organ": 0, "bassoon": 0, "oboe": 0, "musicbox": 0,
       "celeste": 0, "pizz": 0, "choir": 0, "strings": 0, "timpani": 0}

(KICK, SNARE, HAT, TIMPANI, TUBA, CONTRA, PIZZ, HARPSI, ORGAN, BASSOON, OBOE, MUSICBOX, CELESTE, CHOIR,
 STRINGS) = range(15)

# the "pah" of the oom-pah and the organ chords
V = {
    "Dm": ["F3", "A3", "D4"], "DmM7": ["F3", "A3", "C#4"], "Dm7": ["F3", "A3", "C4"], "Dm6": ["F3", "A3", "B3"],
    "Bb": ["F3", "Bb3", "D4"], "Gm": ["G3", "Bb3", "D4"], "A7": ["G3", "C#4", "E4"], "Eb": ["G3", "Bb3", "Eb4"],
}
ROOT = {"Dm": "D2", "DmM7": "D2", "Dm7": "D2", "Dm6": "D2", "Bb": "Bb1", "Gm": "G1", "A7": "A1", "Eb": "Eb2"}
FIFTH = {"Dm": "A1", "DmM7": "A1", "Dm7": "A1", "Dm6": "A1", "Bb": "F1", "Gm": "D2", "A7": "E2", "Eb": "Bb1"}
# harpsichord ostinato, four notes played twice per bar; the first note walks down chromatically
OST = {
    "Dm": ["D5", "A4", "F5", "A4"], "DmM7": ["C#5", "A4", "F5", "A4"], "Dm7": ["C5", "A4", "F5", "A4"],
    "Dm6": ["B4", "A4", "F5", "A4"], "Bb": ["Bb4", "F4", "D5", "F4"], "Gm": ["G4", "D4", "Bb4", "D4"],
    "A7": ["A4", "E4", "C#5", "G4"], "Eb": ["Eb5", "Bb4", "G5", "Bb4"],
}
CREEP = ["Dm", "DmM7", "Dm7", "Dm6", "Bb", "Gm", "A7", "A7"]
CHORUS = ["Gm", "Dm", "A7", "Dm", "Gm", "Dm", "Eb", "A7"]
BRIDGE = ["Bb", "A7", "Dm", "Dm", "Bb", "A7", "Dm", "A7"]

# melodies: (pitch, beats[, velocity scale]), one line per bar
SNEAK = [("D4", .5), ("F4", .5), ("A4", .5), ("G#4", .5), ("A4", 1), (None, .5), ("D5", .5),
         ("C#5", .5), ("D5", .5), ("C#5", .5), ("A4", .5), ("E4", 1), (None, 1),
         ("C5", .5), ("A4", .5), ("F4", .5), ("A4", .5), ("C5", .5), ("D5", .5), ("Eb5", .5), ("D5", .5),
         ("B4", 1.5), ("G#4", .5), ("A4", 1), (None, 1),
         ("D5", .5), ("F5", .5), ("D5", .5), ("Bb4", .5), ("F4", 1), ("Bb4", .5), ("C5", .5),
         ("D5", .5), ("Eb5", .5), ("D5", .5), ("Bb4", .5), ("G4", 1), (None, 1),
         ("A4", .5), ("C#5", .5), ("E5", .5), ("G5", .5), ("F5", .5), ("E5", .5), ("D5", .5), ("C#5", .5),
         ("E5", 1), ("A4", 1), (None, 2)]
HIGH = [("G5", 1), ("F#5", .5), ("G5", .5), ("Bb5", 1), ("A5", .5), ("G5", .5),
        ("F5", 1.5), ("E5", .5), ("D5", 1), ("A4", 1),
        ("C#5", .5), ("E5", .5), ("G5", .5), ("Bb5", .5), ("A5", 1), ("G5", .5), ("E5", .5),
        ("F5", .5), ("E5", .5), ("D5", 1), (None, 1), ("A4", .5), ("D5", .5),
        ("G5", 1), ("F#5", .5), ("G5", .5), ("D6", 1, 1.05), ("C6", .5), ("Bb5", .5),
        ("A5", 1.5), ("F5", .5), ("D5", 1), ("F5", 1),
        ("G5", .5), ("Bb5", .5), ("Eb6", .5, 1.05), ("D6", .5), ("Bb5", .5), ("G5", .5), ("Eb5", .5), ("G5", .5),
        ("A5", 1), ("C#5", .5), ("E5", .5), ("A5", 1), (None, 1)]
DROPS = [(None, 2), ("F5", .5), ("D5", .5), ("Bb4", 1),
         (None, 2), ("E5", .5), ("C#5", .5), ("A4", 1),
         (None, 1), ("D5", .5), ("F5", .5), ("A5", 1), ("G#5", 1),
         ("A5", 3), (None, 1),
         (None, 2), ("F5", .5), ("D5", .5), ("Bb4", 1),
         (None, 2), ("E5", .5), ("C#5", .5), ("A4", 1),
         (None, 1), ("D5", .5), ("F5", .5), ("A5", 1), ("G#5", 1),
         ("E5", .5), ("G5", .5), ("Bb5", .5), ("C#6", .5), ("E6", 2)]


def tune(out: list[Note], ch: int, start: float, events, vel: float, legato: float = 0.9, transpose: int = 0) -> None:
    t = start
    for ev in events:
        pitch, dur = ev[0], float(ev[1])
        scale = float(ev[2]) if len(ev) > 2 else 1.0
        if pitch is not None:
            out.append(Note(ch, t, max(0.06, dur * legato), n(pitch) + transpose, min(1.0, vel * scale)))
        t += dur


def steps(out: list[Note], ch: int, start: float, grid: str, vel: float, midi: int = 60, dur: float = 0.2) -> None:
    # one bar of eighths: 'X' accent, 'x' normal, 'o' ghost, '.' rest
    levels = {"X": 1.0, "x": 0.8, "o": 0.5}
    for i, c in enumerate(c for c in grid if c != " "):
        if c in levels:
            out.append(Note(ch, start + i * 0.5, dur, midi, min(1.0, vel * levels[c])))


def ostinato(out: list[Note], start: float, names: list[str], vel: float) -> None:
    for i, name in enumerate(names):
        notes = [n(p) + OCT["harpsichord"] for p in OST[name]]
        for k in range(8):
            v = vel * (1.0 if k % 4 == 0 else 0.8 if k % 2 == 0 else 0.68)
            out.append(Note(HARPSI, start + i * BAR + k * 0.5, 0.4, notes[k % 4], v))


def oompah(out: list[Note], start: float, names: list[str], vel: float) -> None:
    # tuba on 1 (root) and 3 (fifth), pizzicato chord on 2 and 4
    for i, name in enumerate(names):
        t = start + i * BAR
        out.append(Note(TUBA, t, 0.8, n(ROOT[name]) + 12 + OCT["tuba"], vel))
        out.append(Note(TUBA, t + 2, 0.8, n(FIFTH[name]) + 12 + OCT["tuba"], vel * 0.85))
        for off in (1, 3):
            add_chord(out, PIZZ, t + off, 0.4, V[name], vel * 0.8, transpose=OCT["pizz"])


def held(out: list[Note], ch: int, start: float, names: list[str], vel: float, transpose: int = 0) -> None:
    for i, name in enumerate(names):
        add_chord(out, ch, start + i * BAR, BAR - 0.05, V[name], vel, transpose=transpose)


def pedal(out: list[Note], start: float, names: list[str], vel: float) -> None:
    for i, name in enumerate(names):
        out.append(Note(CONTRA, start + i * BAR, BAR - 0.1, n(ROOT[name]) + 12 + OCT["contrabass"], vel))


def timpani_ones(out: list[Note], start: float, names: list[str], vel: float) -> None:
    for i, name in enumerate(names):
        out.append(Note(TIMPANI, start + i * BAR, 1.5, n(ROOT[name]) + 12 + OCT["timpani"], vel))


def timpani_roll(out: list[Note], at: float, root: str, vel: float) -> None:
    # sixteenths over the last two beats, growing
    for k in range(8):
        out.append(Note(TIMPANI, at + k * 0.25, 0.25, n(root) + 12 + OCT["timpani"], vel * (0.5 + 0.07 * k)))


def build_main_theme() -> SongSpec:
    channels = [
        ChannelSpec("Kick", "sampler", rf"{DRUMS}\Kicks\22in Kick.wav", 1, volume=1.00, color=(150, 60, 60), is_drum=True, drum_midi_note=36),
        ChannelSpec("Snare", "sampler", rf"{DRUMS}\Snares\GM Snare.wav", 2, volume=0.88, color=(190, 90, 70), is_drum=True, drum_midi_note=38),
        ChannelSpec("Hat", "sampler", rf"{DRUMS}\Hats\Linn CH.wav", 3, volume=0.78, pan=-0.2, color=(200, 190, 110), is_drum=True, drum_midi_note=42),
        ChannelSpec("Timpani", "flex", "Timpani", 4, volume=0.46, color=(120, 70, 50), gm_program=47),
        ChannelSpec("Tuba", "flex", "Tuba", 5, volume=1.00, color=(160, 110, 50), gm_program=58),
        ChannelSpec("Contrabass", "flex", "Contrabass", 5, volume=0.44, color=(90, 60, 40), gm_program=43),
        ChannelSpec("Pizzicato", "flex", "Pizzcato Strings", 6, volume=0.47, pan=0.15, color=(170, 120, 200), gm_program=45),
        ChannelSpec("Harpsichord", "flex", "Harpsichord", 7, volume=1.00, pan=-0.2, color=(200, 150, 240), gm_program=6),
        ChannelSpec("Organ", "flex", "Church Org.1", 8, volume=0.80, color=(110, 80, 160), gm_program=19),
        ChannelSpec("Bassoon", "flex", "Bassoon", 9, volume=0.66, pan=0.05, color=(140, 180, 90), gm_program=70),
        ChannelSpec("Oboe", "flex", "Oboe", 10, volume=0.62, pan=0.05, color=(90, 200, 150), gm_program=68),
        ChannelSpec("Music Box", "flex", "Music Box", 11, volume=0.69, pan=0.25, color=(250, 220, 120), gm_program=10),
        ChannelSpec("Celeste", "flex", "Celeste", 11, volume=0.78, pan=0.25, color=(240, 240, 170), gm_program=8),
        ChannelSpec("Choir", "flex", "Choir Aahs", 12, volume=0.67, color=(150, 170, 210), gm_program=52),
        ChannelSpec("Strings", "flex", "Strings 1", 13, volume=0.48, pan=-0.1, color=(80, 120, 170), gm_program=48),
    ]
    mixer = [
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[rf"{REVERB}\Drum Room.fst"]),
        MixerFxSpec(3, "Hat"),
        MixerFxSpec(4, "Timpani", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(5, "Low"),
        MixerFxSpec(6, "Pizzicato", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(7, "Harpsichord", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(8, "Organ", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(9, "Bassoon", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(10, "Oboe", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(11, "Bells", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(12, "Choir", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(13, "Strings", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
    ]
    o = OCT

    a: list[Note] = []  # ostinato
    ostinato(a, 0, CREEP, 0.8)
    pedal(a, 0, CREEP, 0.55)
    timpani_ones(a, 0, CREEP[:7], 0.7)
    held(a, ORGAN, 4 * BAR, CREEP[4:], 0.4, transpose=o["organ"])
    timpani_roll(a, 7 * BAR + 2, "A1", 0.85)

    b: list[Note] = []  # verso
    ostinato(b, 0, CREEP, 0.75)
    oompah(b, 0, CREEP, 0.8)
    tune(b, BASSOON, 0, SNEAK, 0.85, legato=0.75, transpose=o["bassoon"])
    for bar in range(8):
        t = bar * BAR
        steps(b, KICK, t, "X . . . x . . .", 0.85)
        steps(b, SNARE, t, ". . x . . . x .", 0.7)
        steps(b, HAT, t, "x o x o x o x o", 0.55)
    steps(b, SNARE, 7 * BAR, ". . x . x x X X", 0.75)  # fill into the chorus

    c: list[Note] = []  # coro
    ostinato(c, 0, CHORUS, 0.75)
    oompah(c, 0, CHORUS, 0.85)
    held(c, ORGAN, 0, CHORUS, 0.4, transpose=o["organ"])
    held(c, CHOIR, 0, CHORUS, 0.45, transpose=12 + o["choir"])
    tune(c, OBOE, 0, HIGH, 0.85, legato=0.85, transpose=o["oboe"])
    tune(c, MUSICBOX, 0, HIGH, 0.45, legato=0.6, transpose=12 + o["musicbox"])
    timpani_ones(c, 0, CHORUS, 0.6)
    for bar in range(8):
        t = bar * BAR
        steps(c, KICK, t, "X . . x X . . .", 0.9)
        steps(c, SNARE, t, ". . X . . . X .", 0.8)
        steps(c, HAT, t, "x x x x x x x x", 0.5)

    d: list[Note] = []  # puente
    ostinato(d, 0, BRIDGE, 0.68)
    held(d, ORGAN, 0, BRIDGE, 0.45, transpose=o["organ"])
    held(d, CHOIR, 0, BRIDGE, 0.5, transpose=12 + o["choir"])
    held(d, STRINGS, 0, BRIDGE, 0.42, transpose=o["strings"])
    pedal(d, 0, BRIDGE, 0.55)
    tune(d, CELESTE, 0, DROPS, 0.7, legato=0.9, transpose=o["celeste"])
    timpani_ones(d, 0, BRIDGE[:7], 0.6)
    for bar in range(4, 8):
        steps(d, KICK, bar * BAR, "X . . . X . . .", 0.6)
    timpani_roll(d, 7 * BAR + 2, "A1", 0.9)

    patterns = [
        PatternSpec(1, "A ostinato", 8, a, (110, 80, 160)),
        PatternSpec(2, "B verso", 8, b, (140, 180, 90)),
        PatternSpec(3, "C coro", 8, c, (90, 200, 150)),
        PatternSpec(4, "D puente", 8, d, (80, 120, 170)),
    ]
    clips = [ClipSpec(i + 1, i * 8, 8, 1) for i in range(4)]
    return SongSpec("Main Theme (witchy dungeon march)", BPM, channels, patterns, clips, mixer, loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    res = render_song_pipeline(build_main_theme(), "main_theme", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
