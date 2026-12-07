"""Night City (bgm_nocturna), second version: a slow synth ballad, 72 BPM, D minor, 32 bars (106.7 s).

Mood asked by Aldo (2026-12-06): introspective loneliness, nostalgia, longing, release, resigned calm. Reference
he gave: Blade Runner style playlists (slow analog synths, brass that swells, long reverbs, almost no drums),
"not so much piano". One 8-bar section per idea:
  A  soledad      a slow pad alone, a few bell notes and high city air, a lot of silence
  B  anhelo       the synth lead enters with a rising phrase that hangs unresolved; drone bass, swelling
                  synth brass and a slow bell arpeggio with echoes
  C  desahogo     lift to F major, a bright pad opens, the bass pulses in eighths, the lead goes up an octave
  D  resignacion  everything settles, the lead walks down and stops on the sus4 of A7sus4, which resolves
                  into the D minor of bar 1 when the loop starts again
Instruments with license only: FLEX presets saved in flex_bank_synth.flp (Fruity Edition runs Sytrus as a demo).

Usage: python compose_nocturna_balada.py          (renders the loop, writes masters_wav/bgm_nocturna.wav)
       python compose_nocturna_balada.py --web    (also encodes the game files)
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from flp_studio_engine import ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec, render_song_pipeline
from music_helpers import add_chord, add_melody, n

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"
REVERB = r"Plugin presets\Effects\Fruity Reeverb 2"

BPM = 72
BAR = 4.0
DELAY = r"Plugin presets\Effects\Fruity Delay 3"
# channel indexes
PAD, BRASS, SKY, BASS, BELL, AIR, LEAD = range(7)

# chord voicings (rootless, the bass plays the root)
V = {
    "Dm9": ["F3", "A3", "C4", "E4"],
    "Bbmaj7": ["D3", "F3", "A3", "C4"],
    "Gm9": ["F3", "A3", "Bb3", "D4"],
    "Gm6": ["E3", "G3", "Bb3", "D4"],
    "A7sus4": ["G3", "A3", "D4", "E4"],
    "A7b9": ["G3", "Bb3", "C#4", "E4"],
    "A7": ["G3", "C#4", "E4", "A4"],
    "Fmaj7": ["A3", "C4", "E4", "G4"],
    "Em7b5": ["G3", "Bb3", "D4", "E4"],
    "C7": ["E3", "G3", "Bb3", "D4"],
    "Am7": ["G3", "C4", "E4", "A4"],
    "Dm7": ["F3", "A3", "C4", "D4"],
    "Gm7": ["F3", "Bb3", "D4", "G4"],
    "Dm/F": ["F3", "A3", "D4", "E4"],
}
ROOT = {"Dm9": "D2", "Bbmaj7": "Bb1", "Gm9": "G2", "Gm6": "G2", "A7sus4": "A1", "A7b9": "A1", "A7": "A1",
        "Fmaj7": "F2", "Em7b5": "E2", "C7": "C2", "Am7": "A2", "Dm7": "D2", "Gm7": "G2", "Dm/F": "F2"}

# (chord, bars) per section
CHORDS = {
    "A": [("Dm9", 2), ("Bbmaj7", 2), ("Gm9", 2), ("A7sus4", 1), ("A7b9", 1)],
    "B": [("Fmaj7", 2), ("Em7b5", 1), ("A7", 1), ("Dm9", 2), ("Bbmaj7", 1), ("A7sus4", 1)],
    "C": [("Bbmaj7", 1), ("C7", 1), ("Am7", 1), ("Dm7", 1), ("Gm7", 1), ("C7", 1), ("Fmaj7", 1), ("A7", 1)],
    "D": [("Gm9", 2), ("Gm6", 2), ("Dm/F", 2), ("Em7b5", 1), ("A7sus4", 1)],
}

# lead melody, written an octave up (pitch, beats[, velocity scale])
LEAD_B = [(None, 1), ("A4", .5), ("C5", .5), ("E5", 2.5), ("D5", .5), ("C5", 1), ("A4", 2),
         ("G4", 1), ("Bb4", 1), ("D5", 1.5), ("E5", .5),
         ("F5", 2), ("E5", 1), ("C#5", 1),
         ("D5", 3), (None, .5), ("A4", .5), ("C5", 1), ("D5", 1), ("E5", 1), ("F5", 1),
         ("G5", 3), ("F5", 1),
         ("E5", 4, .9)]
LEAD_C = [(None, .5), ("D5", .5), ("F5", .5), ("A5", 2.5, 1.05),
         ("G5", 1), ("A5", .5), ("Bb5", 2.5, 1.12),
         ("A5", 1.5, 1.05), ("G5", .5), ("E5", 2),
         ("F5", 1), ("E5", .5), ("D5", .5), ("C5", 2),
         (None, .5), ("Bb4", .5), ("D5", .5), ("F5", .5), ("A5", 2, 1.05),
         ("G5", 1.5), ("E5", .5), ("Bb4", 2),
         ("A4", 1), ("C5", 1), ("E5", 2),
         ("C#5", 2), ("E5", 1), ("G5", 1)]
LEAD_D = [("A5", 3, .9), ("G5", 1, .85), ("F5", 2, .85), ("D5", 2, .8),
         ("E5", 3, .82), ("D5", 1, .78), ("Bb4", 4, .75),
         ("A4", 2, .72), ("G4", 1, .7), ("F4", 1, .68), ("E4", 2, .66), (None, 2),
         (None, 1), ("E4", 1, .62), ("G4", 1, .64), ("Bb4", 1, .66),
         ("D5", 3, .66), (None, 1)]

# bells: a few notes with silence around them
BELLS_A = [(None, 2), ("A5", 1), ("F5", 1), ("E5", 3), (None, 1),
           (None, 2), ("D5", 1), ("F5", 1), ("A5", 2), (None, 2),
           (None, 1), ("Bb5", 1), ("A5", 1), ("F5", 1), ("D5", 4),
           (None, 2), ("E5", 1), ("D5", 1), ("C#5", 2), (None, 2)]
BELLS_D = [(None, 4), (None, 2), ("D6", 2), (None, 4), (None, 2), ("E5", 2),
           (None, 4), (None, 2), ("A5", 2), (None, 4), (None, 1), ("E5", 1), ("D5", 2)]


def chord_bars(section: str):
    # (bar offset inside the section, chord, bars)
    bar = 0
    for name, bars in CHORDS[section]:
        yield bar, name, bars
        bar += bars


def chords(out: list[Note], ch: int, start: float, section: str, vel: float, transpose: int = 0) -> None:
    # held chords, one note-on per chord change; the synths swell and sustain by themselves
    for bar, name, bars in chord_bars(section):
        add_chord(out, ch, start + bar * BAR, bars * BAR - 0.05, V[name], vel, transpose=transpose)


def bass(out: list[Note], start: float, section: str, vel: float, pulse: bool = False) -> None:
    # Creeper Drone sounds an octave under the written key: +12 keeps the roots in the D2 range
    for bar, name, bars in chord_bars(section):
        r = n(ROOT[name]) + 12
        t = start + bar * BAR
        if pulse:
            for k in range(int(bars * BAR * 2)):
                out.append(Note(BASS, t + k * 0.5, 0.42, r, vel * (1.0 if k % 2 == 0 else 0.78)))
        else:
            out.append(Note(BASS, t, bars * BAR - 0.05, r, vel))


def bell_arp(out: list[Note], start: float, section: str, vel: float) -> None:
    # slow eighth-note arpeggio over the chord, an octave up; the delay fills the gaps
    order = (0, 2, 1, 3, 2, 1, 3, 2)
    for bar, name, bars in chord_bars(section):
        notes = [n(p) + 12 for p in V[name]]
        for k in range(int(bars * BAR * 2)):
            out.append(Note(BELL, start + bar * BAR + k * 0.5, 0.45, notes[order[k % 8]], vel * (1.0 if k % 4 == 0 else 0.8)))


def air(out: list[Note], start: float, events, vel: float) -> None:
    add_melody(out, AIR, start, events, base_vel=vel, legato=1.0)


def build_bgm_nocturna() -> SongSpec:
    # levels set from solo renders of each channel (section C as reference): lead about -18 dB RMS, brass -21,
    # bass -23, bright pad -24, bells -26, air -32; channel volume is about squared in dB
    channels = [
        ChannelSpec("Still Night", "flex", "Still Night", 1, volume=0.40, color=(90, 90, 160), gm_program=89),
        ChannelSpec("Haunting Hour", "flex", "Haunting Hour", 2, volume=0.45, pan=-0.12, color=(230, 150, 80), gm_program=62),
        ChannelSpec("Underworld Sky", "flex", "Underworld Sky", 3, volume=0.34, pan=0.12, color=(120, 90, 200), gm_program=91),
        ChannelSpec("Creeper Drone", "flex", "Creeper Drone", 4, volume=0.43, color=(60, 100, 200), gm_program=38),
        ChannelSpec("Purple Lullaby", "flex", "Purple Lullaby", 5, volume=0.70, pan=0.22, color=(95, 225, 230), gm_program=14),
        ChannelSpec("Isolated Feeling", "flex", "Isolated Feeling", 6, volume=0.87, pan=-0.2, color=(150, 200, 230), gm_program=95),
        ChannelSpec("Theremax Hand", "flex", "Theremax Hand", 7, volume=0.36, color=(250, 185, 65), gm_program=81),
    ]
    mixer = [
        # transparent master limiter: lets the loop reach the game level without clipping the attacks
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Pad", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(2, "Brass", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(3, "Sky", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(4, "Bass"),
        MixerFxSpec(5, "Bell", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(6, "Air", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(7, "Lead", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Cathedral.fst"]),
    ]

    a: list[Note] = []
    chords(a, PAD, 0, "A", 0.62)
    add_melody(a, BELL, 0, BELLS_A, base_vel=0.5, legato=1.0)
    air(a, 0, [("A5", 8), (None, 8), ("D6", 8), (None, 8)], 0.45)

    b: list[Note] = []
    chords(b, PAD, 0, "B", 0.5)
    chords(b, BRASS, 0, "B", 0.6)
    bass(b, 0, "B", 0.6)
    bell_arp(b, 0, "B", 0.36)
    add_melody(b, LEAD, 0, LEAD_B, base_vel=0.74, legato=0.98, transpose=-12)

    c: list[Note] = []
    chords(c, BRASS, 0, "C", 0.72)
    chords(c, SKY, 0, "C", 0.6, transpose=-12)  # Underworld Sky sounds an octave up
    bass(c, 0, "C", 0.66, pulse=True)
    bell_arp(c, 0, "C", 0.42)
    add_melody(c, LEAD, 0, LEAD_C, base_vel=0.8, legato=0.98)  # the lead goes up an octave for the release

    d: list[Note] = []
    chords(d, PAD, 0, "D", 0.58)
    chords(d, BRASS, 0, "D", 0.42)
    bass(d, 0, "D", 0.5)
    add_melody(d, LEAD, 0, LEAD_D, base_vel=0.72, legato=0.98, transpose=-12)
    add_melody(d, BELL, 0, BELLS_D, base_vel=0.42, legato=1.0)
    air(d, 0, [(None, 8), ("A5", 8), (None, 16)], 0.4)

    patterns = [
        PatternSpec(1, "A soledad", 8, a, (90, 90, 140)),
        PatternSpec(2, "B anhelo", 8, b, (120, 100, 170)),
        PatternSpec(3, "C desahogo", 8, c, (200, 140, 90)),
        PatternSpec(4, "D resignacion", 8, d, (80, 110, 150)),
    ]
    clips = [ClipSpec(i + 1, i * 8, 8, 1) for i in range(4)]
    return SongSpec("Night City (synth ballad)", BPM, channels, patterns, clips, mixer, loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    res = render_song_pipeline(build_bgm_nocturna(), "bgm_nocturna", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
