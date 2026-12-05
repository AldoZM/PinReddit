"""Batch 2 Composer: Neon City (bgm_ciberciudad) + Space Station (bgm_espacio).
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

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"


# ===========================================================================
# 3. NEON CITY (bgm_ciberciudad) — 128 BPM, A Minor Synthwave, 32 bars (60.0s)
# ===========================================================================

def build_bgm_ciberciudad() -> SongSpec:
    # Calibrated FL Studio 2025 presets:
    # 0: 707 Kick, 1: 707 Snare (big retro reverb), 2: 909 Clap, 3: 707 CH, 4: 707 OH, 5: Linn Tom, 6: 909 Crash
    # 7: Sytrus Cerbera Saw Bass (-16.9 dB, x0.50 -> write MIDI A2..A3 for 55-110 Hz!)
    # 8: Sytrus Silk Polyarp (-20.1 dB, x1.00)
    # 9: Sytrus Pad Bright (-22.6 dB, x1.00)
    # 10: Sytrus Another Fat Saw Lead (-25.3 dB, x0.50 -> transpose +12, high vol 0.92!)
    # 11: Sytrus Fat Brass Stabs (-18.7 dB, x0.50 -> transpose +12!)
    channels = [
        ChannelSpec("Kick 707", "sampler", r"Packs\Drums\Kicks\Chromo Kick.wav", 1, volume=0.72, color=(235, 65, 130), is_drum=True, drum_midi_note=36),
        ChannelSpec("Snare 707", "sampler", r"Packs\Drums\Snares\707 Snare.wav", 2, volume=0.84, color=(250, 110, 165), is_drum=True, drum_midi_note=38),
        ChannelSpec("Clap 909", "sampler", r"Packs\Drums\Percussion\909 Clap.wav", 2, volume=0.58, pan=0.05, color=(255, 150, 190), is_drum=True, drum_midi_note=39),
        ChannelSpec("Hat 707 CH", "sampler", r"Packs\Drums\Hats\707 CH.wav", 3, volume=0.66, pan=-0.22, color=(95, 225, 245), is_drum=True, drum_midi_note=42),
        ChannelSpec("Hat 707 OH", "sampler", r"Packs\Drums\Hats\707 OH.wav", 3, volume=0.46, pan=0.22, color=(135, 240, 255), is_drum=True, drum_midi_note=46),
        ChannelSpec("Linn Tom", "sampler", r"Packs\Drums\Toms\Linn Tom.wav", 2, volume=0.62, pan=0.14, color=(245, 175, 70), is_drum=True, drum_midi_note=45),
        ChannelSpec("Crash 909", "sampler", r"Packs\Drums\Cymbals\909 Crash.wav", 3, volume=0.38, pan=-0.20, color=(250, 240, 170), is_drum=True, drum_midi_note=49),
        ChannelSpec("Outrun Bass", "fst", r"Plugin presets\Generators\Sytrus\Bass\Cerbera saw.fst", 4, volume=0.56, color=(150, 50, 240), gm_program=39),
        ChannelSpec("Neon Arp", "fst", r"Plugin presets\Generators\Sytrus\Plucked\Silk polyarp.fst", 5, volume=0.68, pan=-0.28, color=(55, 215, 245), gm_program=81),
        ChannelSpec("Synthwave Pad", "fst", r"Plugin presets\Generators\Sytrus\Pad\Bright.fst", 6, volume=0.54, pan=0.12, color=(220, 80, 210), gm_program=90),
        ChannelSpec("Neon Lead", "fst", r"Plugin presets\Generators\Sytrus\Short synth\Another fat saw.fst", 7, volume=0.92, pan=0.04, color=(255, 215, 65), gm_program=81),
        ChannelSpec("Retro Brass", "fst", r"Plugin presets\Generators\Sytrus\Brass\Fat.fst", 8, volume=0.58, pan=0.24, color=(255, 130, 75), gm_program=62),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "80s Snare+Tom", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(3, "Hats"),
        MixerFxSpec(4, "Outrun Bass"),
        MixerFxSpec(5, "Neon Arp", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(6, "Synthwave Pad", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(7, "Hero Lead", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(8, "Brass Stabs", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
    ]

    # --- Drums Patterns ---
    dr_a: list[Note] = [Note(6, 0.0, 1.5, 60, 0.72)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr_a, 0, b, "X... X... X... X..." if bar < 3 else "X... X... X... ..x.", base_vel=0.90)
        add_steps(dr_a, 1, b, ".... X... .... X..." if bar < 3 else ".... X... .... X...", base_vel=0.88)
        add_steps(dr_a, 3, b, "x.x. x.x. x.x. x.x.", base_vel=0.68)
        if bar in (1, 3):
            add_steps(dr_a, 4, b, ".... .... .... ..x.", base_vel=0.62)
    pat_dr_a = PatternSpec(1, "Outrun Drums A", 4, dr_a, (235, 70, 140))

    dr_b: list[Note] = [Note(6, 0.0, 1.5, 60, 0.78)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr_b, 0, b, "X... X... X..o X..." if bar < 3 else "X... X... X... ....", base_vel=0.92)
        add_steps(dr_b, 1, b, ".... X... .... X..." if bar < 3 else ".... X... X.x. ....", base_vel=0.90)
        add_steps(dr_b, 2, b, ".... x... .... x..." if bar < 3 else ".... x... .... ....", base_vel=0.68)
        add_steps(dr_b, 3, b, "xoxx xoxx xoxx xoxx" if bar < 3 else "xoxx xoxx .... ....", base_vel=0.66)
        if bar < 3:
            add_steps(dr_b, 4, b, "..o. .... ..o. ..x.", base_vel=0.58)
        else:
            # Iconic 80s descending Linn Tom fill!
            for idx, (off, midi_p, v) in enumerate([
                (2.0, 65, 0.88), (2.25, 65, 0.78), (2.5, 62, 0.90), (2.75, 60, 0.82),
                (3.0, 58, 0.92), (3.25, 58, 0.84), (3.5, 55, 0.95), (3.75, 53, 0.96),
            ]):
                dr_b.append(Note(5, b + off, 0.22, midi_p, v, pan=-0.25 + idx * 0.07))
    pat_dr_b = PatternSpec(2, "Outrun Drums + Tom Fill", 4, dr_b, (250, 120, 165))

    def rolling_bass(out: list[Note], start_beat: float, root: str, bars: int = 2, oct_pop: bool = True) -> None:
        """Classic driving 16th-note synthwave bassline with octave pops."""
        r = n(root)
        steps = bars * 16
        for i in range(steps):
            t = start_beat + i * 0.25
            pitch = (r + 12) if (oct_pop and i % 4 == 2) else r
            vel = 0.92 if i % 4 == 0 else (0.82 if i % 4 == 2 else 0.70)
            out.append(Note(7, t, 0.20, pitch, vel, 0.0))

    # --- Pattern 3: Sec A — Neon Skyline (Am -> F -> C -> G, 8 bars) ---
    sec_a: list[Note] = []
    rolling_bass(sec_a, 0.0, "A2", 2)
    rolling_bass(sec_a, 8.0, "F2", 2)
    rolling_bass(sec_a, 16.0, "C3", 2)
    rolling_bass(sec_a, 24.0, "G2", 2)

    chords_a = [
        (0.0, 8.0, ["A3", "C4", "E4", "B4"]),
        (8.0, 8.0, ["F3", "A3", "C4", "G4"]),
        (16.0, 8.0, ["C4", "E4", "G4", "D5"]),
        (24.0, 8.0, ["G3", "B3", "D4", "A4"]),
    ]
    for st, dur, chn in chords_a:
        add_chord(sec_a, 9, st, dur - 0.15, chn[:3], vel=0.58, pan=0.12)
        add_arp(sec_a, 8, st, dur, chn, step=0.25, pattern=[0, 1, 2, 3, 2, 1, 2, 3], vel=0.68, gate=0.72, pan=-0.28)

    # Nostalgic Synthwave Main Hook (Lead ch=10, transpose +12!)
    lead_a = [
        # Am (2 bars)
        ("E5", 0.75, 0.96), ("G5", 0.25, 0.88), ("A5", 1.0, 1.0),
        ("G5", 0.5, 0.90), ("E5", 0.5, 0.88), ("D5", 0.5, 0.88), ("C5", 0.5, 0.86),
        ("D5", 0.75, 0.92), ("E5", 0.75, 0.95), ("C5", 0.5, 0.88),
        ("A4", 1.25, 0.90), (None, 0.75),
        # F (2 bars)
        ("A5", 0.75, 0.98), ("G5", 0.25, 0.90), ("F5", 1.0, 0.96),
        ("E5", 0.5, 0.90), ("D5", 0.5, 0.88), ("C5", 1.0, 0.92),
        ("F5", 0.75, 0.96), ("G5", 0.75, 0.98), ("A5", 0.5, 1.0),
        ("G5", 1.25, 0.94), (None, 0.75),
        # C (2 bars)
        ("C6", 0.75, 1.0), ("B5", 0.25, 0.90), ("G5", 1.0, 0.96),
        ("E5", 0.5, 0.90), ("G5", 0.5, 0.92), ("A5", 1.0, 0.96),
        ("G5", 0.75, 0.95), ("E5", 0.75, 0.92), ("D5", 0.5, 0.88),
        ("C5", 1.25, 0.92), (None, 0.75),
        # G (2 bars)
        ("D5", 0.5, 0.92), ("E5", 0.5, 0.92), ("G5", 1.0, 0.98),
        ("B5", 0.75, 1.0), ("A5", 0.25, 0.92), ("G5", 1.0, 0.94),
        ("A5", 0.5, 0.96), ("G5", 0.5, 0.92), ("E5", 0.5, 0.90), ("D5", 0.5, 0.90),
        ("E5", 1.5, 0.94), (None, 0.5),
    ]
    add_melody(sec_a, 10, 0.0, lead_a, base_vel=0.90, legato=0.88, transpose=12)
    pat_sec_a = PatternSpec(3, "Sec A - Neon Skyline", 8, sec_a, (60, 210, 245))

    # --- Pattern 4: Sec A' — Brass Stabs + Dramatic Turn (Am -> F -> Dm7 -> E7, 8 bars) ---
    sec_a2: list[Note] = []
    rolling_bass(sec_a2, 0.0, "A2", 2)
    rolling_bass(sec_a2, 8.0, "F2", 2)
    rolling_bass(sec_a2, 16.0, "D3", 2)
    rolling_bass(sec_a2, 24.0, "E2", 2)

    chords_a2 = [
        (0.0, 8.0, ["A3", "C4", "E4", "B4"]),
        (8.0, 8.0, ["F3", "A3", "C4", "G4"]),
        (16.0, 8.0, ["D4", "F4", "A4", "C5"]),
        (24.0, 8.0, ["E3", "G#3", "B3", "D4"]),
    ]
    for st, dur, chn in chords_a2:
        add_chord(sec_a2, 9, st, dur - 0.15, chn[:3], vel=0.62, pan=0.12)
        add_arp(sec_a2, 8, st, dur, chn, step=0.25, pattern=[0, 2, 1, 3, 2, 3, 1, 0], vel=0.70, gate=0.72, pan=-0.28)
        # Punchy 80s brass stabs on beat 1 and syncopated 3.5!
        add_chord(sec_a2, 11, st, 0.65, chn[:3], vel=0.76, pan=0.24, transpose=12)
        add_chord(sec_a2, 11, st + 3.5, 0.45, chn[:3], vel=0.70, pan=0.24, transpose=12)
        add_chord(sec_a2, 11, st + 6.0, 0.75, chn[:3], vel=0.74, pan=0.24, transpose=12)

    lead_a2 = [
        ("E5", 0.75, 0.96), ("G5", 0.25, 0.90), ("A5", 1.0, 1.0),
        ("C6", 0.5, 1.0), ("B5", 0.5, 0.94), ("A5", 0.5, 0.92), ("G5", 0.5, 0.90),
        ("E5", 0.75, 0.94), ("G5", 0.75, 0.96), ("A5", 0.5, 0.98),
        ("E5", 1.25, 0.92), (None, 0.75),
        # F
        ("A5", 0.75, 0.98), ("G5", 0.25, 0.90), ("F5", 1.0, 0.96),
        ("A5", 0.5, 0.96), ("G5", 0.5, 0.92), ("F5", 0.5, 0.92), ("E5", 0.5, 0.90),
        ("D5", 0.75, 0.92), ("F5", 0.75, 0.96), ("A5", 0.5, 0.98),
        ("G5", 1.25, 0.94), (None, 0.75),
        # Dm7
        ("F5", 0.75, 0.98), ("E5", 0.25, 0.90), ("D5", 1.0, 0.96),
        ("F5", 0.5, 0.94), ("A5", 0.5, 0.98), ("C6", 1.0, 1.0),
        ("B5", 0.5, 0.96), ("A5", 0.5, 0.94), ("G5", 0.5, 0.92), ("F5", 0.5, 0.90),
        ("A5", 1.5, 0.96), (None, 0.5),
        # E7 tension climb into Chorus!
        ("G#5", 0.75, 1.0), ("A5", 0.25, 0.94), ("B5", 1.0, 1.0),
        ("E5", 0.5, 0.90), ("G#5", 0.5, 0.94), ("B5", 1.0, 0.98),
        ("D6", 0.75, 1.0), ("C6", 0.25, 0.94), ("B5", 0.5, 0.96), ("A5", 0.5, 0.94),
        ("G#5", 1.0, 0.98), ("B5", 1.0, 1.0),
    ]
    add_melody(sec_a2, 10, 0.0, lead_a2, base_vel=0.92, legato=0.88, transpose=12)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Neon Stabs", 8, sec_a2, (165, 95, 250))

    # --- Pattern 5: Sec B — Outrun Highway Chorus (F -> G -> Em -> Am, 8 bars) ---
    sec_b: list[Note] = []
    rolling_bass(sec_b, 0.0, "F2", 2)
    rolling_bass(sec_b, 8.0, "G2", 2)
    rolling_bass(sec_b, 16.0, "E2", 2)
    rolling_bass(sec_b, 24.0, "A2", 2)

    chords_b = [
        (0.0, 8.0, ["F3", "A3", "C4", "E4"]),
        (8.0, 8.0, ["G3", "B3", "D4", "F#4"]),
        (16.0, 8.0, ["E3", "G3", "B3", "D4"]),
        (24.0, 8.0, ["A3", "C4", "E4", "G4"]),
    ]
    for st, dur, chn in chords_b:
        add_chord(sec_b, 9, st, dur - 0.15, chn, vel=0.66, pan=0.12)
        add_arp(sec_b, 8, st, dur, chn, step=0.25, pattern=[0, 1, 2, 3, 3, 2, 1, 2], vel=0.72, gate=0.74, pan=-0.28)
        add_chord(sec_b, 11, st, 1.0, chn[:3], vel=0.78, pan=0.24, transpose=12)
        add_chord(sec_b, 11, st + 4.0, 0.75, chn[:3], vel=0.72, pan=0.24, transpose=12)

    lead_b = [
        # F: euphoric lift
        ("C6", 1.5, 1.0), ("A5", 0.5, 0.92), ("C6", 0.5, 0.96), ("D6", 0.5, 0.98), ("E6", 1.0, 1.0),
        ("C6", 1.5, 0.98), ("A5", 0.5, 0.92), ("G5", 1.25, 0.92), (None, 0.75),
        # G
        ("D6", 1.5, 1.0), ("B5", 0.5, 0.94), ("D6", 0.5, 0.96), ("E6", 0.5, 1.0), ("D6", 1.0, 0.98),
        ("B5", 1.5, 0.96), ("G5", 0.5, 0.92), ("A5", 1.25, 0.94), (None, 0.75),
        # Em
        ("B5", 1.5, 1.0), ("G5", 0.5, 0.92), ("B5", 0.5, 0.96), ("C6", 0.5, 0.98), ("D6", 1.0, 1.0),
        ("E6", 1.5, 1.0), ("D6", 0.5, 0.96), ("B5", 1.25, 0.94), (None, 0.75),
        # Am
        ("C6", 0.75, 1.0), ("B5", 0.25, 0.92), ("A5", 1.0, 0.98), ("E5", 0.5, 0.90), ("A5", 0.5, 0.94), ("C6", 1.0, 0.98),
        ("B5", 0.75, 0.96), ("A5", 0.75, 0.94), ("G5", 0.5, 0.92), ("E5", 1.5, 0.94), (None, 0.5),
    ]
    add_melody(sec_b, 10, 0.0, lead_b, base_vel=0.94, legato=0.90, transpose=12)
    pat_sec_b = PatternSpec(5, "Sec B - Highway Chorus", 8, sec_b, (255, 185, 70))

    # --- Pattern 6: Sec C — Cyber Overdrive Bridge (Dm7 -> Am/C -> F -> E7, 8 bars) ---
    sec_c: list[Note] = []
    rolling_bass(sec_c, 0.0, "D3", 2)
    rolling_bass(sec_c, 8.0, "C3", 2)
    rolling_bass(sec_c, 16.0, "F2", 2)
    rolling_bass(sec_c, 24.0, "E2", 2)

    chords_c = [
        (0.0, 8.0, ["D4", "F4", "A4", "C5"]),
        (8.0, 8.0, ["C4", "E4", "A4", "B4"]),
        (16.0, 8.0, ["F3", "A3", "C4", "E4"]),
        (24.0, 4.0, ["E3", "A3", "B3", "E4"]),
        (28.0, 4.0, ["E3", "G#3", "B3", "D4"]),
    ]
    for st, dur, chn in chords_c:
        add_chord(sec_c, 9, st, dur - 0.15, chn[:3], vel=0.64, pan=0.12)
        add_arp(sec_c, 8, st, dur, chn, step=0.25, pattern=[3, 2, 1, 0, 1, 2, 3, 1], vel=0.74, gate=0.72, pan=-0.28)

    lead_c = [
        # Dm7
        ("D6", 0.5, 0.98), ("C6", 0.5, 0.94), ("A5", 0.5, 0.92), ("F5", 0.5, 0.90),
        ("A5", 0.5, 0.94), ("C6", 0.5, 0.96), ("D6", 1.0, 1.0),
        ("F6", 0.75, 1.0), ("E6", 0.25, 0.94), ("D6", 0.5, 0.94), ("C6", 0.5, 0.92),
        ("A5", 1.5, 0.94), (None, 0.5),
        # Am/C
        ("C6", 0.5, 0.98), ("B5", 0.5, 0.94), ("A5", 0.5, 0.92), ("E5", 0.5, 0.90),
        ("A5", 0.5, 0.94), ("B5", 0.5, 0.96), ("C6", 1.0, 1.0),
        ("E6", 0.75, 1.0), ("D6", 0.25, 0.94), ("C6", 0.5, 0.94), ("B5", 0.5, 0.92),
        ("A5", 1.5, 0.94), (None, 0.5),
        # F
        ("A5", 0.75, 0.98), ("C6", 0.75, 1.0), ("A5", 0.5, 0.94), ("F5", 0.5, 0.92), ("A5", 0.5, 0.94), ("C6", 1.0, 0.98),
        ("D6", 1.0, 1.0), ("C6", 1.0, 0.96), ("A5", 1.0, 0.94), ("F5", 1.0, 0.92),
        # E7sus4 -> E7 turnaround!
        ("A5", 1.0, 0.98), ("B5", 1.0, 1.0), ("E6", 1.5, 1.0), ("D6", 0.5, 0.96),
        ("B5", 0.5, 0.98), ("A5", 0.5, 0.94), ("G#5", 0.5, 0.96), ("E5", 0.5, 0.94),
        ("G#5", 0.5, 0.96), ("B5", 0.5, 0.98), ("E6", 1.0, 1.0),
    ]
    add_melody(sec_c, 10, 0.0, lead_c, base_vel=0.92, legato=0.88, transpose=12)
    # Brass power swells on final 2 bars
    add_chord(sec_c, 11, 24.0, 3.5, ["E4", "A4", "B4"], vel=0.78, pan=0.24, transpose=12)
    add_chord(sec_c, 11, 28.0, 3.5, ["E4", "G#4", "B4"], vel=0.84, pan=0.24, transpose=12)
    pat_sec_c = PatternSpec(6, "Sec C - Overdrive", 8, sec_c, (245, 85, 165))

    clips = [
        ClipSpec(1, 0, 4, 1), ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1), ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1), ClipSpec(2, 20, 4, 1),
        ClipSpec(2, 24, 4, 1), ClipSpec(2, 28, 4, 1),
        ClipSpec(3, 0, 8, 2), ClipSpec(4, 8, 8, 2),
        ClipSpec(5, 16, 8, 2), ClipSpec(6, 24, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Neon City",
        bpm=128.0,
        channels=channels,
        patterns=[pat_dr_a, pat_dr_b, pat_sec_a, pat_sec_a2, pat_sec_b, pat_sec_c],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=32,
    )


# ===========================================================================
# 4. SPACE STATION (bgm_espacio) — 132 BPM, C Minor / Eb Major Sci-Fi, 32 bars (58.2s)
# ===========================================================================

def build_bgm_espacio() -> SongSpec:
    # Calibrated FL Studio 2025 presets:
    # 0: 909 Kick, 1: 909 Snare, 2: 909 CH 1, 3: 909 OH, 4: 909 Crash
    # 5: Sytrus Orbital Bass (-10.8 dB, x0.50 -> keep vol 0.44, write MIDI C3..C4!)
    # 6: Sytrus Magnetic Fields (-17.8 dB, x1.00 -> sci-fi plucked arp!)
    # 7: Sytrus Dream Bell (-22.4 dB, x2.00 -> write oct 4 for crystal oct 5!)
    # 8: Sytrus Pad Borealis (-27.3 dB, x0.50 -> transpose +12, vol 0.80!)
    # 9: Sytrus Basic Synth Lead (-17.4 dB, x2.00 -> write oct 3-4 for bright retro space lead!)
    # 10: Sytrus Fat Brass (-18.7 dB, x0.50 -> transpose +12 for sci-fi fanfare punches!)
    channels = [
        ChannelSpec("Kick 909", "sampler", r"Packs\Drums\Kicks\909 Kick.wav", 1, volume=0.76, color=(70, 150, 245), is_drum=True, drum_midi_note=36),
        ChannelSpec("Snare 909", "sampler", r"Packs\Drums\Snares\909 Snare.wav", 2, volume=0.78, color=(105, 185, 250), is_drum=True, drum_midi_note=38),
        ChannelSpec("Hat 909 CH", "sampler", r"Packs\Drums\Hats\909 CH 1.wav", 3, volume=0.66, pan=-0.22, color=(140, 225, 255), is_drum=True, drum_midi_note=42),
        ChannelSpec("Hat 909 OH", "sampler", r"Packs\Drums\Hats\909 OH.wav", 3, volume=0.44, pan=0.22, color=(180, 240, 255), is_drum=True, drum_midi_note=46),
        ChannelSpec("Crash 909", "sampler", r"Packs\Drums\Cymbals\909 Crash.wav", 3, volume=0.38, pan=-0.18, color=(220, 245, 255), is_drum=True, drum_midi_note=49),
        ChannelSpec("Orbital Bass", "fst", r"Plugin presets\Generators\Sytrus\Bass\Orbital.fst", 4, volume=0.44, color=(65, 95, 235), gm_program=38),
        ChannelSpec("Sci-Fi Arp", "fst", r"Plugin presets\Generators\Sytrus\Plucked\Magnetic fields.fst", 5, volume=0.58, pan=-0.28, color=(60, 235, 200), gm_program=81),
        ChannelSpec("Crystal Bells", "fst", r"Plugin presets\Generators\Sytrus\Bell\Dream bell.fst", 6, volume=0.66, pan=0.28, color=(180, 230, 255), gm_program=98),
        ChannelSpec("Borealis Pad", "fst", r"Plugin presets\Generators\Sytrus\Pad\Borealis.fst", 7, volume=0.80, pan=-0.10, color=(135, 110, 240), gm_program=91),
        ChannelSpec("Cosmic Lead", "fst", r"Plugin presets\Generators\Sytrus\Short synth\Basic.fst", 8, volume=0.56, pan=0.04, color=(255, 230, 95), gm_program=80),
        ChannelSpec("Orbit Brass", "fst", r"Plugin presets\Generators\Sytrus\Brass\Fat.fst", 9, volume=0.58, pan=0.16, color=(250, 150, 85), gm_program=62),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Hats"),
        MixerFxSpec(4, "Orbital Bass"),
        MixerFxSpec(5, "Sci-Fi Arp", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(6, "Crystal Bells", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(7, "Borealis Pad", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(8, "Cosmic Lead", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(9, "Orbit Brass", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
    ]

    # --- Drums ---
    dr1: list[Note] = [Note(4, 0.0, 1.5, 60, 0.70)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr1, 0, b, "X... ..x. ..X. .o.." if bar < 3 else "X... ..x. X.x. ....", base_vel=0.90)
        add_steps(dr1, 1, b, ".... X... .... X..o" if bar < 3 else ".... X... ..x. XxXx", base_vel=0.86)
        add_steps(dr1, 2, b, "x.x. x.x. x.x. x.x." if bar < 3 else "x.x. x.x. .... ....", base_vel=0.68)
        if bar in (1, 3):
            add_steps(dr1, 3, b, ".... .... .... ..x." if bar == 1 else ".... .... .... ....", base_vel=0.58)
    pat_dr1 = PatternSpec(1, "Space Drums A", 4, dr1, (75, 165, 245))

    dr2: list[Note] = [Note(4, 0.0, 1.5, 60, 0.78)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr2, 0, b, "X..o ..x. X... .x.." if bar < 3 else "X.x. ..x. X.x. ....", base_vel=0.92)
        add_steps(dr2, 1, b, ".... X..o .... X..o" if bar < 3 else ".... X... X.x. XxXx", base_vel=0.88)
        add_steps(dr2, 2, b, "xoxx xoxx xoxx xoxx" if bar < 3 else "xoxx xoxx .... ....", base_vel=0.66)
        if bar < 3:
            add_steps(dr2, 3, b, ".... ..o. .... ..x.", base_vel=0.60)
    pat_dr2 = PatternSpec(2, "Space Drums Warp", 4, dr2, (115, 215, 255))

    def space_bass(out: list[Note], start_beat: float, root: str, fifth: str, bars: int = 2) -> None:
        r = n(root)
        f = n(fifth)
        for bar in range(bars):
            b = start_beat + bar * 4.0
            seq = [
                (r, 0.5, 0.94), (r + 12, 0.5, 0.84), (r, 0.25, 0.80), (f, 0.25, 0.84), (r + 12, 0.5, 0.86),
                (r, 0.5, 0.92), (r + 10, 0.5, 0.84), (r + 12, 0.5, 0.88), (f, 0.5, 0.86),
            ]
            add_melody(out, 5, b, seq, base_vel=0.86, legato=0.76)

    # --- Pattern 3: Sec A — Orbital Launch (Cm7 -> AbMaj7 -> Fm7 -> G7, 8 bars) ---
    sec_a: list[Note] = []
    space_bass(sec_a, 0.0, "C3", "G3", 2)
    space_bass(sec_a, 8.0, "Ab2", "Eb3", 2)
    space_bass(sec_a, 16.0, "F2", "C3", 2)
    space_bass(sec_a, 24.0, "G2", "D3", 2)

    chords_a = [
        (0.0, 8.0, ["C4", "Eb4", "G4", "Bb4"]),
        (8.0, 8.0, ["Ab3", "C4", "Eb4", "G4"]),
        (16.0, 8.0, ["F3", "Ab3", "C4", "Eb4"]),
        (24.0, 8.0, ["G3", "B3", "D4", "F4"]),
    ]
    for st, dur, chn in chords_a:
        add_arp(sec_a, 6, st, dur, chn, step=0.25, pattern=[0, 2, 1, 3, 2, 1, 3, 2], vel=0.66, gate=0.65, pan=-0.28)

    # Bright Cosmic Lead (Basic Synth is x2.00 -> write C4..C5 to sound C5..C6!)
    lead_a = [
        # Cm7 (2 bars): crisp heroic arcade sci-fi hook
        ("C4", 0.5, 0.96), ("Eb4", 0.5, 0.90), ("G4", 0.75, 1.0), ("Bb4", 0.25, 0.92),
        ("C5", 0.5, 0.98), ("Bb4", 0.5, 0.92), ("G4", 0.5, 0.90), ("F4", 0.5, 0.88),
        ("G4", 1.0, 0.96), ("Eb4", 0.5, 0.88), ("F4", 0.5, 0.90),
        ("G4", 1.25, 0.94), (None, 0.75),
        # AbMaj7 (2 bars)
        ("Ab4", 0.5, 0.96), ("G4", 0.5, 0.92), ("Eb4", 0.75, 0.94), ("C4", 0.25, 0.86),
        ("Eb4", 0.5, 0.90), ("G4", 0.5, 0.94), ("Bb4", 1.0, 0.98),
        ("Ab4", 0.75, 0.96), ("G4", 0.25, 0.90), ("Eb4", 0.5, 0.90), ("F4", 0.5, 0.90),
        ("G4", 1.25, 0.94), (None, 0.75),
        # Fm7 (2 bars)
        ("F4", 0.5, 0.96), ("Ab4", 0.5, 0.94), ("C5", 0.75, 1.0), ("Bb4", 0.25, 0.92),
        ("Ab4", 0.5, 0.92), ("G4", 0.5, 0.90), ("F4", 0.5, 0.90), ("Eb4", 0.5, 0.88),
        ("F4", 0.75, 0.94), ("G4", 0.75, 0.96), ("Ab4", 0.5, 0.96),
        ("C5", 1.25, 0.98), (None, 0.75),
        # G7 (2 bars)
        ("B4", 0.75, 1.0), ("A4", 0.25, 0.90), ("G4", 0.5, 0.94), ("D4", 0.5, 0.88),
        ("G4", 0.5, 0.92), ("B4", 0.5, 0.96), ("D5", 1.0, 1.0),
        ("C5", 0.5, 0.96), ("B4", 0.5, 0.94), ("A4", 0.5, 0.92), ("G4", 0.5, 0.92),
        ("F4", 0.5, 0.90), ("G4", 0.5, 0.94), ("B4", 1.0, 0.98),
    ]
    add_melody(sec_a, 9, 0.0, lead_a, base_vel=0.84, legato=0.82)

    # Crystal Bell zero-G sparkles answering phrases (Dream Bell is x2.00)
    bells_a = [
        (None, 6.0), ("G4", 0.25, 0.76), ("Bb4", 0.25, 0.80), ("C5", 0.5, 0.86), ("Eb5", 1.0, 0.88),
        (None, 6.0), ("Eb4", 0.25, 0.76), ("G4", 0.25, 0.80), ("Ab4", 0.5, 0.84), ("C5", 1.0, 0.86),
        (None, 6.0), ("C4", 0.25, 0.76), ("F4", 0.25, 0.80), ("Ab4", 0.5, 0.86), ("C5", 1.0, 0.88),
        (None, 6.0), ("D4", 0.25, 0.78), ("G4", 0.25, 0.82), ("B4", 0.5, 0.86), ("D5", 1.0, 0.90),
    ]
    add_melody(sec_a, 7, 0.0, bells_a, base_vel=0.78, legato=0.90, pan=0.28)
    pat_sec_a = PatternSpec(3, "Sec A - Orbital Launch", 8, sec_a, (60, 210, 235))

    # --- Pattern 4: Sec A' — Nebula Pad + Counter-Sparkle (Cm7 -> Bb -> Ab -> G7, 8 bars) ---
    sec_a2: list[Note] = []
    space_bass(sec_a2, 0.0, "C3", "G3", 2)
    space_bass(sec_a2, 8.0, "Bb2", "F3", 2)
    space_bass(sec_a2, 16.0, "Ab2", "Eb3", 2)
    space_bass(sec_a2, 24.0, "G2", "D3", 2)

    chords_a2 = [
        (0.0, 8.0, ["C4", "Eb4", "G4", "Bb4"]),
        (8.0, 8.0, ["Bb3", "D4", "F4", "A4"]),
        (16.0, 8.0, ["Ab3", "C4", "Eb4", "G4"]),
        (24.0, 4.0, ["G3", "C4", "D4", "G4"]),
        (28.0, 4.0, ["G3", "B3", "D4", "F4"]),
    ]
    for st, dur, chn in chords_a2:
        add_chord(sec_a2, 8, st, dur - 0.15, chn[:3], vel=0.72, pan=-0.10, transpose=12)  # Borealis Pad (+12)
        add_arp(sec_a2, 6, st, dur, chn, step=0.25, pattern=[0, 1, 2, 3, 2, 3, 1, 2], vel=0.68, gate=0.66, pan=-0.28)

    lead_a2 = [
        ("C4", 0.5, 0.96), ("Eb4", 0.5, 0.92), ("G4", 0.75, 1.0), ("C5", 0.25, 0.96),
        ("Bb4", 0.5, 0.94), ("G4", 0.5, 0.90), ("F4", 0.5, 0.90), ("Eb4", 0.5, 0.88),
        ("G4", 0.75, 0.96), ("Bb4", 0.75, 0.98), ("C5", 0.5, 1.0),
        ("G4", 1.25, 0.94), (None, 0.75),
        # Bb
        ("Bb4", 0.5, 0.98), ("A4", 0.5, 0.92), ("F4", 0.75, 0.94), ("D4", 0.25, 0.88),
        ("F4", 0.5, 0.92), ("Bb4", 0.5, 0.96), ("D5", 1.0, 1.0),
        ("C5", 0.5, 0.96), ("Bb4", 0.5, 0.92), ("A4", 0.5, 0.90), ("F4", 0.5, 0.88),
        ("Bb4", 1.25, 0.94), (None, 0.75),
        # Ab
        ("Ab4", 0.5, 0.96), ("G4", 0.5, 0.92), ("Eb4", 0.75, 0.94), ("C4", 0.25, 0.88),
        ("Eb4", 0.5, 0.92), ("Ab4", 0.5, 0.96), ("C5", 1.0, 1.0),
        ("Bb4", 0.5, 0.96), ("Ab4", 0.5, 0.92), ("G4", 0.5, 0.90), ("Eb4", 0.5, 0.88),
        ("G4", 1.25, 0.94), (None, 0.75),
        # G7sus4 -> G7 climb into Hyperspace Chorus
        ("C5", 0.75, 0.98), ("Bb4", 0.25, 0.92), ("G4", 1.0, 0.96),
        ("D4", 0.5, 0.90), ("G4", 0.5, 0.94), ("C5", 1.0, 0.98),
        ("B4", 0.5, 1.0), ("G4", 0.5, 0.94), ("D4", 0.5, 0.92), ("G4", 0.5, 0.94),
        ("B4", 0.5, 0.98), ("C5", 0.5, 0.98), ("D5", 1.0, 1.0),
    ]
    add_melody(sec_a2, 9, 0.0, lead_a2, base_vel=0.86, legato=0.84)
    add_melody(sec_a2, 7, 0.0, bells_a, base_vel=0.80, legato=0.90, pan=0.28)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Nebula", 8, sec_a2, (125, 150, 250))

    # --- Pattern 5: Sec B — Hyperspace Major Lift (Eb -> Bb/D -> Cm7 -> Ab/Bb, 8 bars) ---
    sec_b: list[Note] = []
    space_bass(sec_b, 0.0, "Eb3", "Bb3", 2)
    space_bass(sec_b, 8.0, "D3", "Bb3", 2)
    space_bass(sec_b, 16.0, "C3", "G3", 2)
    space_bass(sec_b, 24.0, "Ab2", "Eb3", 1)
    space_bass(sec_b, 28.0, "Bb2", "F3", 1)

    chords_b = [
        (0.0, 8.0, ["Eb4", "G4", "Bb4", "D5"]),
        (8.0, 8.0, ["D4", "F4", "Bb4", "C5"]),
        (16.0, 8.0, ["C4", "Eb4", "G4", "Bb4"]),
        (24.0, 4.0, ["Ab3", "C4", "Eb4", "G4"]),
        (28.0, 4.0, ["Bb3", "D4", "F4", "Bb4"]),
    ]
    for st, dur, chn in chords_b:
        add_chord(sec_b, 8, st, dur - 0.15, chn[:3], vel=0.76, pan=-0.10, transpose=12)
        add_arp(sec_b, 6, st, dur, chn, step=0.25, pattern=[0, 1, 2, 3, 2, 1, 2, 3], vel=0.70, gate=0.68, pan=-0.28)
        add_chord(sec_b, 10, st, 0.85, chn[:3], vel=0.78, pan=0.16, transpose=12)

    # Soaring Sci-Fi Chorus Lead
    lead_b = [
        # Eb
        ("Bb4", 1.0, 1.0), ("G4", 0.5, 0.92), ("Bb4", 0.5, 0.96), ("Eb5", 1.5, 1.0), ("D5", 0.5, 0.94),
        ("C5", 0.75, 0.96), ("Bb4", 0.25, 0.90), ("G4", 1.0, 0.94), ("Bb4", 1.25, 0.96), (None, 0.75),
        # Bb/D
        ("F4", 0.5, 0.92), ("Bb4", 0.5, 0.96), ("D5", 1.0, 1.0), ("C5", 0.5, 0.94), ("Bb4", 0.5, 0.92), ("A4", 0.5, 0.90), ("Bb4", 0.5, 0.94),
        ("F4", 1.0, 0.94), ("D4", 0.5, 0.88), ("F4", 0.5, 0.92), ("Bb4", 1.25, 0.96), (None, 0.75),
        # Cm7
        ("G4", 1.0, 0.98), ("Eb4", 0.5, 0.90), ("G4", 0.5, 0.94), ("C5", 1.5, 1.0), ("Bb4", 0.5, 0.94),
        ("Ab4", 0.5, 0.94), ("G4", 0.5, 0.92), ("F4", 0.5, 0.90), ("Eb4", 0.5, 0.90), ("G4", 1.5, 0.96), (None, 0.5),
        # Ab -> Bb
        ("Ab4", 0.75, 0.98), ("Bb4", 0.25, 0.92), ("C5", 1.0, 1.0), ("Eb5", 1.0, 1.0), ("C5", 1.0, 0.94),
        ("D5", 0.75, 1.0), ("C5", 0.25, 0.94), ("Bb4", 0.5, 0.96), ("F4", 0.5, 0.92), ("Bb4", 1.0, 0.98), ("D5", 1.0, 1.0),
    ]
    add_melody(sec_b, 9, 0.0, lead_b, base_vel=0.88, legato=0.86)
    # Sparkling bell octaves on downbeats
    for st, dur, chn in chords_b:
        add_arp(sec_b, 7, st, dur, chn, step=0.5, pattern=[3, 2, 1, 2], vel=0.74, gate=0.85, pan=0.28)
    pat_sec_b = PatternSpec(5, "Sec B - Hyperspace", 8, sec_b, (255, 210, 75))

    # --- Pattern 6: Sec C — Wormhole Dorian Sequence & Re-Entry (8 bars) ---
    # AbMaj7 (2) -> Bb (2) -> Cm7 (1) F7 (1) -> Fm7 (1) G7 (1)
    sec_c: list[Note] = []
    space_bass(sec_c, 0.0, "Ab2", "Eb3", 2)
    space_bass(sec_c, 8.0, "Bb2", "F3", 2)
    space_bass(sec_c, 16.0, "C3", "G3", 1)
    space_bass(sec_c, 20.0, "F2", "C3", 1)
    space_bass(sec_c, 24.0, "F2", "C3", 1)
    space_bass(sec_c, 28.0, "G2", "D3", 1)

    chords_c = [
        (0.0, 8.0, ["Ab3", "C4", "Eb4", "G4"]),
        (8.0, 8.0, ["Bb3", "D4", "F4", "A4"]),
        (16.0, 4.0, ["C4", "Eb4", "G4", "Bb4"]),
        (20.0, 4.0, ["A3", "C4", "Eb4", "F4"]),   # Bright Dorian F7 color!
        (24.0, 4.0, ["Ab3", "C4", "Eb4", "F4"]),
        (28.0, 4.0, ["G3", "B3", "D4", "F4"]),
    ]
    for st, dur, chn in chords_c:
        add_chord(sec_c, 8, st, dur - 0.15, chn[:3], vel=0.76, pan=-0.10, transpose=12)
        add_arp(sec_c, 6, st, dur, chn, step=0.25, pattern=[3, 2, 1, 0, 1, 2, 3, 2], vel=0.72, gate=0.66, pan=-0.28)

    lead_c = [
        # AbMaj7
        ("Eb5", 0.5, 0.98), ("C5", 0.5, 0.94), ("Ab4", 0.5, 0.92), ("G4", 0.5, 0.90),
        ("Ab4", 0.5, 0.94), ("C5", 0.5, 0.96), ("Eb5", 1.0, 1.0),
        ("G5", 0.75, 1.0), ("F5", 0.25, 0.94), ("Eb5", 0.5, 0.94), ("C5", 0.5, 0.92),
        ("Eb5", 1.5, 0.96), (None, 0.5),
        # Bb
        ("F5", 0.5, 0.98), ("D5", 0.5, 0.94), ("Bb4", 0.5, 0.92), ("A4", 0.5, 0.90),
        ("Bb4", 0.5, 0.94), ("D5", 0.5, 0.96), ("F5", 1.0, 1.0),
        ("D5", 0.5, 0.96), ("C5", 0.5, 0.94), ("Bb4", 0.5, 0.92), ("A4", 0.5, 0.92),
        ("Bb4", 1.5, 0.96), (None, 0.5),
        # Cm7 -> F7 (bright sci-fi lift!)
        ("C5", 0.75, 1.0), ("Bb4", 0.25, 0.92), ("G4", 0.5, 0.94), ("Eb4", 0.5, 0.90),
        ("G4", 1.0, 0.96), ("C5", 1.0, 0.98),
        ("A4", 0.75, 0.98), ("C5", 0.25, 0.94), ("Eb5", 1.0, 1.0),
        ("D5", 0.5, 0.96), ("C5", 0.5, 0.94), ("A4", 1.0, 0.94),
        # Fm7 -> G7 turnaround
        ("Ab4", 0.5, 0.96), ("C5", 0.5, 0.98), ("Eb5", 0.5, 1.0), ("C5", 0.5, 0.94),
        ("Ab4", 0.5, 0.94), ("G4", 0.5, 0.92), ("F4", 1.0, 0.94),
        ("G4", 0.5, 0.96), ("B4", 0.5, 0.98), ("D5", 0.5, 1.0), ("B4", 0.5, 0.96),
        ("G4", 0.5, 0.94), ("F4", 0.5, 0.94), ("D4", 0.5, 0.96), ("B3", 0.5, 0.96),
    ]
    add_melody(sec_c, 9, 0.0, lead_c, base_vel=0.88, legato=0.84)
    # Fanfare brass punctuation on bars 5-8
    add_chord(sec_c, 10, 16.0, 1.5, ["C4", "Eb4", "G4"], vel=0.78, pan=0.16, transpose=12)
    add_chord(sec_c, 10, 20.0, 1.5, ["A3", "C4", "F4"], vel=0.78, pan=0.16, transpose=12)
    add_chord(sec_c, 10, 24.0, 1.5, ["Ab3", "C4", "F4"], vel=0.80, pan=0.16, transpose=12)
    add_chord(sec_c, 10, 28.0, 3.0, ["G3", "B3", "D4"], vel=0.84, pan=0.16, transpose=12)
    pat_sec_c = PatternSpec(6, "Sec C - Wormhole", 8, sec_c, (110, 235, 195))

    clips = [
        ClipSpec(1, 0, 4, 1), ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1), ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1), ClipSpec(2, 20, 4, 1),
        ClipSpec(2, 24, 4, 1), ClipSpec(2, 28, 4, 1),
        ClipSpec(3, 0, 8, 2), ClipSpec(4, 8, 8, 2),
        ClipSpec(5, 16, 8, 2), ClipSpec(6, 24, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Space Station",
        bpm=132.0,
        channels=channels,
        patterns=[pat_dr1, pat_dr2, pat_sec_a, pat_sec_a2, pat_sec_b, pat_sec_c],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=32,
    )


def main() -> None:
    for slug, fn in [("bgm_ciberciudad", build_bgm_ciberciudad), ("bgm_espacio", build_bgm_espacio)]:
        song = fn()
        res = render_song_pipeline(song, slug, AUDIO_ROOT, web_music_dir=WEB_MUSIC, target_lufs=-15.5)
        print(f"RENDERED {slug}: {res}")


if __name__ == "__main__":
    main()
