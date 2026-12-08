"""Space Station (bgm_espacio) with FLEX: retro cosmic sci-fi, 132 BPM, C minor / Eb major, 32 bars (58.2 s).

Same melodies, harmony and form as the Sytrus version in compose_batch2.py (build_bgm_espacio), played by
licensed FLEX presets instead of Sytrus (in trial in Aldo's FL), plus one new layer: a theremin that sings the
long notes of the lead an octave under it in the last two sections (the 1950s flying-saucer color).
Sytrus presets did not sound at the written key (bass and pad an octave down, bells and lead an octave up);
every FLEX preset here sounds at the written key, so those channels are moved to keep the old register.
  A   orbital launch   lead, pluck arpeggio, bell answers
  A'  nebula           the pad comes in under the same hook
  B   hyperspace       lift to Eb major, synth brass stabs, bell octaves
  C   wormhole         dorian turn, brass punches, back to G7 and the loop
Presets: flex_bank_synth.flp (lead, pad, brass, theremin), flex_bank_neon.flp (pluck, voices) and the General
Midi ones in flex_bank_main.flp / flex_bank_crypt.flp (celeste, synth bass).

Usage: python compose_space_station.py          (renders the loop, writes masters_wav/bgm_espacio.wav)
       python compose_space_station.py --web    (also encodes the game files)
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from compose_batch2 import build_bgm_espacio
from flp_studio_engine import ChannelSpec, MixerFxSpec, Note, SongSpec, render_song_pipeline

AUDIO_ROOT = TOOLS_DIR.parent
WEB_MUSIC = AUDIO_ROOT.parent.parent / "pindungeon-daily" / "public" / "assets" / "music"
REVERB = r"Plugin presets\Effects\Fruity Reeverb 2"
DRUMS = r"Packs\Drums"

KICK, SNARE, HAT, OPEN_HAT, CRASH, BASS, ARP, BELLS, PAD, LEAD, BRASS, THEREMIN, VOICES = range(13)
# semitones that keep each channel in the register the Sytrus version sounded in
SHIFT = {BASS: -12, BELLS: 12, PAD: -12, LEAD: 12, BRASS: -12}
THEREMIN_IN = (5, 6)  # pattern indexes of sections B and C
VOICES_IN = (5, 6)


def channels() -> list[ChannelSpec]:
    return [
        ChannelSpec("Kick 909", "sampler", rf"{DRUMS}\Kicks\909 Kick.wav", 1, volume=0.43, color=(70, 150, 245), is_drum=True, drum_midi_note=36),
        ChannelSpec("Snare 909", "sampler", rf"{DRUMS}\Snares\909 Snare.wav", 2, volume=0.43, color=(105, 185, 250), is_drum=True, drum_midi_note=38),
        ChannelSpec("Hat 909 CH", "sampler", rf"{DRUMS}\Hats\909 CH 1.wav", 3, volume=0.49, pan=-0.22, color=(140, 225, 255), is_drum=True, drum_midi_note=42),
        ChannelSpec("Hat 909 OH", "sampler", rf"{DRUMS}\Hats\909 OH.wav", 3, volume=0.54, pan=0.22, color=(180, 240, 255), is_drum=True, drum_midi_note=46),
        ChannelSpec("Crash 909", "sampler", rf"{DRUMS}\Cymbals\909 Crash.wav", 3, volume=0.47, pan=-0.18, color=(220, 245, 255), is_drum=True, drum_midi_note=49),
        ChannelSpec("Bass", "flex", "Synth Bass 1", 4, volume=0.37, color=(65, 95, 235), gm_program=38),
        ChannelSpec("Arp", "flex", "Laser Harp", 5, volume=0.33, pan=-0.28, color=(60, 235, 200), gm_program=81),
        ChannelSpec("Bells", "flex", "Celeste", 6, volume=0.31, pan=0.28, color=(180, 230, 255), gm_program=8),
        ChannelSpec("Pad", "flex", "PAD Deep Space", 7, volume=0.50, pan=-0.10, color=(135, 110, 240), gm_program=91),
        ChannelSpec("Lead", "flex", "Dystopian Lead", 8, volume=1.00, pan=0.04, color=(255, 230, 95), gm_program=80),
        ChannelSpec("Brass", "flex", "Synth Brass 2", 9, volume=0.50, pan=0.16, color=(250, 150, 85), gm_program=62),
        ChannelSpec("Theremin", "flex", "Theremax Hand", 10, volume=0.37, pan=-0.05, color=(250, 185, 65), gm_program=81),
        ChannelSpec("Voices", "flex", "Space Voice", 11, volume=0.23, pan=0.1, color=(255, 180, 120), gm_program=92),
    ]


def mixer() -> list[MixerFxSpec]:
    return [
        MixerFxSpec(0, "Master", fx_presets=[r"Plugin presets\Effects\Maximus\Mastering\Transparent.fst"]),
        MixerFxSpec(1, "Kick"),
        MixerFxSpec(2, "Snare", fx_presets=[rf"{REVERB}\Drum Room.fst"]),
        MixerFxSpec(3, "Hats"),
        MixerFxSpec(4, "Bass"),
        MixerFxSpec(5, "Arp", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(6, "Bells", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(7, "Pad", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(8, "Lead", fx_presets=[rf"{REVERB}\Small Studio.fst"]),
        MixerFxSpec(9, "Brass", fx_presets=[rf"{REVERB}\The Venue.fst"]),
        MixerFxSpec(10, "Theremin", fx_presets=[rf"{REVERB}\Large Hall.fst"]),
        MixerFxSpec(11, "Voices", fx_presets=[rf"{REVERB}\Cathedral.fst"]),
    ]


def build_space_station() -> SongSpec:
    old = build_bgm_espacio()
    for pat in old.patterns:
        extra: list[Note] = []
        for x in pat.notes:
            x.midi += SHIFT.get(x.channel, 0)
            if pat.index in THEREMIN_IN and x.channel == LEAD and x.duration >= 0.9:
                # the theremin only takes the long notes, an octave under the lead
                extra.append(Note(THEREMIN, x.beat, x.duration * 1.1, x.midi - 12, x.velocity * 0.85))
            if pat.index in VOICES_IN and x.channel == PAD:
                extra.append(Note(VOICES, x.beat, x.duration, x.midi, x.velocity * 0.8))
        pat.notes.extend(extra)
    return SongSpec("Space Station (retro cosmic sci-fi, FLEX)", old.bpm, channels(), old.patterns, old.clips,
                    mixer(), loop_bars=32)


if __name__ == "__main__":
    web = "--web" in sys.argv
    res = render_song_pipeline(build_space_station(), "bgm_espacio", AUDIO_ROOT,
                               web_music_dir=WEB_MUSIC if web else None, target_lufs=-15.5)
    print(res)
