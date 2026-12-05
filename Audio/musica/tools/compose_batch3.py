"""Batch 3 Composer: Jungle Temple (bgm_templo) + Night City (bgm_nocturna) + Grand Piano (bgm_piano).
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
from music_helpers import add_arp, add_chord, add_melody, add_steps, apply_swing, n

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"


# ===========================================================================
# 5. JUNGLE TEMPLE (bgm_templo) — 118 BPM, G Dorian Ritual Adventure, 24 bars (48.8s)
# ===========================================================================

def build_bgm_templo() -> SongSpec:
    # Calibrated FL Studio 2025 presets:
    # 0: 22in Kick (-23.1 dB -> vol 0.88), 1: 14in Rim (-26.5 dB -> vol 0.86), 2: 808 Conga, 3: Jung Tom,
    # 4: FPC Egg Shaker (-26.9 dB -> vol 0.82), 5: 808 Clave,
    # 6: Sytrus Deep2 Bass (-15.9 dB, x0.50 -> write G2..G3!),
    # 7: Sytrus Marimba (-25.6 dB, x1.00 -> vol 0.92!),
    # 8: Sytrus Pan Flute (-14.5 dB, x1.00 -> vol 0.50!),
    # 9: Sytrus Tibetron Bell (-29.7 dB, x2.00 -> vol 0.92, write oct 4!),
    # 10: Sytrus Bongos pitched (-26.9 dB, x2.00 -> vol 0.86),
    # 11: Sytrus Pad Atlan (-24.9 dB, x2.00 -> write oct 3!)
    channels = [
        ChannelSpec("Tribal Kick", "sampler", r"Packs\Drums\Kicks\22in Kick.wav", 1, volume=0.94, color=(150, 95, 45), is_drum=True, drum_midi_note=36),
        ChannelSpec("Wood Rim", "sampler", r"Packs\Drums\Snares\14in Rim.wav", 2, volume=0.84, pan=-0.12, color=(190, 125, 55), is_drum=True, drum_midi_note=37),
        ChannelSpec("Jungle Conga", "sampler", r"Packs\Drums\Percussion\808 Conga.wav", 2, volume=0.78, pan=-0.26, color=(210, 145, 65), is_drum=True, drum_midi_note=63),
        ChannelSpec("Tribal Tom", "sampler", r"Packs\Drums\Toms\Jung Tom.wav", 2, volume=0.72, pan=0.22, color=(175, 105, 50), is_drum=True, drum_midi_note=45),
        ChannelSpec("Egg Shaker", "sampler", r"Packs\Drums\Percussion\FPC Egg 1.wav", 3, volume=0.74, pan=0.28, color=(225, 200, 95), is_drum=True, drum_midi_note=70),
        ChannelSpec("Wood Clave", "sampler", r"Packs\Drums\Percussion\808 Clav.wav", 3, volume=0.60, pan=-0.30, color=(240, 185, 90), is_drum=True, drum_midi_note=75),
        ChannelSpec("Earth Bass", "fst", r"Plugin presets\Generators\Sytrus\Bass\Deep2.fst", 4, volume=0.68, color=(75, 130, 55), gm_program=33),
        ChannelSpec("Temple Marimba", "fst", r"Plugin presets\Generators\Sytrus\Chromatics\Marimba.fst", 5, volume=0.68, pan=-0.24, color=(235, 165, 50), gm_program=12),
        ChannelSpec("Pan Flute", "fst", r"Plugin presets\Generators\Sytrus\DX7\Pan flute.fst", 6, volume=0.70, pan=0.04, color=(80, 210, 125), gm_program=75),
        ChannelSpec("Temple Chimes", "fst", r"Plugin presets\Generators\Sytrus\Bell\Tibetron.fst", 7, volume=0.86, pan=0.28, color=(250, 220, 110), gm_program=14),
        ChannelSpec("Tribal Bongos", "fst", r"Plugin presets\Generators\Sytrus\Percussion\Bongos.fst", 2, volume=0.56, pan=0.20, color=(205, 130, 75), gm_program=116),
        ChannelSpec("Jungle Pad", "fst", r"Plugin presets\Generators\Sytrus\Pad\Atlan.fst", 8, volume=0.66, pan=-0.10, color=(55, 165, 120), gm_program=94),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Tribal Kick"),
        MixerFxSpec(2, "Jungle Perc", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Shaker+Clave"),
        MixerFxSpec(4, "Earth Bass"),
        MixerFxSpec(5, "Marimba", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(6, "Pan Flute", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(7, "Temple Chimes", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(8, "Jungle Pad", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
    ]

    # --- Tribal Polyrhythmic Percussion Patterns ---
    p_dr1: list[Note] = []
    for bar in range(4):
        b = bar * 4.0
        add_steps(p_dr1, 0, b, "X..x ..X. ..x. ..o." if bar < 3 else "X..x ..X. X... ....", base_vel=0.92)
        add_steps(p_dr1, 1, b, ".... x... .... x..o", base_vel=0.80)
        add_steps(p_dr1, 2, b, "..x. ..o. .x.. .x..", midi=60, base_vel=0.80)
        add_steps(p_dr1, 4, b, "xoxx xoxx xoxx xoxx", base_vel=0.78)
        add_steps(p_dr1, 5, b, "x..x ..x. ..x. x..." if bar % 2 == 0 else "x..x ..x. .x.. ..x.", base_vel=0.66)
        # Warm hand-drum bongos (Bongos preset is x2.00, so write octave 2 for warm organic tone!)
        add_melody(p_dr1, 10, b, [
            (None, 0.5), ("G2", 0.25, 0.78), ("D2", 0.25, 0.72), (None, 0.5), ("A2", 0.25, 0.82), ("G2", 0.25, 0.75),
            (None, 0.5), ("D2", 0.25, 0.76), ("G2", 0.25, 0.82), ("A2", 0.25, 0.84), ("G2", 0.25, 0.76), ("D2", 0.5, 0.72),
        ], base_vel=0.76, legato=0.65, pan=0.20)
        if bar == 3:
            # Tribal tom roll turnaround!
            for off, mp, v in [(2.5, 64, 0.85), (2.75, 62, 0.82), (3.0, 60, 0.88), (3.25, 58, 0.86), (3.5, 57, 0.92), (3.75, 55, 0.96)]:
                p_dr1.append(Note(3, b + off, 0.22, mp, v, pan=0.15))
    pat_dr1 = PatternSpec(1, "Jungle Groove A", 4, p_dr1, (195, 130, 55))

    p_dr2: list[Note] = list(p_dr1)
    # Extra driving tribal tom pulse on bars 1-3
    for bar in range(3):
        b = bar * 4.0
        add_steps(p_dr2, 3, b, ".... ..x. .... .x.x", midi=58, base_vel=0.76, pan=0.22)
    pat_dr2 = PatternSpec(2, "Jungle Groove Full", 4, p_dr2, (225, 155, 60))

    def tribal_bass(out: list[Note], start_beat: float, root: str, fifth: str, seventh: str, bars: int = 2) -> None:
        r, f, s = n(root), n(fifth), n(seventh)
        for bar in range(bars):
            b = start_beat + bar * 4.0
            seq = [
                (r, 0.75, 0.96), (r, 0.25, 0.78), (f, 0.5, 0.88), (r, 0.5, 0.84),
                (s, 0.5, 0.88), (f, 0.5, 0.86), (r, 0.75, 0.92), (f, 0.25, 0.82),
            ]
            add_melody(out, 6, b, seq, base_vel=0.88, legato=0.82)

    # --- Pattern 3: Sec A — Ritual Ruins (Gm7 -> C9 -> EbMaj7 -> F / D7, 8 bars) ---
    sec_a: list[Note] = []
    tribal_bass(sec_a, 0.0, "G2", "D3", "F3", 2)
    tribal_bass(sec_a, 8.0, "C3", "G3", "Bb3", 2)
    tribal_bass(sec_a, 16.0, "Eb3", "Bb3", "D4", 2)
    tribal_bass(sec_a, 24.0, "F2", "C3", "Eb3", 1)
    tribal_bass(sec_a, 28.0, "D3", "A3", "C4", 1)

    # Syncopated Woody Marimba Ostinato with breathing space so Pan Flute & percussion shine!
    def marimba_groove(out: list[Note], start_beat: float, dur_beats: float, chn: list[str | int], vel: float = 0.78) -> None:
        midis = [n(x) if isinstance(x, str) else int(x) for x in chn]
        bars = int(round(dur_beats / 4.0))
        # Syncopated Afro-jungle marimba figure (8th/16th pulse with open rests)
        fig = [
            (0, 0.0, 0.35, 1.0), (2, 0.5, 0.30, 0.85), (1, 0.75, 0.35, 0.90),
            (3, 1.5, 0.35, 0.95), (2, 2.0, 0.35, 0.92), (0, 2.5, 0.30, 0.82),
            (3, 2.75, 0.35, 0.96), (1, 3.5, 0.35, 0.88),
        ]
        for bar in range(bars):
            b = start_beat + bar * 4.0
            for idx, off, d, vs in fig:
                out.append(Note(7, b + off, d, midis[idx % len(midis)], min(1.0, vel * vs), -0.24))

    marimba_chords_a = [
        (0.0, 8.0, ["G4", "Bb4", "D5", "F5"]),
        (8.0, 8.0, ["G4", "Bb4", "C5", "E5"]),
        (16.0, 8.0, ["G4", "Bb4", "D5", "Eb5"]),
        (24.0, 4.0, ["F4", "A4", "C5", "F5"]),
        (28.0, 4.0, ["F#4", "A4", "C5", "D5"]),
    ]
    for st, dur, chn in marimba_chords_a:
        marimba_groove(sec_a, st, dur, chn, vel=0.78)

    # Mystical Pan Flute Adventure Melody (x1.00 concert pitch!)
    flute_a = [
        # Gm7 (2 bars)
        ("G5", 0.75, 0.95), ("Bb5", 0.25, 0.88), ("A5", 0.5, 0.90), ("G5", 0.5, 0.88),
        ("D5", 1.0, 0.90), ("F5", 0.5, 0.86), ("G5", 0.5, 0.92),
        ("Bb5", 0.75, 0.98), ("A5", 0.25, 0.88), ("G5", 0.5, 0.90), ("F5", 0.5, 0.86),
        ("D5", 1.25, 0.88), (None, 0.75),
        # C9 (Dorian E natural color!)
        ("E5", 0.75, 0.96), ("G5", 0.25, 0.88), ("A5", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("E5", 1.0, 0.90), ("D5", 0.5, 0.86), ("C5", 0.5, 0.86),
        ("E5", 0.75, 0.94), ("G5", 0.75, 0.96), ("Bb5", 0.5, 0.98),
        ("A5", 1.25, 0.94), (None, 0.75),
        # EbMaj7
        ("G5", 0.75, 0.96), ("F5", 0.25, 0.88), ("Eb5", 1.0, 0.94),
        ("D5", 0.5, 0.88), ("Eb5", 0.5, 0.90), ("G5", 1.0, 0.96),
        ("Bb5", 0.75, 1.0), ("A5", 0.25, 0.92), ("G5", 0.5, 0.92), ("F5", 0.5, 0.88),
        ("G5", 1.25, 0.92), (None, 0.75),
        # F -> D7 turnaround
        ("A5", 0.5, 0.96), ("G5", 0.5, 0.92), ("F5", 0.5, 0.90), ("C5", 0.5, 0.88),
        ("F5", 1.0, 0.94), ("A5", 1.0, 0.96),
        ("A5", 0.75, 0.98), ("G5", 0.25, 0.90), ("F#5", 0.5, 0.94), ("D5", 0.5, 0.90),
        ("F#5", 1.0, 0.96), ("A5", 1.0, 0.98),
    ]
    add_melody(sec_a, 8, 0.0, flute_a, base_vel=0.84, legato=0.92, pan=0.06)
    pat_sec_a = PatternSpec(3, "Sec A - Jungle Ruins", 8, sec_a, (80, 195, 105))

    # --- Pattern 4: Sec A' — Temple Chimes + Mystic Pad (Gm7 -> F -> EbMaj7 -> Cm7/D7, 8 bars) ---
    sec_a2: list[Note] = []
    tribal_bass(sec_a2, 0.0, "G2", "D3", "F3", 2)
    tribal_bass(sec_a2, 8.0, "F2", "C3", "Eb3", 2)
    tribal_bass(sec_a2, 16.0, "Eb3", "Bb3", "D4", 2)
    tribal_bass(sec_a2, 24.0, "C3", "G3", "Bb3", 1)
    tribal_bass(sec_a2, 28.0, "D3", "A3", "C4", 1)

    chords_a2 = [
        (0.0, 8.0, ["G3", "Bb3", "D4"]),
        (8.0, 8.0, ["F3", "A3", "C4"]),
        (16.0, 8.0, ["Eb3", "G3", "Bb3"]),
        (24.0, 4.0, ["C3", "Eb3", "G3"]),
        (28.0, 4.0, ["D3", "F#3", "A3"]),
    ]
    for st, dur, chn in chords_a2:
        add_chord(sec_a2, 11, st, dur - 0.15, chn, vel=0.68, pan=-0.10)  # Atlan Pad (x2 -> sounds oct 4-5!)
        marimba_groove(sec_a2, st, dur, [n(x) + 12 for x in chn] + [n(chn[0]) + 24], vel=0.80)
        # Temple Chime ritual ring on bar downbeats (Tibetron is x2 -> write oct 4!)
        add_chord(sec_a2, 9, st, 2.0, [n(chn[0]) + 12, n(chn[2]) + 12], vel=0.84, pan=0.28)

    flute_a2 = [
        ("Bb5", 0.75, 0.98), ("A5", 0.25, 0.90), ("G5", 0.5, 0.92), ("D5", 0.5, 0.88),
        ("G5", 0.5, 0.92), ("A5", 0.5, 0.94), ("Bb5", 1.0, 0.98),
        ("D6", 0.75, 1.0), ("C6", 0.25, 0.92), ("Bb5", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("A5", 1.25, 0.94), (None, 0.75),
        # F
        ("C6", 0.75, 0.98), ("Bb5", 0.25, 0.92), ("A5", 0.5, 0.94), ("F5", 0.5, 0.90),
        ("A5", 0.5, 0.92), ("G5", 0.5, 0.90), ("F5", 1.0, 0.92),
        ("A5", 0.75, 0.96), ("C6", 0.75, 0.98), ("A5", 0.5, 0.92),
        ("G5", 1.25, 0.92), (None, 0.75),
        # EbMaj7
        ("Bb5", 0.75, 0.98), ("A5", 0.25, 0.92), ("G5", 1.0, 0.96),
        ("Eb5", 0.5, 0.88), ("G5", 0.5, 0.92), ("Bb5", 1.0, 0.98),
        ("D6", 0.5, 1.0), ("C6", 0.5, 0.96), ("Bb5", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("Bb5", 1.25, 0.94), (None, 0.75),
        # Cm7 -> D7 climb
        ("C6", 0.5, 0.98), ("Bb5", 0.5, 0.94), ("G5", 0.5, 0.92), ("Eb5", 0.5, 0.90),
        ("G5", 1.0, 0.94), ("C6", 1.0, 0.98),
        ("D6", 0.75, 1.0), ("C6", 0.25, 0.94), ("A5", 0.5, 0.96), ("F#5", 0.5, 0.92),
        ("A5", 1.0, 0.96), ("D6", 1.0, 1.0),
    ]
    add_melody(sec_a2, 8, 0.0, flute_a2, base_vel=0.86, legato=0.92, pan=0.06)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Temple Chimes", 8, sec_a2, (115, 220, 130))

    # --- Pattern 5: Sec B — Sun Altar Adventure Chorus (EbMaj7 -> F -> Gm7 -> Cm7/D7, 8 bars) ---
    sec_b: list[Note] = []
    tribal_bass(sec_b, 0.0, "Eb3", "Bb3", "D4", 2)
    tribal_bass(sec_b, 8.0, "F2", "C3", "Eb3", 2)
    tribal_bass(sec_b, 16.0, "G2", "D3", "F3", 2)
    tribal_bass(sec_b, 24.0, "C3", "G3", "Bb3", 1)
    tribal_bass(sec_b, 28.0, "D3", "A3", "C4", 1)

    chords_b = [
        (0.0, 8.0, ["Eb3", "G3", "Bb3", "D4"]),
        (8.0, 8.0, ["F3", "A3", "C4", "F4"]),
        (16.0, 8.0, ["G3", "Bb3", "D4", "F4"]),
        (24.0, 4.0, ["C3", "Eb3", "G3", "Bb3"]),
        (28.0, 4.0, ["D3", "F#3", "A3", "C4"]),
    ]
    for st, dur, chn in chords_b:
        add_chord(sec_b, 11, st, dur - 0.15, chn[:3], vel=0.76, pan=-0.10)
        # Groovy energetic 8th-note marimba riff in Chorus (clean breathing room for Pan Flute!)
        add_arp(sec_b, 7, st, dur, [n(x) + 12 for x in chn], step=0.5, pattern=[0, 2, 1, 3, 2, 3, 1, 2], vel=0.80, gate=0.72, pan=-0.24)
        add_arp(sec_b, 9, st, dur, [n(x) + 12 for x in chn], step=1.0, pattern=[0, 2, 3, 2], vel=0.80, gate=0.90, pan=0.28)

    flute_b = [
        # EbMaj7
        ("G5", 1.0, 0.98), ("Bb5", 0.5, 0.94), ("D6", 1.5, 1.0), ("C6", 0.5, 0.94), ("Bb5", 0.5, 0.92),
        ("G5", 1.0, 0.94), ("Eb5", 0.5, 0.88), ("G5", 0.5, 0.92), ("Bb5", 1.25, 0.96), (None, 0.75),
        # F
        ("A5", 1.0, 0.98), ("C6", 0.5, 0.96), ("F6", 1.5, 1.0), ("Eb6", 0.5, 0.94), ("C6", 0.5, 0.92),
        ("A5", 1.0, 0.94), ("F5", 0.5, 0.88), ("A5", 0.5, 0.92), ("C6", 1.25, 0.96), (None, 0.75),
        # Gm7 (Hirajoshi exotic flourish!)
        ("D6", 0.75, 1.0), ("C6", 0.25, 0.94), ("Bb5", 0.5, 0.94), ("A5", 0.5, 0.92),
        ("G5", 0.5, 0.92), ("D5", 0.5, 0.88), ("G5", 0.5, 0.92), ("Bb5", 0.5, 0.96),
        ("D6", 1.0, 1.0), ("Bb5", 0.5, 0.94), ("A5", 0.5, 0.92), ("G5", 1.25, 0.94), (None, 0.75),
        # Cm7 -> D7 turnaround
        ("Eb5", 0.5, 0.92), ("G5", 0.5, 0.94), ("C6", 1.0, 0.98), ("Bb5", 0.5, 0.94), ("G5", 0.5, 0.92), ("Eb5", 1.0, 0.90),
        ("F#5", 0.5, 0.96), ("A5", 0.5, 0.96), ("C6", 0.5, 0.98), ("D6", 0.5, 1.0),
        ("C6", 0.5, 0.96), ("A5", 0.5, 0.94), ("F#5", 1.0, 0.96),
    ]
    add_melody(sec_b, 8, 0.0, flute_b, base_vel=0.88, legato=0.92, pan=0.06)
    pat_sec_b = PatternSpec(5, "Sec B - Sun Altar", 8, sec_b, (245, 195, 70))

    clips = [
        ClipSpec(1, 0, 4, 1), ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1), ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1), ClipSpec(2, 20, 4, 1),
        ClipSpec(3, 0, 8, 2), ClipSpec(4, 8, 8, 2), ClipSpec(5, 16, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Jungle Temple",
        bpm=118.0,
        channels=channels,
        patterns=[pat_dr1, pat_dr2, pat_sec_a, pat_sec_a2, pat_sec_b],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=24,
    )


# ===========================================================================
# 6. NIGHT CITY (bgm_nocturna) — 114 BPM, F Minor Noir Jazz-Funk (Swung!), 24 bars (50.5s)
# ===========================================================================

def build_bgm_nocturna() -> SongSpec:
    SW = 0.16  # Slick urban jazz-funk 16th-note swing!
    # Calibrated FL Studio 2025 presets:
    # 0: Alma Kick (-14.4 dB -> vol 0.72), 1: Ambass Snare (-25.3 dB -> vol 0.88),
    # 2: Bracke CH 1 (-27.9 dB -> vol 0.78), 3: Grv Ride 01 (-25.2 dB -> vol 0.68), 4: 909 Crash,
    # 5: DW Slap Bass (-21.6 dB, x1.00 -> write MIDI F2..F3! vol 0.86),
    # 6: DW Rhodes (-23.5 dB, x1.00 -> vol 0.86),
    # 7: Sytrus Detuned Vibes (-19.2 dB, x0.50 -> transpose +12, vol 0.72),
    # 8: DW Brass Section (-23.0 dB, x1.00 -> vol 0.84),
    # 9: DW Jazz Guitar (-21.5 dB, x1.00 -> vol 0.74)
    channels = [
        ChannelSpec("Funk Kick", "sampler", r"Packs\Drums\Kicks\Alma Kick.wav", 1, volume=0.72, color=(120, 80, 175), is_drum=True, drum_midi_note=36),
        ChannelSpec("Funk Snare", "sampler", r"Packs\Drums\Snares\Ambass Snare.wav", 2, volume=0.88, color=(170, 95, 200), is_drum=True, drum_midi_note=38),
        ChannelSpec("Jazz Hat", "sampler", r"Packs\Drums\Hats\Bracke CH 1.wav", 3, volume=0.76, pan=-0.24, color=(205, 185, 110), is_drum=True, drum_midi_note=42),
        ChannelSpec("Jazz Ride", "sampler", r"Packs\Drums\Cymbals\Grv Ride 01.wav", 3, volume=0.66, pan=0.26, color=(235, 210, 125), is_drum=True, drum_midi_note=51),
        ChannelSpec("Crash", "sampler", r"Packs\Drums\Cymbals\909 Crash.wav", 3, volume=0.34, pan=-0.20, color=(245, 235, 170), is_drum=True, drum_midi_note=49),
        ChannelSpec("Slap Bass", "fst", r"Packs\Instruments\Bass\Slap.fst", 4, volume=0.86, color=(70, 115, 215), gm_program=36),
        ChannelSpec("Noir Rhodes", "fst", r"Packs\Instruments\Keyboard\Rhodes.fst", 5, volume=0.88, pan=-0.22, color=(225, 130, 85), gm_program=4),
        ChannelSpec("Noir Vibes", "fst", r"Plugin presets\Generators\Sytrus\Chromatics\Detuned vibes.fst", 6, volume=0.72, pan=0.14, color=(95, 225, 230), gm_program=11),
        ChannelSpec("Noir Brass", "fst", r"Packs\Instruments\Orchestral\Brass Section.fst", 7, volume=0.84, pan=0.22, color=(250, 185, 65), gm_program=61),
        ChannelSpec("Jazz Guitar", "fst", r"Packs\Instruments\Guitar\Jazz.fst", 8, volume=0.74, pan=-0.28, color=(190, 155, 105), gm_program=26),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Funk Kick"),
        MixerFxSpec(2, "Funk Snare", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Hats+Ride"),
        MixerFxSpec(4, "Slap Bass"),
        MixerFxSpec(5, "Rhodes", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(6, "Vibes", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(7, "Brass", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(8, "Jazz Guitar", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
    ]

    # --- Swung Jazz-Funk Drum Grooves ---
    dr1: list[Note] = []
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr1, 0, b, "X..o ..x. ..X. .o.." if bar < 3 else "X..o ..x. X... ..x.", base_vel=0.88, swing=SW)
        add_steps(dr1, 1, b, ".... X..g .g.. X..g" if bar < 3 else ".... X..g ..x. X.x.", base_vel=0.86, swing=SW)
        add_steps(dr1, 2, b, "x.o. x.o. x.o. x.o." if bar < 3 else "x.o. x.o. x... ....", base_vel=0.74, swing=SW)
    pat_dr1 = PatternSpec(1, "Noir Pocket A", 4, dr1, (140, 85, 195))

    dr2: list[Note] = [Note(4, 0.0, 1.5, 60, 0.62)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr2, 0, b, "X..o ..x. .oX. .o.." if bar < 3 else "X..o ..x. X.x. ....", base_vel=0.90, swing=SW)
        add_steps(dr2, 1, b, ".... X..g .g.. X..g" if bar < 3 else ".... X..g ..x. XxXx", base_vel=0.88, swing=SW)
        add_steps(dr2, 2, b, "x.o. x.o. x.o. x.o." if bar < 3 else "x.o. x.o. .... ....", base_vel=0.68, swing=SW)
        add_steps(dr2, 3, b, "x..o x.x. x..o x.x." if bar < 3 else "x..o x.x. .... ....", base_vel=0.72, swing=SW)
    pat_dr2 = PatternSpec(2, "Noir Ride Groove", 4, dr2, (185, 110, 225))

    def funk_bass(out: list[Note], start_beat: float, root: str, b3: str, fifth: str, b7: str, bars: int = 2) -> None:
        r, m3, f, s = n(root), n(b3), n(fifth), n(b7)
        for bar in range(bars):
            b = start_beat + bar * 4.0
            seq = [
                (r, 0.75, 0.96), (r + 12, 0.25, 0.86), (None, 0.25), (s, 0.25, 0.82), (r + 12, 0.5, 0.90),
                (None, 0.25), (r, 0.25, 0.86), (m3, 0.5, 0.88), (f, 0.5, 0.90), (s, 0.5, 0.88),
            ]
            add_melody(out, 5, b, seq, base_vel=0.88, legato=0.74, swing=SW)

    def rhodes_comp(out: list[Note], start_beat: float, chord_notes: list[str], bars: int = 2) -> None:
        for bar in range(bars):
            b = start_beat + bar * 4.0
            add_chord(out, 6, b, 1.4, chord_notes, vel=0.76, pan=-0.22, strum=0.025)
            add_chord(out, 6, apply_swing(b + 1.75, SW), 0.75, chord_notes, vel=0.68, pan=-0.22, strum=0.02)
            add_chord(out, 6, apply_swing(b + 3.0, SW), 0.85, chord_notes, vel=0.72, pan=-0.22, strum=0.02)

    # --- Pattern 3: Sec A — Midnight Avenue (Fm9 -> Bb13 -> DbMaj7 -> C7#9, 8 bars) ---
    sec_a: list[Note] = []
    funk_bass(sec_a, 0.0, "F2", "Ab2", "C3", "Eb3", 2)
    funk_bass(sec_a, 8.0, "Bb1", "D2", "F2", "Ab2", 2)
    funk_bass(sec_a, 16.0, "Db2", "F2", "Ab2", "C3", 2)
    funk_bass(sec_a, 24.0, "C2", "E2", "G2", "Bb2", 2)

    rhodes_comp(sec_a, 0.0, ["F3", "Ab3", "C4", "Eb4", "G4"], 2)
    rhodes_comp(sec_a, 8.0, ["D3", "G3", "Ab3", "C4", "F4"], 2)
    rhodes_comp(sec_a, 16.0, ["Db3", "F3", "Ab3", "C4", "Eb4"], 2)
    rhodes_comp(sec_a, 24.0, ["E3", "G3", "Bb3", "D#4"], 2)

    # Smoky Noir Vibraphone Lead (Detuned Vibes is -1 oct -> transpose +12!)
    vibes_a = [
        # Fm9 (2 bars): cool blues-noir hook
        ("C5", 0.5, 0.92), ("Eb5", 0.5, 0.90), ("F5", 0.75, 0.98), ("Eb5", 0.25, 0.84),
        ("C5", 0.5, 0.88), ("B4", 0.25, 0.86), ("Bb4", 0.25, 0.86), ("Ab4", 1.0, 0.90),
        (None, 0.5), ("F4", 0.5, 0.84), ("Ab4", 0.5, 0.88), ("C5", 0.5, 0.94),
        ("Eb5", 1.25, 0.96), (None, 0.75),
        # Bb13 (2 bars)
        ("D5", 0.5, 0.94), ("F5", 0.5, 0.92), ("G5", 0.75, 1.0), ("F5", 0.25, 0.88),
        ("D5", 0.5, 0.90), ("C5", 0.5, 0.88), ("Bb4", 1.0, 0.90),
        (None, 0.5), ("G4", 0.5, 0.86), ("Bb4", 0.5, 0.90), ("D5", 0.5, 0.94),
        ("C5", 1.25, 0.92), (None, 0.75),
        # DbMaj7 (2 bars)
        ("C5", 0.75, 0.96), ("Bb4", 0.25, 0.86), ("Ab4", 0.5, 0.90), ("F4", 0.5, 0.86),
        ("Ab4", 0.5, 0.90), ("C5", 0.5, 0.94), ("Eb5", 1.0, 0.98),
        ("F5", 0.75, 1.0), ("Eb5", 0.25, 0.90), ("C5", 0.5, 0.92), ("Ab4", 0.5, 0.88),
        ("C5", 1.25, 0.94), (None, 0.75),
        # C7#9 (2 bars): bluesy tension turnaround!
        ("E5", 0.5, 0.96), ("Eb5", 0.5, 0.94), ("C5", 0.5, 0.92), ("Bb4", 0.5, 0.88),
        ("G4", 1.0, 0.92), ("Bb4", 0.5, 0.90), ("C5", 0.5, 0.92),
        ("Eb5", 0.5, 0.98), ("E5", 0.5, 1.0), ("G5", 0.75, 1.0), ("F5", 0.25, 0.92),
        ("E5", 1.0, 0.96), ("C5", 1.0, 0.92),
    ]
    add_melody(sec_a, 7, 0.0, vibes_a, base_vel=0.84, legato=0.88, transpose=12, pan=0.14, swing=SW)
    pat_sec_a = PatternSpec(3, "Sec A - Midnight Ave", 8, sec_a, (95, 200, 225))

    # --- Pattern 4: Sec A' — Jazz Guitar + Noir Brass Punches (Fm9 -> Eb9 -> DbMaj7 -> Gm7b5/C7, 8 bars) ---
    sec_a2: list[Note] = []
    funk_bass(sec_a2, 0.0, "F2", "Ab2", "C3", "Eb3", 2)
    funk_bass(sec_a2, 8.0, "Eb2", "G2", "Bb2", "Db3", 2)
    funk_bass(sec_a2, 16.0, "Db2", "F2", "Ab2", "C3", 2)
    funk_bass(sec_a2, 24.0, "G2", "Bb2", "Db3", "F3", 1)
    funk_bass(sec_a2, 28.0, "C2", "E2", "G2", "Bb2", 1)

    chords_a2 = [
        (0.0, 2, ["F3", "Ab3", "C4", "Eb4", "G4"]),
        (8.0, 2, ["Eb3", "G3", "Bb3", "Db4", "F4"]),
        (16.0, 2, ["Db3", "F3", "Ab3", "C4", "Eb4"]),
        (24.0, 1, ["G3", "Bb3", "Db4", "F4"]),
        (28.0, 1, ["E3", "G3", "Bb3", "D#4"]),
    ]
    for st, nb, chn in chords_a2:
        rhodes_comp(sec_a2, st, chn, nb)
        # Rhythmic Jazz Guitar funky offbeat comping!
        for bar in range(nb):
            b = st + bar * 4.0
            add_chord(sec_a2, 9, apply_swing(b + 0.75, SW), 0.35, chn[1:4], vel=0.72, pan=-0.28)
            add_chord(sec_a2, 9, apply_swing(b + 2.25, SW), 0.35, chn[1:4], vel=0.68, pan=-0.28)
            add_chord(sec_a2, 9, apply_swing(b + 3.5, SW), 0.30, chn[1:4], vel=0.76, pan=-0.28)
        # Punchy Brass Section stabs!
        add_chord(sec_a2, 8, st, 0.55, chn[:3], vel=0.80, pan=0.22)
        if nb == 2:
            add_chord(sec_a2, 8, apply_swing(st + 3.5, SW), 0.40, chn[1:4], vel=0.78, pan=0.22)
            add_chord(sec_a2, 8, st + 6.0, 0.70, chn[:3], vel=0.82, pan=0.22)

    vibes_a2 = [
        # Fm9 (2 bars): higher expressive noir variation
        ("F5", 0.5, 0.96), ("Eb5", 0.5, 0.90), ("C5", 0.75, 0.94), ("B4", 0.25, 0.88),
        ("Bb4", 0.5, 0.90), ("Ab4", 0.5, 0.88), ("F4", 1.0, 0.90),
        (None, 0.5), ("Ab4", 0.5, 0.86), ("C5", 0.5, 0.92), ("Eb5", 0.5, 0.96),
        ("F5", 1.25, 0.98), (None, 0.75),
        # Eb9 (2 bars): silky Eb Dorian/Mixolydian tones (Db, Bb, G, F, Eb!)
        ("G5", 0.5, 0.96), ("F5", 0.5, 0.92), ("Eb5", 0.75, 0.96), ("Db5", 0.25, 0.90),
        ("Bb4", 0.5, 0.90), ("G4", 0.5, 0.88), ("Bb4", 1.0, 0.92),
        (None, 0.5), ("Bb4", 0.5, 0.88), ("Db5", 0.5, 0.92), ("F5", 0.5, 0.96),
        ("Eb5", 1.25, 0.94), (None, 0.75),
        # DbMaj7 (2 bars)
        ("F5", 0.75, 0.98), ("Eb5", 0.25, 0.90), ("C5", 0.5, 0.92), ("Ab4", 0.5, 0.88),
        ("C5", 0.5, 0.92), ("Eb5", 0.5, 0.96), ("F5", 1.0, 0.98),
        ("Ab5", 0.75, 1.0), ("G5", 0.25, 0.92), ("F5", 0.5, 0.94), ("Eb5", 0.5, 0.90),
        ("C5", 1.25, 0.94), (None, 0.75),
        # Gm7b5 -> C7#9 (2 bars): tension climb to Bbm9 Chorus!
        ("Db5", 0.5, 0.96), ("C5", 0.5, 0.92), ("Bb4", 0.5, 0.92), ("G4", 0.5, 0.88),
        ("Bb4", 1.0, 0.94), ("Db5", 1.0, 0.96),
        ("E5", 0.5, 0.98), ("Eb5", 0.5, 0.96), ("C5", 0.5, 0.94), ("Bb4", 0.5, 0.92),
        ("G4", 0.5, 0.92), ("Bb4", 0.5, 0.96), ("E5", 1.0, 1.0),
    ]
    add_melody(sec_a2, 7, 0.0, vibes_a2, base_vel=0.86, legato=0.88, transpose=12, pan=0.14, swing=SW)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Noir Brass", 8, sec_a2, (235, 160, 75))

    # --- Pattern 5: Sec B — Penthouse Big-Band Funk Chorus (Bbm9 -> Eb13 -> AbMaj7 -> Gm7b5/C7#9, 8 bars) ---
    sec_b: list[Note] = []
    funk_bass(sec_b, 0.0, "Bb1", "Db2", "F2", "Ab2", 2)
    funk_bass(sec_b, 8.0, "Eb2", "G2", "Bb2", "Db3", 2)
    funk_bass(sec_b, 16.0, "Ab1", "C2", "Eb2", "G2", 2)
    funk_bass(sec_b, 24.0, "G2", "Bb2", "Db3", "F3", 1)
    funk_bass(sec_b, 28.0, "C2", "E2", "G2", "Bb2", 1)

    chords_b = [
        (0.0, 2, ["Bb3", "Db4", "F4", "Ab4"]),
        (8.0, 2, ["G3", "Bb3", "Db4", "F4"]),
        (16.0, 2, ["Ab3", "C4", "Eb4", "G4"]),
        (24.0, 1, ["G3", "Bb3", "Db4", "F4"]),
        (28.0, 1, ["E3", "G3", "Bb3", "D#4"]),
    ]
    for st, nb, chn in chords_b:
        rhodes_comp(sec_b, st, chn, nb)
        for bar in range(nb):
            b = st + bar * 4.0
            add_chord(sec_b, 9, apply_swing(b + 0.5, SW), 0.35, chn[:3], vel=0.74, pan=-0.28)
            add_chord(sec_b, 9, apply_swing(b + 2.5, SW), 0.40, chn[:3], vel=0.76, pan=-0.28)

    # Big-Band Brass Hero Lead in Chorus!
    brass_lead_b = [
        # Bbm9
        ("F4", 0.5, 0.94), ("Ab4", 0.5, 0.94), ("Bb4", 0.75, 1.0), ("C5", 0.25, 0.92),
        ("Db5", 1.0, 1.0), ("C5", 0.5, 0.92), ("Bb4", 0.5, 0.90),
        ("Ab4", 0.75, 0.94), ("F4", 0.75, 0.90), ("Ab4", 0.5, 0.92), ("Bb4", 1.0, 0.96), (None, 1.0),
        # Eb13
        ("G4", 0.5, 0.94), ("Bb4", 0.5, 0.94), ("C5", 0.75, 1.0), ("Db5", 0.25, 0.94),
        ("Eb5", 1.0, 1.0), ("Db5", 0.5, 0.94), ("C5", 0.5, 0.92),
        ("Bb4", 0.75, 0.96), ("G4", 0.75, 0.92), ("Bb4", 0.5, 0.94), ("C5", 1.0, 0.96), (None, 1.0),
        # AbMaj7
        ("C5", 0.75, 1.0), ("Eb5", 0.75, 1.0), ("G5", 0.5, 1.0), ("F5", 0.5, 0.96), ("Eb5", 0.5, 0.94), ("C5", 1.0, 0.94),
        ("Bb4", 0.5, 0.92), ("C5", 0.5, 0.94), ("Eb5", 1.0, 0.98), ("C5", 1.0, 0.94), (None, 1.0),
        # Gm7b5 -> C7#9 turnaround
        ("Db5", 0.75, 0.98), ("C5", 0.25, 0.92), ("Bb4", 0.5, 0.94), ("G4", 0.5, 0.90),
        ("Bb4", 1.0, 0.96), ("Db5", 1.0, 0.98),
        ("E5", 0.75, 1.0), ("Eb5", 0.25, 0.96), ("C5", 0.5, 0.96), ("Bb4", 0.5, 0.94),
        ("G4", 0.5, 0.94), ("Bb4", 0.5, 0.96), ("C5", 1.0, 1.0),
    ]
    add_melody(sec_b, 8, 0.0, brass_lead_b, base_vel=0.90, legato=0.84, pan=0.14, swing=SW)
    # Vibraphone shimmering jazz fills in the brass rests!
    vibes_fills_b = [
        (None, 6.5), ("Db5", 0.25, 0.80), ("C5", 0.25, 0.82), ("Bb4", 0.25, 0.80), ("Ab4", 0.25, 0.82), ("F4", 0.5, 0.84),
        (None, 6.5), ("Eb5", 0.25, 0.82), ("Db5", 0.25, 0.82), ("C5", 0.25, 0.80), ("Bb4", 0.25, 0.82), ("G4", 0.5, 0.84),
        (None, 6.5), ("G5", 0.25, 0.86), ("F5", 0.25, 0.84), ("Eb5", 0.25, 0.82), ("C5", 0.25, 0.82), ("Ab4", 0.5, 0.84),
        (None, 8.0),
    ]
    add_melody(sec_b, 7, 0.0, vibes_fills_b, base_vel=0.84, legato=0.85, transpose=12, pan=0.22, swing=SW)
    pat_sec_b = PatternSpec(5, "Sec B - Penthouse Funk", 8, sec_b, (250, 195, 70))

    clips = [
        ClipSpec(1, 0, 4, 1), ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1), ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1), ClipSpec(2, 20, 4, 1),
        ClipSpec(3, 0, 8, 2), ClipSpec(4, 8, 8, 2), ClipSpec(5, 16, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Night City",
        bpm=114.0,
        channels=channels,
        patterns=[pat_dr1, pat_dr2, pat_sec_a, pat_sec_a2, pat_sec_b],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=24,
    )


# ===========================================================================
# 7. GRAND PIANO / SALA SINFÓNICA (bgm_piano) — 136 BPM, C Minor Concerto, 32 bars (56.5s)
# ===========================================================================

def build_bgm_piano() -> SongSpec:
    # Built for mapa_06_piano (Grand Piano + 21-pipe cathedral organ + symphony hall!)
    # Calibrated FL Studio 2025 presets:
    # 0: FPC 1 Kick, 1: Alum Snare 1, 2: Bracke CH 1, 3: Ekit Cymbal 1,
    # 4: DW Stage Grand (-22.7 dB, x1.00 -> vol 0.96 HERO PIANO!),
    # 5: FL Keys Concert (-26.5 dB, x1.00 -> vol 0.72 bright attack layer!),
    # 6: DW Strings Section (-30.2 dB, x1.00 -> vol 0.96 lush symphony hall strings!),
    # 7: Sytrus Bach Organ (-13.9 dB, x1.00 -> vol 0.42 cathedral 21-pipe backdrop!),
    # 8: DW Acoustic Bass (-27.5 dB, x0.50 -> write C3..C4! vol 0.90),
    # 9: Sytrus Pizzicato (-13.7 dB, x1.00 -> vol 0.48 crisp orchestral bounce!),
    # 10: Sytrus Timpani (-10.6 dB, low -> write MIDI G3..C4! vol 0.48),
    # 11: Sytrus Celesta (-23.1 dB, x1.00 -> vol 0.78 sparkling concert chime!)
    channels = [
        ChannelSpec("Concert Kick", "sampler", r"Packs\Drums\Kicks\FPC 1 Kick.wav", 1, volume=0.66, color=(120, 75, 65), is_drum=True, drum_midi_note=36),
        ChannelSpec("Concert Snare", "sampler", r"Packs\Drums\Snares\Alum Snare 1.wav", 2, volume=0.72, color=(180, 115, 75), is_drum=True, drum_midi_note=38),
        ChannelSpec("Concert Hat", "sampler", r"Packs\Drums\Hats\Bracke CH 1.wav", 3, volume=0.62, pan=-0.20, color=(220, 200, 130), is_drum=True, drum_midi_note=42),
        ChannelSpec("Concert Cymbal", "sampler", r"Packs\Drums\Cymbals\Ekit Cymbal 1.wav", 3, volume=0.34, pan=0.22, color=(245, 225, 145), is_drum=True, drum_midi_note=49),
        ChannelSpec("Stage Grand", "fst", r"Packs\Instruments\Keyboard\Stage Grand.fst", 4, volume=0.96, pan=-0.04, color=(245, 235, 210), gm_program=0),
        ChannelSpec("Bright Keys", "fst", r"Plugin presets\Generators\FL Keys\Concert Piano.fst", 4, volume=0.68, pan=0.12, color=(220, 205, 175), gm_program=1),
        ChannelSpec("Symphony Strings", "fst", r"Packs\Instruments\Orchestral\Strings Section.fst", 5, volume=0.96, pan=-0.12, color=(190, 65, 85), gm_program=48),
        ChannelSpec("Pipe Organ", "fst", r"Plugin presets\Generators\Sytrus\Organ\Bach.fst", 6, volume=0.40, pan=0.0, color=(235, 185, 65), gm_program=19),
        ChannelSpec("Double Bass", "fst", r"Packs\Instruments\Bass\Acoustic.fst", 7, volume=0.90, color=(115, 80, 55), gm_program=43),
        ChannelSpec("Pizzicato", "fst", r"Plugin presets\Generators\Sytrus\Orchestral\Pizzicato.fst", 8, volume=0.48, pan=-0.26, color=(215, 120, 95), gm_program=45),
        ChannelSpec("Timpani", "fst", r"Plugin presets\Generators\Sytrus\DX7\Timpani.fst", 9, volume=0.46, pan=-0.16, color=(175, 95, 50), gm_program=47),
        ChannelSpec("Celesta", "fst", r"Plugin presets\Generators\Sytrus\Percussion\Celesta.fst", 10, volume=0.78, pan=0.28, color=(145, 215, 250), gm_program=8),
    ]

    mixer_tracks = [
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Drum Room.fst"]),
        MixerFxSpec(3, "Cymbals"),
        MixerFxSpec(4, "Grand Piano", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(5, "Strings", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(6, "Pipe Organ", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
        MixerFxSpec(7, "Double Bass"),
        MixerFxSpec(8, "Pizzicato", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Small Studio.fst"]),
        MixerFxSpec(9, "Timpani", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\The Venue.fst"]),
        MixerFxSpec(10, "Celesta", fx_presets=[r"Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst"]),
    ]

    # --- Light Energetic Symphonic-Arcade Drums ---
    dr1: list[Note] = []
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr1, 0, b, "X... ..x. ..X. ...." if bar < 3 else "X... ..x. X... ....", base_vel=0.80)
        add_steps(dr1, 1, b, ".... x... .... x..." if bar < 3 else ".... x... ..x. X.x.", base_vel=0.74)
        add_steps(dr1, 2, b, "x.o. x.o. x.o. x.o.", base_vel=0.64)
    pat_dr1 = PatternSpec(1, "Concert Pulse A", 4, dr1, (185, 130, 80))

    dr2: list[Note] = [Note(3, 0.0, 1.5, 60, 0.64)]
    for bar in range(4):
        b = bar * 4.0
        add_steps(dr2, 0, b, "X... ..x. X... .o.." if bar < 3 else "X.x. ..x. X.x. ....", base_vel=0.84)
        add_steps(dr2, 1, b, ".... X..o .... X..o" if bar < 3 else ".... X... X.x. XxXx", base_vel=0.80)
        add_steps(dr2, 2, b, "x.x. x.o. x.x. x.o." if bar < 3 else "x.x. x.o. .... ....", base_vel=0.68)
    pat_dr2 = PatternSpec(2, "Concert Drive B", 4, dr2, (220, 160, 85))

    def piano_lh_alberti(out: list[Note], start_beat: float, low: str, mid: str, high: str, bars: int = 2) -> None:
        """Rippling virtuoso left-hand Grand Piano arpeggio + Double Bass + Pizzicato pulse."""
        l, m, h = n(low), n(mid), n(high)
        add_arp(out, 4, start_beat, bars * 4.0, [l, m, h, l + 12], step=0.25, pattern=[0, 1, 2, 3, 2, 1, 2, 3], vel=0.76, gate=0.86, pan=-0.10)
        # Double bass (DW Acoustic Bass is x0.50 -> l+12 gives rich concert bass!)
        for bar in range(bars):
            b = start_beat + bar * 4.0
            out.append(Note(8, b, 1.8, l + 12, 0.88))
            out.append(Note(8, b + 2.0, 1.8, m + 12, 0.82))
            # Pizzicato bouncy offbeats
            out.append(Note(9, b + 0.5, 0.35, m + 12, 0.72, -0.26))
            out.append(Note(9, b + 1.5, 0.35, h + 12, 0.76, -0.26))
            out.append(Note(9, b + 2.5, 0.35, m + 12, 0.72, -0.26))
            out.append(Note(9, b + 3.5, 0.35, l + 24, 0.78, -0.26))

    def add_piano_melody(out: list[Note], start_beat: float, events: list, oct_double: bool = False) -> None:
        """Play melody on Stage Grand + Bright Keys layer (and optional virtuoso octave doubling!)."""
        add_melody(out, 4, start_beat, events, base_vel=0.94, legato=0.88, pan=-0.04)
        add_melody(out, 5, start_beat, events, base_vel=0.76, legato=0.84, pan=0.12)
        if oct_double:
            add_melody(out, 4, start_beat, events, base_vel=0.78, legato=0.86, transpose=12, pan=0.04)

    # --- Pattern 3: Sec A — Virtuoso Piano Allegro (Cm -> Ab -> Fm -> G7, 8 bars) ---
    sec_a: list[Note] = []
    piano_lh_alberti(sec_a, 0.0, "C3", "G3", "Eb4", 2)
    piano_lh_alberti(sec_a, 8.0, "Ab2", "Eb3", "C4", 2)
    piano_lh_alberti(sec_a, 16.0, "F2", "C3", "Ab3", 2)
    piano_lh_alberti(sec_a, 24.0, "G2", "D3", "B3", 2)

    # Timpani downbeats (play MIDI 55..62 for deep 65-100 Hz concert timpani!)
    for beat, tp in [(0.0, "C4"), (8.0, "Ab3"), (16.0, "F3"), (24.0, "G3"), (30.0, "G3"), (31.0, "G3"), (31.5, "G3")]:
        sec_a.append(Note(10, beat, 0.5, n(tp), 0.84, -0.16))

    # Sparkling Classical-Arcade Right-Hand Piano Theme!
    mel_a = [
        # Cm (2 bars): agile baroque-arcade melody
        ("G5", 0.5, 0.96), ("Eb5", 0.25, 0.86), ("F5", 0.25, 0.88), ("G5", 0.5, 0.96), ("C6", 0.5, 1.0),
        ("B5", 0.5, 0.94), ("C6", 0.5, 0.98), ("D6", 0.5, 1.0), ("G5", 0.5, 0.92),
        ("Eb6", 0.75, 1.0), ("D6", 0.25, 0.92), ("C6", 0.5, 0.94), ("Bb5", 0.5, 0.90),
        ("G5", 1.25, 0.94), (None, 0.75),
        # Ab (2 bars)
        ("Ab5", 0.5, 0.96), ("G5", 0.25, 0.88), ("Ab5", 0.25, 0.90), ("C6", 0.5, 0.98), ("Eb6", 0.5, 1.0),
        ("D6", 0.5, 0.96), ("C6", 0.5, 0.94), ("Bb5", 0.5, 0.92), ("Ab5", 0.5, 0.90),
        ("G5", 0.75, 0.95), ("Ab5", 0.25, 0.90), ("Bb5", 0.5, 0.94), ("C6", 0.5, 0.96),
        ("Eb5", 1.25, 0.90), (None, 0.75),
        # Fm (2 bars)
        ("F5", 0.5, 0.96), ("Ab5", 0.5, 0.94), ("C6", 0.75, 1.0), ("Bb5", 0.25, 0.92),
        ("Ab5", 0.5, 0.92), ("G5", 0.5, 0.90), ("F5", 0.5, 0.90), ("Eb5", 0.5, 0.88),
        ("D5", 0.5, 0.90), ("F5", 0.5, 0.92), ("Ab5", 0.5, 0.96), ("C6", 0.5, 0.98),
        ("B5", 1.25, 0.96), (None, 0.75),
        # G7 (2 bars): rapid classical scale flourish!
        ("G5", 0.25, 0.94), ("A5", 0.25, 0.88), ("B5", 0.25, 0.90), ("C6", 0.25, 0.92),
        ("D6", 0.5, 0.98), ("B5", 0.5, 0.94), ("G5", 0.5, 0.92), ("F5", 0.5, 0.90),
        ("D5", 0.25, 0.90), ("F5", 0.25, 0.92), ("G5", 0.25, 0.94), ("B5", 0.25, 0.96),
        ("D6", 0.5, 1.0), ("F6", 0.5, 1.0), ("D6", 0.5, 0.96), ("B5", 0.5, 0.94),
        ("G5", 0.5, 0.94), ("F5", 0.5, 0.92), ("D5", 0.5, 0.92), ("B4", 0.5, 0.90),
    ]
    add_piano_melody(sec_a, 0.0, mel_a, oct_double=False)
    pat_sec_a = PatternSpec(3, "Sec A - Piano Allegro", 8, sec_a, (240, 225, 180))

    # --- Pattern 4: Sec A' — Symphony Strings + Celesta Sparkle (Cm -> Bb -> Ab -> Fm/G7, 8 bars) ---
    sec_a2: list[Note] = []
    piano_lh_alberti(sec_a2, 0.0, "C3", "G3", "Eb4", 2)
    piano_lh_alberti(sec_a2, 8.0, "Bb2", "F3", "D4", 2)
    piano_lh_alberti(sec_a2, 16.0, "Ab2", "Eb3", "C4", 2)
    piano_lh_alberti(sec_a2, 24.0, "F2", "C3", "Ab3", 1)
    piano_lh_alberti(sec_a2, 28.0, "G2", "D3", "B3", 1)

    strings_a2 = [
        (0.0, 8.0, ["C4", "Eb4", "G4"]),
        (8.0, 8.0, ["Bb3", "D4", "F4"]),
        (16.0, 8.0, ["Ab3", "C4", "Eb4"]),
        (24.0, 4.0, ["F3", "Ab3", "C4"]),
        (28.0, 4.0, ["G3", "B3", "D4"]),
    ]
    for st, dur, chn in strings_a2:
        add_chord(sec_a2, 6, st, dur - 0.15, chn, vel=0.86, pan=-0.12)  # Lush Symphony Strings!
        add_arp(sec_a2, 11, st, dur, [n(x) + 12 for x in chn], step=0.5, pattern=[0, 1, 2, 1], vel=0.76, gate=0.85, pan=0.28)
    for beat, tp in [(0.0, "C4"), (8.0, "Bb3"), (16.0, "Ab3"), (24.0, "F3"), (28.0, "G3"), (30.5, "G3"), (31.0, "G3"), (31.5, "G3")]:
        sec_a2.append(Note(10, beat, 0.5, n(tp), 0.86, -0.16))

    mel_a2 = [
        ("C6", 0.5, 0.98), ("B5", 0.25, 0.90), ("C6", 0.25, 0.92), ("Eb6", 0.5, 1.0), ("G6", 0.5, 1.0),
        ("F6", 0.5, 0.96), ("Eb6", 0.5, 0.94), ("D6", 0.5, 0.94), ("C6", 0.5, 0.92),
        ("Eb6", 0.75, 0.98), ("D6", 0.25, 0.92), ("C6", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("C6", 1.25, 0.96), (None, 0.75),
        # Bb
        ("Bb5", 0.5, 0.96), ("A5", 0.25, 0.90), ("Bb5", 0.25, 0.92), ("D6", 0.5, 0.98), ("F6", 0.5, 1.0),
        ("Eb6", 0.5, 0.96), ("D6", 0.5, 0.94), ("C6", 0.5, 0.92), ("Bb5", 0.5, 0.90),
        ("D6", 0.75, 0.98), ("C6", 0.25, 0.92), ("Bb5", 0.5, 0.94), ("F5", 0.5, 0.90),
        ("Bb5", 1.25, 0.94), (None, 0.75),
        # Ab
        ("Ab5", 0.5, 0.96), ("G5", 0.25, 0.90), ("Ab5", 0.25, 0.92), ("C6", 0.5, 0.98), ("Eb6", 0.5, 1.0),
        ("D6", 0.5, 0.96), ("C6", 0.5, 0.94), ("Bb5", 0.5, 0.92), ("Ab5", 0.5, 0.90),
        ("C6", 0.75, 0.98), ("Bb5", 0.25, 0.92), ("Ab5", 0.5, 0.94), ("G5", 0.5, 0.90),
        ("Ab5", 1.25, 0.94), (None, 0.75),
        # Fm -> G7
        ("F5", 0.5, 0.94), ("Ab5", 0.5, 0.96), ("C6", 0.5, 0.98), ("F6", 0.5, 1.0),
        ("Eb6", 0.5, 0.96), ("D6", 0.5, 0.94), ("C6", 0.5, 0.94), ("Ab5", 0.5, 0.92),
        ("G5", 0.25, 0.94), ("B5", 0.25, 0.94), ("D6", 0.25, 0.96), ("F6", 0.25, 0.98),
        ("G6", 1.0, 1.0), ("F6", 0.5, 0.96), ("D6", 0.5, 0.94), ("B5", 1.0, 0.98),
    ]
    add_piano_melody(sec_a2, 0.0, mel_a2, oct_double=False)
    pat_sec_a2 = PatternSpec(4, "Sec A' - Strings+Celesta", 8, sec_a2, (205, 105, 130))

    # --- Pattern 5: Sec B — Grand Concerto Lift (Eb -> Bb/D -> Cm -> Ab/Bb, 8 bars) ---
    sec_b: list[Note] = []
    piano_lh_alberti(sec_b, 0.0, "Eb3", "Bb3", "G4", 2)
    piano_lh_alberti(sec_b, 8.0, "D3", "Bb3", "F4", 2)
    piano_lh_alberti(sec_b, 16.0, "C3", "G3", "Eb4", 2)
    piano_lh_alberti(sec_b, 24.0, "Ab2", "Eb3", "C4", 1)
    piano_lh_alberti(sec_b, 28.0, "Bb2", "F3", "D4", 1)

    chords_b = [
        (0.0, 8.0, ["Eb4", "G4", "Bb4"]),
        (8.0, 8.0, ["D4", "F4", "Bb4"]),
        (16.0, 8.0, ["C4", "Eb4", "G4"]),
        (24.0, 4.0, ["Ab3", "C4", "Eb4"]),
        (28.0, 4.0, ["Bb3", "D4", "F4"]),
    ]
    for st, dur, chn in chords_b:
        add_chord(sec_b, 6, st, dur - 0.15, chn, vel=0.90, pan=-0.12)
        add_chord(sec_b, 7, st, dur - 0.15, [n(x) - 12 for x in chn], vel=0.64, pan=0.0)  # Stately Pipe Organ bed!
        add_arp(sec_b, 11, st, dur, [n(x) + 12 for x in chn], step=0.25, pattern=[0, 1, 2, 1], vel=0.72, gate=0.80, pan=0.28)
    for beat, tp in [(0.0, "Eb4"), (8.0, "Bb3"), (16.0, "C4"), (24.0, "Ab3"), (28.0, "Bb3")]:
        sec_b.append(Note(10, beat, 0.5, n(tp), 0.88, -0.16))

    # Triumphant Octave Concerto Piano Melody!
    mel_b = [
        # Eb
        ("Bb4", 1.0, 0.98), ("Eb5", 0.5, 0.94), ("G5", 0.5, 0.96), ("Bb5", 1.5, 1.0), ("Ab5", 0.5, 0.94),
        ("G5", 0.5, 0.94), ("F5", 0.5, 0.92), ("Eb5", 0.5, 0.92), ("F5", 0.5, 0.94), ("G5", 1.25, 0.96), (None, 0.75),
        # Bb/D
        ("F5", 1.0, 0.98), ("D5", 0.5, 0.92), ("F5", 0.5, 0.96), ("Bb5", 1.5, 1.0), ("A5", 0.5, 0.94),
        ("G5", 0.5, 0.94), ("F5", 0.5, 0.92), ("Eb5", 0.5, 0.90), ("D5", 0.5, 0.90), ("F5", 1.25, 0.96), (None, 0.75),
        # Cm
        ("G5", 1.0, 1.0), ("Eb5", 0.5, 0.94), ("G5", 0.5, 0.96), ("C6", 1.5, 1.0), ("Bb5", 0.5, 0.94),
        ("Ab5", 0.5, 0.94), ("G5", 0.5, 0.92), ("F5", 0.5, 0.92), ("Eb5", 0.5, 0.90), ("G5", 1.25, 0.96), (None, 0.75),
        # Ab -> Bb
        ("Ab5", 0.5, 0.98), ("G5", 0.5, 0.94), ("Ab5", 0.5, 0.96), ("C6", 0.5, 1.0),
        ("Eb6", 1.0, 1.0), ("C6", 1.0, 0.96),
        ("D6", 0.5, 1.0), ("C6", 0.5, 0.96), ("Bb5", 0.5, 0.96), ("F5", 0.5, 0.92),
        ("Bb5", 1.0, 0.98), ("D6", 1.0, 1.0),
    ]
    add_piano_melody(sec_b, 0.0, mel_b, oct_double=True)
    pat_sec_b = PatternSpec(5, "Sec B - Grand Concerto", 8, sec_b, (250, 200, 75))

    # --- Pattern 6: Sec C — 21-Pipe Organ & Piano Cadenza (Ab -> Fm7 -> Ddim7/G7 -> Cm/G7, 8 bars) ---
    sec_c: list[Note] = []
    piano_lh_alberti(sec_c, 0.0, "Ab2", "Eb3", "C4", 2)
    piano_lh_alberti(sec_c, 8.0, "F2", "C3", "Ab3", 2)
    piano_lh_alberti(sec_c, 16.0, "D2", "Ab2", "F3", 1)
    piano_lh_alberti(sec_c, 20.0, "G2", "D3", "B3", 1)
    piano_lh_alberti(sec_c, 24.0, "C3", "G3", "Eb4", 1)
    piano_lh_alberti(sec_c, 28.0, "G2", "D3", "B3", 1)

    chords_c = [
        (0.0, 8.0, ["Ab3", "C4", "Eb4"]),
        (8.0, 8.0, ["F3", "Ab3", "C4"]),
        (16.0, 4.0, ["D3", "F3", "Ab3", "B3"]),
        (20.0, 4.0, ["G3", "B3", "D4", "F4"]),
        (24.0, 4.0, ["C3", "Eb3", "G3", "C4"]),
        (28.0, 4.0, ["G3", "B3", "D4", "G4"]),
    ]
    for st, dur, chn in chords_c:
        add_chord(sec_c, 6, st, dur - 0.15, chn[:3], vel=0.88, pan=-0.12)
        add_chord(sec_c, 7, st, dur - 0.15, chn, vel=0.74, pan=0.0)  # Monumental Pipe Organ!

    # Virtuoso cascading 16th-note Piano Cadenza + Dramatic Timpani Crescendo!
    cadenza_runs = [
        # Ab (2 bars): cascading classical arpeggio run
        (0.0, ["Eb5", "C5", "Ab4", "Eb5", "Ab5", "C6", "Eb6", "C6", "Ab5", "Eb5", "C5", "Eb5", "Ab5", "C6", "Eb6", "G6"]),
        (4.0, ["F6", "Eb6", "D6", "C6", "Bb5", "Ab5", "G5", "F5", "Eb5", "F5", "G5", "Ab5", "Bb5", "C6", "D6", "Eb6"]),
        # Fm (2 bars)
        (8.0, ["C6", "Ab5", "F5", "C5", "F5", "Ab5", "C6", "F6", "Eb6", "C6", "Ab5", "F5", "Ab5", "C6", "Eb6", "F6"]),
        (12.0, ["G6", "F6", "Eb6", "D6", "C6", "Bb5", "Ab5", "G5", "F5", "G5", "Ab5", "Bb5", "C6", "D6", "Eb6", "C6"]),
        # Ddim7 -> G7 (2 bars): thrilling chromatic climb!
        (16.0, ["D5", "F5", "Ab5", "B5", "D6", "B5", "Ab5", "F5", "Ab5", "B5", "D6", "F6", "Ab6", "F6", "D6", "B5"]),
        (20.0, ["G5", "B5", "D6", "F6", "G6", "F6", "D6", "B5", "G5", "A5", "B5", "C6", "D6", "Eb6", "F6", "G6"]),
        # Cm -> G7 Finale (2 bars)
        (24.0, ["Eb6", "C6", "G5", "Eb5", "G5", "C6", "Eb6", "G6", "F6", "Eb6", "D6", "C6", "B5", "C6", "D6", "Eb6"]),
        (28.0, ["D6", "B5", "G5", "D5", "G5", "B5", "D6", "F6", "G6", "F6", "D6", "B5", "G5", "F5", "D5", "B4"]),
    ]
    for bar_beat, notes_16 in cadenza_runs:
        evs = [(p, 0.25, 0.96 if i % 4 == 0 else 0.86) for i, p in enumerate(notes_16)]
        add_piano_melody(sec_c, bar_beat, evs, oct_double=False)
        # Sparkling Celesta hits on beat 1 and beat 3 of each bar
        sec_c.append(Note(11, bar_beat, 0.9, n(notes_16[0]), 0.84, 0.28))
        sec_c.append(Note(11, bar_beat + 2.0, 0.9, n(notes_16[8]), 0.82, 0.28))

    # Timpani crescendo roll on final bar launching back into Bar 1!
    for i in range(16):
        sec_c.append(Note(10, 28.0 + i * 0.25, 0.22, n("G3"), 0.52 + i * 0.03, -0.16))
    for beat, tp in [(0.0, "Ab3"), (8.0, "F3"), (16.0, "Ab3"), (20.0, "G3"), (24.0, "C4")]:
        sec_c.append(Note(10, beat, 0.6, n(tp), 0.90, -0.16))
    pat_sec_c = PatternSpec(6, "Sec C - Organ+Piano Cadenza", 8, sec_c, (240, 120, 145))

    clips = [
        ClipSpec(1, 0, 4, 1), ClipSpec(1, 4, 4, 1),
        ClipSpec(2, 8, 4, 1), ClipSpec(2, 12, 4, 1),
        ClipSpec(2, 16, 4, 1), ClipSpec(2, 20, 4, 1),
        ClipSpec(2, 24, 4, 1), ClipSpec(2, 28, 4, 1),
        ClipSpec(3, 0, 8, 2), ClipSpec(4, 8, 8, 2),
        ClipSpec(5, 16, 8, 2), ClipSpec(6, 24, 8, 2),
    ]

    return SongSpec(
        title="PinDungeon Daily - Grand Piano",
        bpm=136.0,
        channels=channels,
        patterns=[pat_dr1, pat_dr2, pat_sec_a, pat_sec_a2, pat_sec_b, pat_sec_c],
        clips=clips,
        mixer_tracks=mixer_tracks,
        loop_bars=32,
    )


def main() -> None:
    for slug, fn in [
        ("bgm_templo", build_bgm_templo),
        ("bgm_nocturna", build_bgm_nocturna),
        ("bgm_piano", build_bgm_piano),
    ]:
        song = fn()
        res = render_song_pipeline(song, slug, AUDIO_ROOT, web_music_dir=WEB_MUSIC, target_lufs=-15.5)
        print(f"RENDERED {slug}: {res}")


if __name__ == "__main__":
    main()
