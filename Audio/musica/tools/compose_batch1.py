"""Batch 1 Composer: Main Theme (PinDungeon Daily) + Crypt Table (bgm_gemini).
Builds native FL Studio 2025 .flp projects, exports .mid, renders seamless loops via FL64.exe.
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from flp_studio_engine import (
    ChannelSpec,
    ClipSpec,
    MixerFxSpec,
    Note,
    PatternSpec,
    SongSpec,
    render_song_pipeline,
)
from music_helpers import add_arp, add_chord, add_melody, add_steps, n

AUDIO_ROOT = TOOLS_DIR.parent  # PinReddit/Audio/musica
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"


# ===========================================================================
# 1. MAIN THEME — PinDungeon Daily (122 BPM, D Minor / Dorian, 24 bars = 47.2s)
# ===========================================================================

def build_main_theme() -> SongSpec:
    # Calibrated from FL Studio 2025 preset audition:
    # 0: Kick, 1: Snare, 2: Clap, 3: CHat, 4: OHat, 5: Crash
    # 6: Sytrus Digi Bass (-8.5 dB, x0.50 -> write MIDI 48-62 for D2-D3!)
    # 7: Sytrus Harpsichord (-22.9 dB, x1.00)
    # 8: Sytrus Bassline Sq (-24.0 dB, x0.50 -> transpose +12 for crisp arcade lead!)
    # 9: Sytrus Classic Bell (-20.0 dB, x2.00 -> write octave 4 for sparkling octave 5!)
    # 10: Sytrus Pad Bright (-22.6 dB, x1.00)
    channels = [
        ChannelSpec("Kick 909", "sampler", r"Packs\Drums\Kicks\909 Kick.wav", 1, volume=0.78, color=(220, 75, 75), is_drum=True, drum_midi_note=36),
        ChannelSpec("Snare Chromo", "sampler", r"Packs\Drums\Snares\Chromo Snare.wav", 2, volume=0.76, color=(235, 130, 60), is_drum=True, drum_midi_note=38),
        ChannelSpec("Clap 909", "sampler", r"Packs\Drums\Percussion\909 Clap.wav", 2, volume=0.58, pan=0.06, color=(240, 165, 70), is_drum=True, drum_midi_note=39),
        ChannelSpec("Hat Closed", "sampler", r"Packs\Drums\Hats\909 CH 1.wav", 3, volume=0.66, pan=-0.22, color=(210, 200, 90), is_drum=True, drum_midi_note=42),
        ChannelSpec("Hat Open", "sampler", r"Packs\Drums\Hats\909 OH.wav", 3, volume=0.46, pan=0.24, color=(235, 220, 110), is_drum=True, drum_midi_note=46),
        ChannelSpec("Crash 909", "sampler", r"Packs\Drums\Cymbals\909 Crash.wav", 3, volume=0.42, pan=-0.18, color=(245, 235, 150), is_drum=True, drum_midi_note=49),
        ChannelSpec("Dungeon Bass", "fst", r"Plugin presets\Generators\Sytrus\Bass\Digi.fst", 4, volume=0.42, color=(120, 80, 220), gm_program=38),
        ChannelSpec("Harpsichord", "fst", r"Plugin presets\Generators\Sytrus\Plucked\Harpsichord.fst", 5, volume=0.68, pan=-0.24, color=(190, 130, 240), gm_program=6),
        ChannelSpec("Arcade Lead", "fst", r"Plugin presets\Generators\Sytrus\Short synth\Bassline square.fst", 6, volume=0.82, pan=0.04, color=(65, 210, 235), gm_program=80),
        ChannelSpec("Arcade Bells", "fst", r"Plugin presets\Generators\Sytrus\Bell\Classic.fst", 7, volume=0.52, pan=0.26, color=(250, 210, 80), gm_program=11),
        ChannelSpec("Dungeon Pad", "fst", r"Plugin presets\Generators\Sytrus\Pad\Bright.fst", 8, volume=0.48, pan=-0.08, color=(80, 175, 150), gm_program=89),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare+Clap", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Hats"),
        MixerFxSpec(4, "Bass"),
        MixerFxSpec(5, "Harpsichord", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(6, "Lead", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(7, "Bells", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(8, "Pad", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
    ]

    # --- Pattern 1: Drums Groove A (4 bars) ---
    d_a: list[Note] = []
    for bar in range(4):
        b = bar * 4.0
        add_steps(d_a, 0, b, "X... ..x. ..X. ...." if bar % 2 == 0 else "X... ..x. .x.. ..o.", base_vel=0.90)
        add_steps(d_a, 1, b, ".... X... .... X..o" if bar < 3 else ".... X... ..x. X.x.", base_vel=0.84)
        add_steps(d_a, 3, b, "x.o. x.o. x.o. x.o.", base_vel=0.68)
        if bar in (1, 3):
            add_steps(d_a, 4, b, ".... .... .... ..x.", base_vel=0.62)
    pat_drums_a = PatternSpec(1, "Drums A", 4, d_a, (220, 90, 90))

    # --- Pattern 2: Drums Groove B (4 bars, fuller with clap + turnaround fill on bar 4) ---
    d_b: list[Note] = []
    d_b.append(Note(5, 0.0, 1.5, 60, 0.72))  # Crash on entry
    for bar in range(4):
        b = bar * 4.0
        add_steps(d_b, 0, b, "X..o ..x. X... .o.." if bar < 3 else "X... ..x. X.x. ....", base_vel=0.92)
        add_steps(d_b, 1, b, ".... X..o .... X..o" if bar < 3 else ".... X... ..x. XxXx", base_vel=0.88)
        add_steps(d_b, 2, b, ".... x... .... x..." if bar < 3 else ".... x... .... X...", base_vel=0.72)
        add_steps(d_b, 3, b, "x.x. x.o. x.x. x.o." if bar < 3 else "x.x. x.o. .... ....", base_vel=0.70)
        if bar < 3:
            add_steps(d_b, 4, b, ".... ..o. .... ..x.", base_vel=0.64)
    pat_drums_b = PatternSpec(2, "Drums B + Fill", 4, d_b, (235, 115, 70))

    # --- Pattern 3: Section A — Main Dungeon Arcade Hook (8 bars) ---
    # Progression: Dm7 (2) | BbMaj7 (2) | Gm7 (1) A7 (1) | Dm7 (1) A7 (1)
    sec_a: list[Note] = []
    # Bass (Sytrus Digi is -1 oct, so D3=50 sounds D2=73.4Hz!)
    bass_a = [
        # Bar 1-2: Dm
        ("D3", 0.75, 0.95), ("D3", 0.25, 0.75), ("F3", 0.5, 0.85), ("A3", 0.5, 0.90),
        ("D4", 0.5, 0.85), ("C4", 0.5, 0.80), ("A3", 0.5, 0.85), ("F3", 0.5, 0.80),
        ("D3", 0.75, 0.95), ("D3", 0.25, 0.75), ("A3", 0.5, 0.85), ("G3", 0.5, 0.80),
        ("F3", 0.5, 0.85), ("E3", 0.5, 0.80), ("D3", 0.5, 0.85), ("C3", 0.5, 0.82),
        # Bar 3-4: Bb
        ("Bb2", 0.75, 0.95), ("Bb2", 0.25, 0.75), ("D3", 0.5, 0.85), ("F3", 0.5, 0.90),
        ("Bb3", 0.5, 0.85), ("A3", 0.5, 0.80), ("F3", 0.5, 0.85), ("D3", 0.5, 0.80),
        ("Bb2", 0.75, 0.95), ("Bb2", 0.25, 0.75), ("F3", 0.5, 0.85), ("G3", 0.5, 0.85),
        ("A3", 0.5, 0.85), ("G3", 0.5, 0.80), ("F3", 0.5, 0.82), ("A3", 0.5, 0.85),
        # Bar 5: Gm7
        ("G2", 0.75, 0.95), ("G2", 0.25, 0.75), ("Bb2", 0.5, 0.85), ("D3", 0.5, 0.88),
        ("G3", 0.5, 0.85), ("F3", 0.5, 0.80), ("D3", 0.5, 0.82), ("Bb2", 0.5, 0.80),
        # Bar 6: A7
        ("A2", 0.75, 0.95), ("A2", 0.25, 0.75), ("C#3", 0.5, 0.88), ("E3", 0.5, 0.90),
        ("G3", 0.5, 0.88), ("E3", 0.5, 0.82), ("C#3", 0.5, 0.85), ("E3", 0.5, 0.85),
        # Bar 7: Dm
        ("D3", 0.75, 0.95), ("D3", 0.25, 0.75), ("F3", 0.5, 0.85), ("A3", 0.5, 0.90),
        ("D4", 0.5, 0.88), ("A3", 0.5, 0.82), ("F3", 0.5, 0.82), ("D3", 0.5, 0.80),
        # Bar 8: A7 turnaround
        ("A2", 0.5, 0.92), ("A2", 0.5, 0.80), ("C#3", 0.5, 0.88), ("E3", 0.5, 0.90),
        ("G3", 0.5, 0.92), ("F3", 0.5, 0.88), ("E3", 0.5, 0.90), ("C#3", 0.5, 0.92),
    ]
    add_melody(sec_a, 6, 0.0, bass_a, base_vel=0.86, legato=0.78)

    # Harpsichord bouncy dungeon arps/comps
    chords_a = [
        (0.0, 8.0, ["D4", "F4", "A4", "C5"]),
        (8.0, 8.0, ["Bb3", "D4", "F4", "A4"]),
        (16.0, 4.0, ["G3", "Bb3", "D4", "F4"]),
        (20.0, 4.0, ["A3", "C#4", "E4", "G4"]),
        (24.0, 4.0, ["D4", "F4", "A4", "C5"]),
        (28.0, 4.0, ["A3", "C#4", "E4", "G4"]),
    ]
    for st, dur, ch_notes in chords_a:
        add_arp(sec_a, 7, st, dur, ch_notes, step=0.5, pattern=[0, 2, 1, 3, 2, 3, 1, 2], vel=0.66, gate=0.62, pan=-0.24)

    # Main Catchy Arcade Hook (Lead ch=8, transpose +12 because Bassline Square is -1 oct!)
    lead_a = [
        # Bar 1-2 (Dm): iconic bouncy motif
        ("D5", 0.5, 0.95), ("F5", 0.5, 0.88), ("A5", 0.75, 1.0), ("G5", 0.25, 0.85),
        ("F5", 0.5, 0.90), ("E5", 0.5, 0.85), ("D5", 0.75, 0.92), (None, 0.25),
        ("A4", 0.5, 0.85), ("C5", 0.5, 0.88), ("D5", 0.75, 0.95), ("F5", 0.25, 0.88),
        ("E5", 1.0, 0.92), (None, 1.0),
        # Bar 3-4 (Bb): playful answer higher
        ("Bb4", 0.5, 0.92), ("D5", 0.5, 0.88), ("F5", 0.75, 0.98), ("E5", 0.25, 0.85),
        ("D5", 0.5, 0.90), ("C5", 0.5, 0.85), ("A4", 1.0, 0.90),
        ("D5", 0.5, 0.88), ("F5", 0.5, 0.92), ("A5", 0.75, 1.0), ("G5", 0.25, 0.90),
        ("F5", 1.25, 0.95), (None, 0.75),
        # Bar 5-6 (Gm7 -> A7): tension climb
        ("G5", 0.5, 0.95), ("F5", 0.5, 0.88), ("D5", 0.5, 0.90), ("Bb4", 0.5, 0.85),
        ("D5", 0.5, 0.90), ("G5", 0.5, 0.94), ("F5", 0.5, 0.90), ("D5", 0.5, 0.85),
        ("E5", 0.75, 0.96), ("C#5", 0.25, 0.88), ("A4", 0.5, 0.86), ("C#5", 0.5, 0.90),
        ("E5", 0.5, 0.94), ("G5", 0.5, 0.96), ("F5", 0.5, 0.92), ("E5", 0.5, 0.90),
        # Bar 7-8 (Dm -> A7): punchy cadence
        ("D5", 0.75, 1.0), ("A4", 0.25, 0.82), ("F5", 0.75, 0.96), ("D5", 0.25, 0.85),
        ("A5", 1.5, 1.0), (None, 0.5),
        ("G5", 0.5, 0.92), ("F5", 0.5, 0.90), ("E5", 0.5, 0.92), ("C#5", 0.5, 0.94),
        ("A4", 0.5, 0.88), ("C#5", 0.5, 0.90), ("E5", 1.0, 0.96),
    ]
    add_melody(sec_a, 8, 0.0, lead_a, base_vel=0.84, legato=0.82, transpose=12)

    # Bell sparkles answering rests (Classic Bell is x2.00, so write octave 4 -> sounds octave 5!)
    bell_a = [
        (None, 3.0), ("A4", 0.25, 0.75), ("C5", 0.25, 0.80), ("D5", 0.5, 0.85),
        (None, 2.5), ("F4", 0.25, 0.75), ("G4", 0.25, 0.80), ("A4", 0.5, 0.85), (None, 0.5),
        (None, 7.0), ("D5", 0.25, 0.80), ("C5", 0.25, 0.78), ("A4", 0.5, 0.82),
        (None, 12.0), ("F4", 0.5, 0.78), ("A4", 0.5, 0.82), ("D5", 0.5, 0.88), ("E5", 0.5, 0.86),
        (None, 2.0),
    ]
    add_melody(sec_a, 9, 0.0, bell_a, base_vel=0.72, legato=0.85, pan=0.26)
    pat_sec_a = PatternSpec(3, "Sec A - Main Hook", 8, sec_a, (70, 195, 225))

    # --- Pattern 4: Section A' — Developed Hook + Warm Pad + Bell Counter-Harmony (8 bars) ---
    sec_a2: list[Note] = list(sec_a)  # keep bass, harpsichord, lead backbone
    # Add lush dungeon pad chords underneath
    for st, dur, ch_notes in chords_a:
        add_chord(sec_a2, 10, st, dur - 0.15, ch_notes[:3], vel=0.52, pan=-0.08)
    # Add sparkling 16th-note harpsichord ornament on bars 7-8
    add_arp(sec_a2, 7, 24.0, 4.0, ["D4", "F4", "A4", "D5"], step=0.25, pattern=[0, 1, 2, 3, 2, 1, 2, 3], vel=0.58, gate=0.65, pan=-0.24)
    add_arp(sec_a2, 7, 28.0, 4.0, ["A3", "C#4", "E4", "G4", "A4"], step=0.25, pattern=[0, 1, 2, 3, 4, 3, 2, 1], vel=0.64, gate=0.65, pan=-0.24)
    # Extra sparkling bell harmony on bars 1-4
    bell_a2 = [
        ("F4", 0.5, 0.72), ("A4", 0.5, 0.76), ("C5", 0.75, 0.82), ("Bb4", 0.25, 0.72),
        ("A4", 0.5, 0.76), ("G4", 0.5, 0.74), ("F4", 1.0, 0.76),
        (None, 4.0),
        ("D4", 0.5, 0.72), ("F4", 0.5, 0.76), ("A4", 0.75, 0.82), ("G4", 0.25, 0.74),
        ("F4", 0.5, 0.76), ("E4", 0.5, 0.74), ("D4", 1.0, 0.78),
    ]
    add_melody(sec_a2, 9, 0.0, bell_a2, base_vel=0.68, legato=0.80, pan=0.26)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Full Hook", 8, sec_a2, (95, 220, 185))

    # --- Pattern 5: Section B — Heroic Arcade Chorus Lift (F -> C -> Bb -> Gm7 -> A7, 8 bars) ---
    sec_b: list[Note] = []
    chords_b = [
        (0.0, 8.0, ["F4", "A4", "C5", "E5"]),
        (8.0, 8.0, ["E4", "G4", "C5", "D5"]),
        (16.0, 8.0, ["D4", "F4", "Bb4", "C5"]),
        (24.0, 4.0, ["G3", "Bb3", "D4", "F4"]),
        (28.0, 4.0, ["A3", "C#4", "E4", "G4"]),
    ]
    for st, dur, ch_notes in chords_b:
        add_chord(sec_b, 10, st, dur - 0.15, ch_notes[:3], vel=0.58, pan=-0.08)
        add_arp(sec_b, 7, st, dur, ch_notes, step=0.25, pattern=[0, 2, 1, 3, 2, 1, 3, 2], vel=0.58, gate=0.60, pan=-0.24)

    bass_b = [
        # F (2 bars)
        ("F3", 0.75, 0.95), ("F3", 0.25, 0.75), ("A3", 0.5, 0.88), ("C4", 0.5, 0.90),
        ("F3", 0.5, 0.85), ("G3", 0.5, 0.85), ("A3", 0.5, 0.88), ("C4", 0.5, 0.88),
        ("F3", 0.75, 0.95), ("F3", 0.25, 0.75), ("C4", 0.5, 0.88), ("A3", 0.5, 0.85),
        ("G3", 0.5, 0.85), ("F3", 0.5, 0.85), ("E3", 0.5, 0.86), ("D3", 0.5, 0.86),
        # C/E (2 bars)
        ("C3", 0.75, 0.95), ("C3", 0.25, 0.75), ("E3", 0.5, 0.88), ("G3", 0.5, 0.90),
        ("C4", 0.5, 0.88), ("B3", 0.5, 0.84), ("G3", 0.5, 0.86), ("E3", 0.5, 0.84),
        ("C3", 0.75, 0.95), ("C3", 0.25, 0.75), ("G3", 0.5, 0.88), ("E3", 0.5, 0.85),
        ("D3", 0.5, 0.85), ("C3", 0.5, 0.85), ("B2", 0.5, 0.85), ("C3", 0.5, 0.85),
        # Bb (2 bars)
        ("Bb2", 0.75, 0.95), ("Bb2", 0.25, 0.75), ("D3", 0.5, 0.88), ("F3", 0.5, 0.90),
        ("Bb3", 0.5, 0.88), ("A3", 0.5, 0.84), ("F3", 0.5, 0.86), ("D3", 0.5, 0.84),
        ("Bb2", 0.75, 0.95), ("D3", 0.25, 0.80), ("F3", 0.5, 0.88), ("Bb3", 0.5, 0.92),
        ("A3", 0.5, 0.88), ("G3", 0.5, 0.86), ("F3", 0.5, 0.86), ("D3", 0.5, 0.84),
        # Gm7 -> A7 (2 bars)
        ("G2", 0.75, 0.95), ("G2", 0.25, 0.78), ("Bb2", 0.5, 0.88), ("D3", 0.5, 0.90),
        ("G3", 0.5, 0.92), ("F3", 0.5, 0.88), ("E3", 0.5, 0.88), ("D3", 0.5, 0.86),
        ("A2", 0.5, 0.95), ("A2", 0.5, 0.85), ("C#3", 0.5, 0.92), ("E3", 0.5, 0.95),
        ("G3", 0.5, 0.96), ("A3", 0.5, 0.98), ("E3", 0.5, 0.92), ("C#3", 0.5, 0.94),
    ]
    add_melody(sec_b, 6, 0.0, bass_b, base_vel=0.88, legato=0.78)

    # Soaring Chorus Melody
    lead_b = [
        # F (2 bars)
        ("A5", 0.75, 1.0), ("G5", 0.25, 0.88), ("F5", 0.5, 0.92), ("C5", 0.5, 0.88),
        ("F5", 0.5, 0.92), ("G5", 0.5, 0.94), ("A5", 1.0, 0.98),
        ("C6", 0.75, 1.0), ("Bb5", 0.25, 0.90), ("A5", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("F5", 1.25, 0.95), (None, 0.75),
        # C (2 bars)
        ("G5", 0.75, 0.98), ("F5", 0.25, 0.88), ("E5", 0.5, 0.92), ("C5", 0.5, 0.86),
        ("E5", 0.5, 0.90), ("F5", 0.5, 0.92), ("G5", 1.0, 0.96),
        ("C6", 0.5, 1.0), ("B5", 0.5, 0.94), ("A5", 0.5, 0.92), ("G5", 0.5, 0.90),
        ("E5", 1.25, 0.94), (None, 0.75),
        # Bb (2 bars)
        ("F5", 0.75, 0.98), ("E5", 0.25, 0.88), ("D5", 0.5, 0.92), ("Bb4", 0.5, 0.86),
        ("D5", 0.5, 0.90), ("F5", 0.5, 0.94), ("Bb5", 1.0, 1.0),
        ("A5", 0.5, 0.96), ("G5", 0.5, 0.92), ("F5", 0.5, 0.90), ("D5", 0.5, 0.88),
        ("F5", 1.25, 0.94), (None, 0.75),
        # Gm7 -> A7 turnaround (2 bars)
        ("G5", 0.5, 0.96), ("A5", 0.5, 0.96), ("Bb5", 0.75, 1.0), ("A5", 0.25, 0.92),
        ("G5", 0.5, 0.92), ("F5", 0.5, 0.90), ("E5", 0.5, 0.90), ("D5", 0.5, 0.88),
        ("E5", 0.5, 0.96), ("G5", 0.5, 0.98), ("A5", 0.5, 1.0), ("G5", 0.5, 0.94),
        ("F5", 0.5, 0.92), ("E5", 0.5, 0.94), ("C#5", 0.5, 0.96), ("A4", 0.5, 0.92),
    ]
    add_melody(sec_b, 8, 0.0, lead_b, base_vel=0.88, legato=0.84, transpose=12)

    # Bell counter-melody soaring in chorus
    bell_b = [
        ("C5", 1.0, 0.80), ("A4", 1.0, 0.76), ("F4", 1.0, 0.76), ("C5", 1.0, 0.82),
        ("F5", 1.0, 0.84), ("E5", 0.5, 0.78), ("C5", 0.5, 0.76), ("A4", 2.0, 0.78),
        ("E5", 1.0, 0.80), ("C5", 1.0, 0.76), ("G4", 1.0, 0.76), ("E5", 1.0, 0.82),
        ("G5", 1.0, 0.84), ("E5", 1.0, 0.78), ("C5", 2.0, 0.78),
        ("D5", 1.0, 0.80), ("Bb4", 1.0, 0.76), ("F4", 1.0, 0.76), ("D5", 1.0, 0.82),
        ("F5", 1.0, 0.84), ("D5", 1.0, 0.78), ("Bb4", 2.0, 0.78),
        ("Bb4", 1.0, 0.82), ("D5", 1.0, 0.84), ("G5", 2.0, 0.86),
        ("E5", 1.0, 0.86), ("C#5", 1.0, 0.84), ("A4", 1.0, 0.84), ("E5", 1.0, 0.90),
    ]
    add_melody(sec_b, 9, 0.0, bell_b, base_vel=0.72, legato=0.88, pan=0.26)
    pat_sec_b = PatternSpec(5, "Sec B - Arcade Chorus", 8, sec_b, (250, 195, 70))

    clips = [
        # Drums across 24 bars (Track 1)
        ClipSpec(1, 0, 4, 1),
        ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1),
        ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1),
        ClipSpec(2, 20, 4, 1),
        # Music sections (Track 2)
        ClipSpec(3, 0, 8, 2),
        ClipSpec(4, 8, 8, 2),
        ClipSpec(5, 16, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Main Theme",
        bpm=122.0,
        channels=channels,
        patterns=[pat_drums_a, pat_drums_b, pat_sec_a, pat_sec_a2, pat_sec_b],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=24,
    )


# ===========================================================================
# 2. CRYPT TABLE (bgm_gemini) — 134 BPM, E Minor / Harmonic Minor, 32 bars (57.3s)
# ===========================================================================

def build_bgm_gemini() -> SongSpec:
    # Gothic Baroque-Metal Pinball (Devil's Crush / Castlevania energy, 100% original!)
    # 0: Rock Kick, 1: Rock Snare, 2: Closed Hat, 3: Cymbal/Ride, 4: Crash
    # 5: Sytrus Cerbera Saw Bass (-16.9 dB, x0.50 -> write MIDI E3..E4 for deep E2..E3!)
    # 6: Sytrus Bach Organ (-13.9 dB, x1.00 -> keep vol ~0.46!)
    # 7: Sytrus Harpsichord (-22.9 dB, x1.00)
    # 8: Sytrus Basic Synth Lead (-17.4 dB, x2.00 -> write octave 3-4 for soaring octave 4-5!)
    # 9: DW Choir Ahh (-26.6 dB, x1.00 -> high vol 0.88!)
    # 10: Sytrus Fat Brass (-18.7 dB, x0.50 -> transpose +12!)
    channels = [
        ChannelSpec("Crypt Kick", "sampler", r"Packs\Drums\Kicks\FPC 1 Kick.wav", 1, volume=0.78, color=(190, 50, 65), is_drum=True, drum_midi_note=36),
        ChannelSpec("Crypt Snare", "sampler", r"Packs\Drums\Snares\Alum Snare 1.wav", 2, volume=0.80, color=(215, 95, 55), is_drum=True, drum_midi_note=38),
        ChannelSpec("Crypt Hat", "sampler", r"Packs\Drums\Hats\AMX CH 1.wav", 3, volume=0.72, pan=-0.20, color=(180, 175, 110), is_drum=True, drum_midi_note=42),
        ChannelSpec("Crypt Ride", "sampler", r"Packs\Drums\Cymbals\Ekit Cymbal 1.wav", 3, volume=0.38, pan=0.24, color=(205, 195, 130), is_drum=True, drum_midi_note=51),
        ChannelSpec("Crypt Crash", "sampler", r"Packs\Drums\Cymbals\909 Crash.wav", 3, volume=0.40, pan=-0.22, color=(230, 210, 140), is_drum=True, drum_midi_note=49),
        ChannelSpec("Crypt Bass", "fst", r"Plugin presets\Generators\Sytrus\Bass\Cerbera saw.fst", 4, volume=0.56, color=(125, 45, 185), gm_program=34),
        ChannelSpec("Cathedral Organ", "fst", r"Plugin presets\Generators\Sytrus\Organ\Bach.fst", 5, volume=0.42, pan=-0.12, color=(170, 70, 210), gm_program=19),
        ChannelSpec("Baroque Harpsi", "fst", r"Plugin presets\Generators\Sytrus\Plucked\Harpsichord.fst", 6, volume=0.68, pan=0.28, color=(215, 145, 240), gm_program=6),
        ChannelSpec("Gothic Lead", "fst", r"Plugin presets\Generators\Sytrus\Short synth\Basic.fst", 7, volume=0.56, pan=0.04, color=(240, 80, 120), gm_program=81),
        ChannelSpec("Crypt Choir", "fst", r"Packs\Instruments\Orchestral\Choir Ahh.fst", 8, volume=0.88, pan=-0.16, color=(100, 130, 220), gm_program=52),
        ChannelSpec("Doom Brass", "fst", r"Plugin presets\Generators\Sytrus\Brass\Fat.fst", 9, volume=0.58, pan=0.14, color=(245, 185, 65), gm_program=62),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Cymbals"),
        MixerFxSpec(4, "Metal Bass"),
        MixerFxSpec(5, "Cathedral Organ", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(6, "Harpsichord", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(7, "Lead", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(8, "Choir", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(9, "Brass", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
    ]

    # --- Drums Patterns ---
    dr1: list[Note] = [Note(4, 0.0, 1.5, 60, 0.75)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr1, 0, b, "X... ..x. X.x. ...." if bar < 3 else "X..x ..x. X.x. .x..", base_vel=0.92)
        add_steps(dr1, 1, b, ".... X... .... X..." if bar < 3 else ".... X... ..x. XxXx", base_vel=0.88)
        add_steps(dr1, 2, b, "x.x. x.x. x.x. x.x." if bar < 3 else "x.x. x.x. .... ....", base_vel=0.72)
    pat_dr1 = PatternSpec(1, "Crypt Drums A", 4, dr1, (200, 60, 75))

    dr2: list[Note] = [Note(4, 0.0, 1.5, 60, 0.80)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr2, 0, b, "X.x. ..x. X.x. .x.." if bar < 3 else "X.x. X.x. X... ....", base_vel=0.94)
        add_steps(dr2, 1, b, ".... X..o .... X..o" if bar < 3 else ".... X... X.x. XxXx", base_vel=0.90)
        add_steps(dr2, 2, b, "x.x. x.x. x.x. x.x." if bar < 3 else "x.x. .... .... ....", base_vel=0.68)
        add_steps(dr2, 3, b, "x... x... x... x..." if bar < 3 else "x... .... .... ....", base_vel=0.58)
    pat_dr2 = PatternSpec(2, "Crypt Drums Driving", 4, dr2, (230, 80, 65))

    def gallop_bass(out: list[Note], start_beat: float, root: str, fifth: str, bars: int = 2) -> None:
        r = n(root)
        f = n(fifth)
        for bar in range(bars):
            b = start_beat + bar * 4.0
            seq = [
                (r, 0.5, 0.96), (r, 0.25, 0.78), (r, 0.25, 0.82),
                (f, 0.5, 0.88), (r, 0.5, 0.86),
                (r, 0.5, 0.94), (r, 0.25, 0.78), (r, 0.25, 0.82),
                (r + 12, 0.5, 0.88), (f, 0.5, 0.86),
            ]
            add_melody(out, 5, b, seq, base_vel=0.88, legato=0.80)

    # --- Pattern 3: Sec A — Gothic Main Theme (Em -> C -> Am -> B7, 8 bars) ---
    sec_a: list[Note] = []
    gallop_bass(sec_a, 0.0, "E3", "B3", 2)
    gallop_bass(sec_a, 8.0, "C3", "G3", 2)
    gallop_bass(sec_a, 16.0, "A2", "E3", 2)
    gallop_bass(sec_a, 24.0, "B2", "F#3", 2)

    # Cathedral Organ dark power chords + baroque movement
    org_a = [
        (0.0, 4.0, ["E3", "B3", "E4", "G4"]),
        (4.0, 4.0, ["E3", "B3", "F#4", "G4"]),
        (8.0, 8.0, ["C3", "G3", "C4", "E4"]),
        (16.0, 8.0, ["A3", "C4", "E4", "A4"]),
        (24.0, 4.0, ["B3", "D#4", "F#4", "B4"]),
        (28.0, 4.0, ["B3", "D#4", "F#4", "A4"]),
    ]
    for st, dur, chn in org_a:
        add_chord(sec_a, 6, st, dur - 0.1, chn, vel=0.72, pan=-0.12)

    # Blazing Baroque Harpsichord 16th-note patterns
    harpsi_a = [
        (0.0, 8.0, ["E4", "G4", "B4", "E5"]),
        (8.0, 8.0, ["C4", "E4", "G4", "C5"]),
        (16.0, 8.0, ["A3", "C4", "E4", "A4"]),
        (24.0, 8.0, ["B3", "D#4", "F#4", "B4"]),
    ]
    for st, dur, chn in harpsi_a:
        add_arp(sec_a, 7, st, dur, chn, step=0.25, pattern=[0, 1, 2, 3, 2, 1, 0, 2], vel=0.66, gate=0.72, pan=0.28)

    # Gothic Lead (Basic Synth is x2.00, so E4 sounds E5 = bright piercing retro synth!)
    lead_a = [
        # Em (2 bars)
        ("E4", 0.5, 0.96), ("G4", 0.5, 0.90), ("B4", 1.0, 1.0),
        ("A4", 0.5, 0.92), ("G4", 0.5, 0.90), ("F#4", 0.5, 0.92), ("G4", 0.5, 0.88),
        ("E4", 1.0, 0.95), ("B3", 0.5, 0.86), ("E4", 0.5, 0.90),
        ("G4", 0.75, 0.96), ("F#4", 0.25, 0.88), ("E4", 0.5, 0.90), (None, 0.5),
        # C (2 bars)
        ("C5", 0.75, 1.0), ("B4", 0.25, 0.90), ("A4", 0.5, 0.92), ("G4", 0.5, 0.90),
        ("E4", 1.0, 0.92), ("G4", 0.5, 0.90), ("C5", 0.5, 0.96),
        ("B4", 0.75, 0.98), ("A4", 0.25, 0.88), ("G4", 0.5, 0.92), ("E4", 0.5, 0.88),
        ("G4", 1.5, 0.94), (None, 0.5),
        # Am (2 bars)
        ("A4", 0.5, 0.96), ("C5", 0.5, 0.94), ("E5", 1.0, 1.0),
        ("D5", 0.5, 0.94), ("C5", 0.5, 0.90), ("B4", 0.5, 0.90), ("A4", 0.5, 0.88),
        ("C5", 0.75, 0.95), ("B4", 0.25, 0.88), ("A4", 0.5, 0.90), ("G4", 0.5, 0.88),
        ("F#4", 1.0, 0.92), ("A4", 1.0, 0.94),
        # B7 (2 bars): dramatic harmonic minor climb
        ("B4", 0.75, 1.0), ("A4", 0.25, 0.90), ("G4", 0.5, 0.92), ("F#4", 0.5, 0.94),
        ("D#4", 1.0, 0.98), ("F#4", 0.5, 0.92), ("A4", 0.5, 0.94),
        ("B4", 0.5, 0.98), ("C5", 0.5, 0.96), ("B4", 0.5, 0.94), ("A4", 0.5, 0.92),
        ("G4", 0.5, 0.92), ("F#4", 0.5, 0.94), ("D#4", 1.0, 0.98),
    ]
    add_melody(sec_a, 8, 0.0, lead_a, base_vel=0.84, legato=0.86)
    pat_sec_a = PatternSpec(3, "Sec A - Crypt Main", 8, sec_a, (165, 70, 215))

    # --- Pattern 4: Sec A' — Choir + Harmonic Variation (Em -> D -> C -> Am/B7, 8 bars) ---
    sec_a2: list[Note] = []
    gallop_bass(sec_a2, 0.0, "E3", "B3", 2)
    gallop_bass(sec_a2, 8.0, "D3", "A3", 2)
    gallop_bass(sec_a2, 16.0, "C3", "G3", 2)
    gallop_bass(sec_a2, 24.0, "A2", "E3", 1)
    gallop_bass(sec_a2, 28.0, "B2", "F#3", 1)

    chords_a2 = [
        (0.0, 8.0, ["E4", "G4", "B4"]),
        (8.0, 8.0, ["D4", "F#4", "A4"]),
        (16.0, 8.0, ["C4", "E4", "G4"]),
        (24.0, 4.0, ["A3", "C4", "E4"]),
        (28.0, 4.0, ["B3", "D#4", "F#4"]),
    ]
    for st, dur, chn in chords_a2:
        add_chord(sec_a2, 9, st, dur - 0.15, chn, vel=0.78, pan=-0.16)  # Haunted Choir!
        add_chord(sec_a2, 6, st, dur - 0.15, chn, vel=0.58, pan=-0.12)
        add_arp(sec_a2, 7, st, dur, chn + [n(chn[0]) + 12], step=0.25, pattern=[0, 2, 1, 3, 2, 3, 1, 0], vel=0.66, gate=0.70, pan=0.28)

    lead_a2 = [
        ("E4", 0.5, 0.96), ("G4", 0.5, 0.92), ("B4", 0.75, 1.0), ("E5", 0.25, 0.98),
        ("D5", 0.5, 0.95), ("C5", 0.5, 0.92), ("B4", 0.5, 0.94), ("G4", 0.5, 0.90),
        ("B4", 1.0, 0.96), ("G4", 0.5, 0.90), ("B4", 0.5, 0.92),
        ("E5", 1.25, 1.0), (None, 0.75),
        # D (2 bars)
        ("D5", 0.75, 0.98), ("C5", 0.25, 0.90), ("B4", 0.5, 0.92), ("A4", 0.5, 0.90),
        ("F#4", 1.0, 0.94), ("A4", 0.5, 0.92), ("D5", 0.5, 0.96),
        ("C5", 0.5, 0.94), ("B4", 0.5, 0.92), ("A4", 0.5, 0.90), ("F#4", 0.5, 0.88),
        ("A4", 1.25, 0.94), (None, 0.75),
        # C (2 bars)
        ("C5", 0.75, 0.98), ("B4", 0.25, 0.90), ("A4", 0.5, 0.92), ("G4", 0.5, 0.90),
        ("E4", 0.5, 0.90), ("G4", 0.5, 0.92), ("C5", 1.0, 0.98),
        ("B4", 0.5, 0.94), ("A4", 0.5, 0.92), ("G4", 0.5, 0.90), ("F#4", 0.5, 0.90),
        ("E4", 1.5, 0.94), (None, 0.5),
        # Am -> B7 (2 bars)
        ("A4", 0.5, 0.96), ("B4", 0.5, 0.96), ("C5", 0.5, 0.98), ("A4", 0.5, 0.92),
        ("E5", 1.0, 1.0), ("C5", 1.0, 0.94),
        ("B4", 0.5, 0.98), ("A4", 0.5, 0.94), ("G4", 0.5, 0.94), ("F#4", 0.5, 0.96),
        ("D#4", 0.5, 0.98), ("F#4", 0.5, 0.96), ("B4", 1.0, 1.0),
    ]
    add_melody(sec_a2, 8, 0.0, lead_a2, base_vel=0.86, legato=0.86)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Crypt Choir", 8, sec_a2, (135, 95, 235))

    # --- Pattern 5: Sec B — Vault Battle Brass Anthem (C -> D -> Em -> G/B7, 8 bars) ---
    sec_b: list[Note] = []
    gallop_bass(sec_b, 0.0, "C3", "G3", 2)
    gallop_bass(sec_b, 8.0, "D3", "A3", 2)
    gallop_bass(sec_b, 16.0, "E3", "B3", 2)
    gallop_bass(sec_b, 24.0, "G3", "D4", 1)
    gallop_bass(sec_b, 28.0, "F#3", "B3", 1)

    chords_b = [
        (0.0, 8.0, ["C4", "E4", "G4"]),
        (8.0, 8.0, ["D4", "F#4", "A4"]),
        (16.0, 8.0, ["E4", "G4", "B4"]),
        (24.0, 4.0, ["G4", "B4", "D5"]),
        (28.0, 4.0, ["F#4", "B4", "D#5"]),
    ]
    for st, dur, chn in chords_b:
        add_chord(sec_b, 9, st, dur - 0.15, chn, vel=0.76, pan=-0.16)
        add_arp(sec_b, 7, st, dur, chn + [n(chn[0]) + 12], step=0.25, pattern=[0, 1, 2, 3, 2, 1, 2, 3], vel=0.64, gate=0.68, pan=0.28)

    # Doom Brass heroic anthem (Fat Brass is -1 oct -> transpose +12!)
    brass_b_p1 = [
        # C
        ("G4", 1.5, 0.96), ("E4", 0.5, 0.88), ("G4", 0.5, 0.92), ("A4", 0.5, 0.94), ("B4", 1.0, 0.98),
        ("C5", 1.5, 1.0), ("B4", 0.5, 0.92), ("G4", 1.5, 0.92), (None, 0.5),
        # D
        ("A4", 1.5, 0.98), ("F#4", 0.5, 0.88), ("A4", 0.5, 0.92), ("B4", 0.5, 0.94), ("C5", 1.0, 0.98),
        ("D5", 1.5, 1.0), ("C5", 0.5, 0.94), ("A4", 1.5, 0.94), (None, 0.5),
    ]
    brass_b_p2 = [
        # Em
        ("B4", 1.5, 1.0), ("G4", 0.5, 0.92), ("B4", 0.5, 0.94), ("C5", 0.5, 0.96), ("D5", 1.0, 1.0),
        ("E5", 2.0, 1.0), ("D5", 1.0, 0.94), ("B4", 1.0, 0.92),
        # G -> B7/F#
        ("D5", 1.0, 0.98), ("B4", 1.0, 0.94), ("G4", 1.0, 0.92), ("B4", 1.0, 0.96),
        ("B4", 1.5, 1.0), ("A4", 0.5, 0.94), ("F#4", 1.0, 0.96), ("D#4", 1.0, 0.98),
    ]
    add_melody(sec_b, 10, 0.0, brass_b_p1 + brass_b_p2, base_vel=0.86, legato=0.88, transpose=12, pan=0.14)
    # Double upper octave sparsely on Lead in bars 5-8 for maximum lift
    add_melody(sec_b, 8, 16.0, brass_b_p2, base_vel=0.72, legato=0.85, pan=0.04)
    pat_sec_b = PatternSpec(5, "Sec B - Vault Brass", 8, sec_b, (235, 165, 65))

    # --- Pattern 6: Sec C — Toccata Organ Cascade & Turnaround (8 bars) ---
    # Am (2) -> Em/G (2) -> F#dim7 (1) -> B7 (1) -> Em (1) -> B7 (1)
    sec_c: list[Note] = []
    gallop_bass(sec_c, 0.0, "A2", "E3", 2)
    gallop_bass(sec_c, 8.0, "G2", "D3", 2)
    gallop_bass(sec_c, 16.0, "F#2", "C3", 1)
    gallop_bass(sec_c, 20.0, "B2", "F#3", 1)
    gallop_bass(sec_c, 24.0, "E3", "B3", 1)
    # Final bar climbing pickup to E
    add_melody(sec_c, 5, 28.0, [
        ("B2", 0.5, 0.96), ("C3", 0.5, 0.94), ("D#3", 0.5, 0.96), ("F#3", 0.5, 0.96),
        ("A3", 0.5, 0.98), ("F#3", 0.5, 0.95), ("D#3", 0.5, 0.96), ("B2", 0.5, 1.0),
    ], base_vel=0.90, legato=0.82)

    chords_c = [
        (0.0, 8.0, ["A3", "C4", "E4", "A4"]),
        (8.0, 8.0, ["G3", "B3", "E4", "G4"]),
        (16.0, 4.0, ["F#3", "A3", "C4", "Eb4"]),
        (20.0, 4.0, ["B3", "D#4", "F#4", "A4"]),
        (24.0, 4.0, ["E3", "G3", "B3", "E4"]),
        (28.0, 4.0, ["B3", "D#4", "F#4", "B4"]),
    ]
    for st, dur, chn in chords_c:
        add_chord(sec_c, 9, st, dur - 0.15, chn[:3], vel=0.78, pan=-0.16)
        add_arp(sec_c, 7, st, dur, chn, step=0.25, pattern=[3, 2, 1, 0, 1, 2, 3, 2], vel=0.68, gate=0.72, pan=0.28)

    # Virtuoso Baroque Organ Toccata Motif (Bach Organ x1.00)
    toccata_p1 = [
        # Am (2 bars): baroque descending sequence
        ("E5", 0.25, 0.94), ("D5", 0.25, 0.86), ("C5", 0.25, 0.88), ("B4", 0.25, 0.86),
        ("A4", 0.5, 0.96), ("E5", 0.5, 0.94), ("C5", 0.5, 0.92), ("A4", 0.5, 0.90),
        ("C5", 0.25, 0.92), ("B4", 0.25, 0.86), ("A4", 0.25, 0.88), ("G#4", 0.25, 0.88),
        ("A4", 0.5, 0.96), ("C5", 0.5, 0.94), ("E5", 1.0, 0.98),
        ("F5", 0.5, 0.96), ("E5", 0.5, 0.92), ("D5", 0.5, 0.92), ("C5", 0.5, 0.90),
        # Em/G (2 bars)
        ("B4", 0.25, 0.94), ("A4", 0.25, 0.86), ("G4", 0.25, 0.88), ("F#4", 0.25, 0.86),
        ("E4", 0.5, 0.94), ("B4", 0.5, 0.94), ("G4", 0.5, 0.92), ("E4", 0.5, 0.90),
        ("G4", 0.25, 0.92), ("A4", 0.25, 0.88), ("B4", 0.25, 0.90), ("C5", 0.25, 0.92),
        ("B4", 0.5, 0.96), ("G4", 0.5, 0.92), ("E5", 1.0, 1.0),
        ("D5", 0.5, 0.94), ("C5", 0.5, 0.92), ("B4", 0.5, 0.92), ("A4", 0.5, 0.90),
    ]
    toccata_p2 = [
        # F#dim7 -> B7 (2 bars): rising chromatic tension!
        ("C5", 0.5, 0.96), ("A4", 0.5, 0.92), ("F#4", 0.5, 0.92), ("A4", 0.5, 0.94),
        ("C5", 0.5, 0.96), ("Eb5", 0.5, 0.98), ("C5", 0.5, 0.94), ("A4", 0.5, 0.92),
        ("B4", 0.5, 0.98), ("F#4", 0.5, 0.92), ("D#4", 0.5, 0.94), ("F#4", 0.5, 0.94),
        ("B4", 0.5, 0.98), ("D#5", 0.5, 1.0), ("F#5", 1.0, 1.0),
        # Em -> B7 climactic cadence (2 bars)
        ("G5", 0.75, 1.0), ("F#5", 0.25, 0.94), ("E5", 0.5, 0.96), ("B4", 0.5, 0.92),
        ("G4", 0.5, 0.92), ("B4", 0.5, 0.94), ("E5", 1.0, 0.98),
        ("F#5", 0.5, 1.0), ("D#5", 0.5, 0.96), ("B4", 0.5, 0.96), ("A4", 0.5, 0.94),
        ("G4", 0.5, 0.94), ("F#4", 0.5, 0.96), ("D#4", 0.5, 0.98), ("B3", 0.5, 0.96),
    ]
    add_melody(sec_c, 6, 0.0, toccata_p1 + toccata_p2, base_vel=0.82, legato=0.88, pan=-0.08)
    # Reinforce bars 5-8 climax on Gothic Lead (1 octave down in MIDI since Basic Synth is x2!)
    add_melody(sec_c, 8, 16.0, toccata_p2, base_vel=0.82, legato=0.85, transpose=-12, pan=0.06)
    pat_sec_c = PatternSpec(6, "Sec C - Toccata Climax", 8, sec_c, (220, 75, 130))

    clips = [
        # Drums across 32 bars (Track 1)
        ClipSpec(1, 0, 4, 1),
        ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1),
        ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1),
        ClipSpec(2, 20, 4, 1),
        ClipSpec(2, 24, 4, 1),
        ClipSpec(2, 28, 4, 1),
        # Music sections (Track 2)
        ClipSpec(3, 0, 8, 2),
        ClipSpec(4, 8, 8, 2),
        ClipSpec(5, 16, 8, 2),
        ClipSpec(6, 24, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Crypt Table",
        bpm=134.0,
        channels=channels,
        patterns=[pat_dr1, pat_dr2, pat_sec_a, pat_sec_a2, pat_sec_b, pat_sec_c],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=32,
    )


def main() -> None:
    for slug, fn in [("main_theme", build_main_theme), ("bgm_gemini", build_bgm_gemini)]:
        song = fn()
        res = render_song_pipeline(song, slug, AUDIO_ROOT, web_music_dir=WEB_MUSIC, target_lufs=-15.5)
        print(f"RENDERED {slug}: {res}")


if __name__ == "__main__":
    main()
