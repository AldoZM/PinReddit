"""Crypt Table (bgm_gemini) with FLEX: gothic baroque metal, 134 BPM, E harmonic minor, 32 bars (57.3 s).

Same melodies, harmony and form as the Sytrus version in compose_batch1.py (build_bgm_gemini), played by
licensed FLEX presets instead of Sytrus (in trial in Aldo's FL), plus two new layers:
  - a distortion guitar doubling the galloping bass with power chords (the "metal" half of the style)
  - timpani on every chord change
Sytrus presets did not sound at the written key (bass and brass an octave down, the lead an octave up); every
FLEX preset here sounds at the written key, so those channels are moved to keep the old register.
  A   crypt main       lead over the gallop, organ chords and harpsichord sixteenths
  A'  crypt choir      choir and organ, the lead answers
  B   vault brass      brass anthem, the lead doubles the top
  C   toccata          organ toccata, the lead doubles the climax, the bass climbs back to E
Presets: flex_bank_main.flp (organ, harpsichord, choir, timpani), flex_bank_jungle.flp (brass) and
flex_bank_crypt.flp (guitars, synth bass; make_flex_bank_crypt.py).

Usage: python compose_crypt_table.py          (renders the loop, writes masters_wav/bgm_gemini.wav)
       python compose_crypt_table.py --web    (also encodes the game files)
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from compose_batch1 import build_bgm_gemini
from flp_studio_engine import ChannelSpec, MixerFxSpec, Note, SongSpec, render_song_pipeline

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"
REVERB = r"Plugin presets\Effects\Fruity Reeverb 2"
DRUMS = r"Packs\Drums"

# channel indexes of the old song, plus the two new layers
KICK, SNARE, HAT, RIDE, CRASH, BASS, ORGAN, HARPSI, LEAD, CHOIR, BRASS, GUITAR, TIMPANI = range(13)
# semitones that keep each channel in the register the Sytrus version sounded in
SHIFT = {BASS: -12, LEAD: 12, BRASS: -12}
# sections in which the timpani marks chord changes (pattern index -> chord starts in beats)
TIMPANI_AT = {3: (0, 8, 16, 24), 4: (0, 8, 16, 24, 28), 5: (0, 8, 16, 24, 28), 6: (0, 8, 16, 20, 24)}


def channels() -> list[ChannelSpec]:
    return [
        ChannelSpec("Crypt Kick", "sampler", rf"{DRUMS}\Kicks\FPC 1 Kick.wav", 1, volume=0.61, color=(190, 50, 65), is_drum=True, drum_midi_note=36),
        ChannelSpec("Crypt Snare", "sampler", rf"{DRUMS}\Snares\Alum Snare 1.wav", 2, volume=0.87, color=(215, 95, 55), is_drum=True, drum_midi_note=38),
        ChannelSpec("Crypt Hat", "sampler", rf"{DRUMS}\Hats\AMX CH 1.wav", 3, volume=0.91, pan=-0.20, color=(180, 175, 110), is_drum=True, drum_midi_note=42),
        ChannelSpec("Crypt Ride", "sampler", rf"{DRUMS}\Cymbals\Ekit Cymbal 1.wav", 3, volume=0.45, pan=0.24, color=(205, 195, 130), is_drum=True, drum_midi_note=51),
        ChannelSpec("Crypt Crash", "sampler", rf"{DRUMS}\Cymbals\909 Crash.wav", 3, volume=0.71, pan=-0.22, color=(230, 210, 140), is_drum=True, drum_midi_note=49),
        ChannelSpec("Bass", "flex", "Synth Bass 2", 4, volume=0.46, color=(125, 45, 185), gm_program=39),
        ChannelSpec("Organ", "flex", "Church Org.1", 5, volume=0.73, pan=-0.12, color=(170, 70, 210), gm_program=19),
        ChannelSpec("Harpsichord", "flex", "Harpsichord", 6, volume=0.91, pan=0.28, color=(215, 145, 240), gm_program=6),
        ChannelSpec("Lead Guitar", "flex", "Overdriven Guitar", 7, volume=0.65, pan=0.04, color=(240, 80, 120), gm_program=29),
        ChannelSpec("Choir", "flex", "Choir Aahs", 8, volume=0.54, pan=-0.16, color=(100, 130, 220), gm_program=52),
        ChannelSpec("Brass", "flex", "Brass Section 1", 9, volume=0.70, pan=0.14, color=(245, 185, 65), gm_program=61),
        ChannelSpec("Rhythm Guitar", "flex", "Distortion Guitar", 10, volume=0.81, pan=-0.3, color=(200, 60, 60), gm_program=30),
        ChannelSpec("Timpani", "flex", "Timpani", 11, volume=0.46, color=(120, 70, 50), gm_program=47),
    ]


def mixer() -> list[MixerFxSpec]:
    return [
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[rf"{REVERB}\Drum Room.fst"]),
        MixerFxSpec(3, "Cymbals"),
        MixerFxSpec(4, "Bass"),
        MixerFxSpec(5, "Organ", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(6, "Harpsichord", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(7, "Lead", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(8, "Choir", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
        MixerFxSpec(9, "Brass", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(10, "Rhythm Guitar", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(11, "Timpani", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
    ]


def build_crypt_table() -> SongSpec:
    old = build_bgm_gemini()
    for pat in old.patterns:
        extra: list[Note] = []
        for x in pat.notes:
            x.midi += SHIFT.get(x.channel, 0)
            if x.channel == BASS:
                # palm-muted power chord on every bass note, in the guitar's low range (E2 up)
                root = x.midi if x.midi >= 40 else x.midi + 12
                for iv in (0, 7, 12):
                    extra.append(Note(GUITAR, x.beat, x.duration * 0.85, root + iv, x.velocity * 0.9, -0.3))
        bass_at = {round(x.beat, 3): x.midi for x in pat.notes if x.channel == BASS}
        for beat in TIMPANI_AT.get(pat.index, ()):
            root = bass_at.get(float(beat))
            if root is not None:
                extra.append(Note(TIMPANI, float(beat), 1.5, root + 12, 0.85))
        pat.notes.extend(extra)
    return SongSpec("Crypt Table (gothic baroque metal, FLEX)", old.bpm, channels(), old.patterns, old.clips,
                    mixer(), loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    res = render_song_pipeline(build_crypt_table(), "bgm_gemini", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
