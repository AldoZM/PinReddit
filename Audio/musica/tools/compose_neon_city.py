"""Neon City (bgm_ciberciudad), second version: warm synthwave with a dark half-time chorus, 100 BPM, B minor,
32 bars (76.8 s).

References Aldo gave (2026-12-07), for style only, no melody taken from them: HOME "Resonance" (warm synthwave,
bright arpeggios, soft pads, steady drum machine), Rosa Walton "I Really Want to Stay at Your House" (dreamy,
bittersweet synth-pop melody) and VOJ & Narvent "Memory Reboot" (heavy low end, half-time beat, chopped voices
with big reverbs). Progression Gmaj7 - A - F#m7 - Bm, one chord per bar. One 8-bar section each:
  A  entrada  arpeggio, warm pad and chopped voices with echo; kick only
  B  verso    full drum machine, octave bass, the main melody on a voice-like synth
  C  coro     an 808 drops in, the beat goes half time with a big reverb snare, the melody goes up and a
              fifths saw doubles it an octave higher
  D  puente   no kick: arpeggio, chopped voices and bells; the last bar builds back into A
Instruments with license only: FLEX presets saved in flex_bank_neon.flp and FL factory drum samples.

Usage: python compose_neon_city.py          (renders the loop, writes masters_wav/bgm_ciberciudad.wav)
       python compose_neon_city.py --web    (also encodes the game files)
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from flp_studio_engine import ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec, render_song_pipeline
from music_helpers import add_chord, add_melody, add_steps, n

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"
REVERB = r"Plugin presets\Effects\Fruity Reeverb 2"
DELAY = r"Plugin presets\Effects\Fruity Delay 3"
DRUMS = r"Packs\Drums"

BPM = 100
BAR = 4.0
# channel indexes
KICK, SNARE, CLAP, HAT, OPEN, CRASH, BASS, SUB, PAD, ARP, VOICE, CHOP, SAW, BELL, ATMOS = range(15)
# FLEX basses sound two octaves under the written key
BASS_UP = 24

V = {
    "Gmaj7": ["G3", "B3", "D4", "F#4"],
    "A": ["A3", "B3", "C#4", "E4"],
    "F#m7": ["F#3", "A3", "C#4", "E4"],
    "Bm": ["B3", "C#4", "D4", "F#4"],
    "Em9": ["E3", "G3", "B3", "D4"],
    "D/F#": ["F#3", "A3", "D4", "E4"],
    "Asus4": ["A3", "D4", "E4", "A4"],
}
ROOT = {"Gmaj7": "G1", "A": "A1", "F#m7": "F#1", "Bm": "B1", "Em9": "E1", "D/F#": "F#1", "Asus4": "A1"}
MAIN = ["Gmaj7", "A", "F#m7", "Bm"] * 2
BRIDGE = ["Em9", "Gmaj7", "D/F#", "Asus4", "Em9", "Gmaj7", "D/F#", "Asus4"]

# main melody (pitch, beats[, velocity scale]), one line per bar
VERSE = [(None, 1), ("F#4", .5), ("G4", .5), ("A4", 1.5), ("B4", .5),
         ("C#5", 1.5), ("B4", .5), ("A4", 2),
         (None, .5), ("E4", .5), ("F#4", .5), ("A4", .5), ("C#5", 1), ("B4", 1),
         ("B4", 3), (None, 1),
         (None, 1), ("F#4", .5), ("G4", .5), ("A4", 1), ("D5", 1),
         ("C#5", 1), ("E5", 1), ("C#5", 1), ("A4", 1),
         ("A4", 1.5), ("F#4", .5), ("E4", 1), ("C#4", 1),
         ("D4", 2), ("F#4", 1), ("A4", 1)]
CHORUS = [("D5", 1.5), ("C#5", .5), ("B4", 1), ("A4", 1),
          ("C#5", 2), ("E5", 2),
          ("F#5", 1.5, 1.05), ("E5", .5), ("C#5", 1), ("A4", 1),
          ("B4", 3), ("A4", .5), ("B4", .5),
          ("D5", 1.5), ("C#5", .5), ("B4", 1), ("D5", 1),
          ("E5", 2), ("F#5", 1, 1.05), ("E5", 1),
          ("A5", 1.5, 1.1), ("F#5", .5), ("E5", 1), ("C#5", 1),
          ("D5", 1), ("C#5", 1), ("B4", 2)]
# bridge bells
BELLS = [(None, 2), ("B5", 1), ("F#5", 1), (None, 2), ("D6", 2),
         (None, 2), ("C#6", 1), ("A5", 1), (None, 4),
         (None, 2), ("B5", 1), ("F#5", 1), (None, 2), ("E6", 2),
         (None, 2), ("D6", 1), ("C#6", 1), (None, 4)]


def pads(out: list[Note], ch: int, start: float, chords: list[str], vel: float, transpose: int = 0) -> None:
    for i, name in enumerate(chords):
        add_chord(out, ch, start + i * BAR, BAR - 0.05, V[name], vel, transpose=transpose)


def arp(out: list[Note], start: float, chords: list[str], vel: float) -> None:
    # sixteenth-note arpeggio an octave over the pad
    order = (0, 1, 2, 3, 2, 1, 3, 1)
    for i, name in enumerate(chords):
        notes = [n(p) + 12 for p in V[name]]
        for k in range(16):
            v = vel * (1.0 if k % 4 == 0 else 0.72 if k % 2 else 0.84)
            out.append(Note(ARP, start + i * BAR + k * 0.25, 0.2, notes[order[k % 8]], v))


def chops(out: list[Note], start: float, chords: list[str], vel: float) -> None:
    # short voice stabs on the offbeats, top notes of the chord; the delay answers them
    for i, name in enumerate(chords):
        top = [n(p) + 12 for p in V[name]]
        t = start + i * BAR
        out.append(Note(CHOP, t + 1.5, 0.3, top[3], vel))
        out.append(Note(CHOP, t + 2.75, 0.2, top[2], vel * 0.8))
        if i % 2 == 1:
            out.append(Note(CHOP, t + 3.5, 0.3, top[1], vel * 0.85))


def bass_octaves(out: list[Note], start: float, chords: list[str], vel: float) -> None:
    # eighth notes jumping root - octave, the synthwave drive of the verse
    for i, name in enumerate(chords):
        r = n(ROOT[name]) + BASS_UP
        for k in range(8):
            out.append(Note(BASS, start + i * BAR + k * 0.5, 0.4, r + (12 if k % 2 else 0), vel * (1.0 if k % 2 == 0 else 0.8)))


def sub808(out: list[Note], start: float, chords: list[str], vel: float) -> None:
    # held 808 root per bar, a second hit on the and of 2 like the half-time kick
    for i, name in enumerate(chords):
        r = n(ROOT[name]) + BASS_UP
        t = start + i * BAR
        out.append(Note(SUB, t, 1.4, r, vel))
        out.append(Note(SUB, t + 1.5, 2.4, r, vel * 0.85))


def build_bgm_ciberciudad() -> SongSpec:
    # levels set from solo renders of each channel (chorus as reference): voice and 808 about -18 dB RMS,
    # kick -17, snare -19, bass -21, arp -24, pad -26, saw -25, chops and bells -27, hats -30; channel
    # volume is about squared in dB
    channels = [
        ChannelSpec("Linn Kick", "sampler", rf"{DRUMS}\Kicks\Linn Kick.wav", 1, volume=0.71, color=(235, 65, 130), is_drum=True, drum_midi_note=36),
        ChannelSpec("Linn Snare", "sampler", rf"{DRUMS}\Snares\Linn Snare.wav", 2, volume=0.70, color=(250, 110, 165), is_drum=True, drum_midi_note=38),
        ChannelSpec("909 Clap", "sampler", rf"{DRUMS}\Percussion\909 Clap.wav", 2, volume=0.80, pan=0.05, color=(255, 150, 190), is_drum=True, drum_midi_note=39),
        ChannelSpec("Linn CH", "sampler", rf"{DRUMS}\Hats\Linn CH.wav", 3, volume=0.69, pan=-0.2, color=(95, 225, 245), is_drum=True, drum_midi_note=42),
        ChannelSpec("Linn OH", "sampler", rf"{DRUMS}\Hats\Linn OH.wav", 3, volume=0.63, pan=0.2, color=(135, 240, 255), is_drum=True, drum_midi_note=46),
        ChannelSpec("Linn Crash", "sampler", rf"{DRUMS}\Cymbals\Linn Crash.wav", 4, volume=0.40, pan=-0.2, color=(250, 240, 170), is_drum=True, drum_midi_note=49),
        ChannelSpec("Octave Bass", "flex", "BAS Hugando", 5, volume=0.50, color=(150, 50, 240), gm_program=39),
        ChannelSpec("808", "flex", "808 Clean", 6, volume=0.41, color=(110, 40, 200), gm_program=38),
        ChannelSpec("Warm Pad", "flex", "PAD Wrispi", 7, volume=0.60, color=(220, 80, 210), gm_program=90),
        ChannelSpec("Arp", "flex", "Laser Harp", 8, volume=0.55, pan=-0.25, color=(55, 215, 245), gm_program=81),
        ChannelSpec("Voice", "flex", "Synth Voice", 9, volume=0.28, pan=0.05, color=(255, 215, 65), gm_program=55),
        ChannelSpec("Chops", "flex", "Space Voice", 10, volume=0.48, pan=0.25, color=(255, 180, 120), gm_program=92),
        ChannelSpec("Fifths Saw", "flex", "5th Saw Wave", 11, volume=0.68, pan=-0.1, color=(255, 130, 75), gm_program=87),
        ChannelSpec("Bells", "flex", "PLK Hermia", 12, volume=0.71, pan=0.2, color=(170, 240, 255), gm_program=14),
        ChannelSpec("Atmos", "flex", "PAD Blicloud", 13, volume=0.63, color=(120, 110, 230), gm_program=95),
    ]
    mixer = [
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(3, "Hats"),
        MixerFxSpec(4, "Crash"),
        MixerFxSpec(5, "Bass"),
        MixerFxSpec(6, "808"),
        MixerFxSpec(7, "Pad", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(8, "Arp", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(9, "Voice", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(10, "Chops", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(11, "Saw", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(12, "Bells", fx_presets=[rf"{DELAY}\Ping pong.fst", rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(13, "Atmos", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
    ]

    a: list[Note] = []  # entrada
    pads(a, PAD, 0, MAIN, 0.55)
    arp(a, 0, MAIN, 0.42)
    chops(a, 0, MAIN, 0.5)
    for bar in range(8):
        add_steps(a, KICK, bar * BAR, "X... .... X... ....", base_vel=0.7)

    b: list[Note] = []  # verso
    pads(b, PAD, 0, MAIN, 0.5)
    arp(b, 0, MAIN, 0.5)
    bass_octaves(b, 0, MAIN, 0.7)
    add_melody(b, VOICE, 0, VERSE, base_vel=0.78, legato=0.95)
    for bar in range(8):
        t = bar * BAR
        add_steps(b, KICK, t, "X... ..x. X... ....", base_vel=0.9)
        add_steps(b, SNARE, t, ".... X... .... X...", base_vel=0.85)
        add_steps(b, HAT, t, "x.x. x.x. x.x. x.x.", base_vel=0.6)
        if bar % 4 == 3:
            add_steps(b, OPEN, t, ".... .... .... ..x.", base_vel=0.6)
    add_steps(b, SNARE, 7 * BAR, ".... X... .... X.xx", base_vel=0.85)  # fill into the chorus

    c: list[Note] = []  # coro, half time
    pads(c, PAD, 0, MAIN, 0.55)
    pads(c, ATMOS, 0, MAIN, 0.45, transpose=-12)
    arp(c, 0, MAIN, 0.55)
    sub808(c, 0, MAIN, 0.85)
    add_melody(c, VOICE, 0, CHORUS, base_vel=0.85, legato=0.97)
    add_melody(c, SAW, 0, CHORUS, base_vel=0.5, legato=0.97, transpose=-12)  # 5th Saw Wave sounds an octave up
    for bar in range(8):
        t = bar * BAR
        add_steps(c, KICK, t, "X... ..X. .... ....", base_vel=1.0)
        add_steps(c, SNARE, t, ".... .... X... ....", base_vel=1.0)
        add_steps(c, CLAP, t, ".... .... X... ....", base_vel=0.8)
        add_steps(c, HAT, t, "x.xo x.xo x.xo x.xo", base_vel=0.55)
    add_steps(c, CRASH, 0, "X... .... .... ....", base_vel=0.9)
    add_steps(c, CRASH, 4 * BAR, "x... .... .... ....", base_vel=0.75)

    d: list[Note] = []  # puente
    pads(d, PAD, 0, BRIDGE, 0.5)
    pads(d, ATMOS, 0, BRIDGE, 0.4, transpose=-12)
    arp(d, 0, BRIDGE, 0.4)
    chops(d, 0, BRIDGE, 0.55)
    add_melody(d, BELL, 0, BELLS, base_vel=0.55, legato=1.0, transpose=-12)  # PLK Hermia sounds an octave up
    for i, name in enumerate(BRIDGE):
        d.append(Note(BASS, i * BAR, BAR - 0.1, n(ROOT[name]) + BASS_UP, 0.55))
    for bar in range(4, 8):
        add_steps(d, HAT, bar * BAR, "..x. ..x. ..x. ..x.", base_vel=0.45)
    # last bar: kick on every beat and a snare roll that grows into the loop start
    add_steps(d, KICK, 7 * BAR, "X... X... X... X...", base_vel=0.75)
    for k in range(8):
        d.append(Note(SNARE, 7 * BAR + 2 + k * 0.25, 0.2, 60, 0.3 + k * 0.07))

    patterns = [
        PatternSpec(1, "A entrada", 8, a, (60, 200, 240)),
        PatternSpec(2, "B verso", 8, b, (220, 80, 210)),
        PatternSpec(3, "C coro", 8, c, (255, 130, 75)),
        PatternSpec(4, "D puente", 8, d, (110, 90, 200)),
    ]
    clips = [ClipSpec(i + 1, i * 8, 8, 1) for i in range(4)]
    return SongSpec("Neon City (warm synthwave)", BPM, channels, patterns, clips, mixer, loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    res = render_song_pipeline(build_bgm_ciberciudad(), "bgm_ciberciudad", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
