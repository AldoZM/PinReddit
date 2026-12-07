"""Builds flp/flex_bank_jungle.flp (the FLEX presets of Jungle Temple) without opening FL.

FLEX loads a preset's sound by the name stored in its state, so each preset here is the General Midi Library
"Warm Pad" state with the name changed. Tested on 2026-12-07 with renders: an unknown name falls back to
FLEX's default sound, the names below load their own instrument. The knobs (envelope and macros) stay the
ones of Warm Pad; the instrument's own decay still shows (marimba and taiko short, flute and choir held).
Names that do NOT exist in the pack: "Brass Section", "Strings", "String Ensemble 1", "Brass 1".

Usage: python make_flex_bank_jungle.py
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import flp_studio_engine as E
from flp_studio_engine import ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec

NAMES = ["Marimba", "Steel Drums", "Pan Flute", "Kalimba", "Slap Bass 1", "Brass Section 1", "Strings 1",
         "Choir Aahs", "Taiko", "Trumpet", "French Horns"]
BASE = "Warm Pad"


def clone(state: tuple[bytes, bytes], name: str) -> tuple[bytes, bytes]:
    meta, s = state
    raw = name.encode("utf-8")
    assert len(raw) < 64
    return meta, s[:E._FLEX_NAME_AT] + raw + bytes(64 - len(raw)) + s[E._FLEX_NAME_AT + 64:]


def main() -> pathlib.Path:
    bank = E.read_flex_bank(E.FLEX_BANK)
    clones = {nm: clone(bank[BASE], nm) for nm in NAMES}
    E.flex_presets = lambda: clones  # only for this build
    channels = [ChannelSpec(nm, "flex", nm, 1) for nm in NAMES]
    notes = [Note(0, 0.0, 1.0, 60, 0.0)]
    song = SongSpec("FLEX bank: Jungle Temple", 120, channels, [PatternSpec(1, "bank", 1, notes)],
                    [ClipSpec(1, 0, 1, 1)], [MixerFxSpec(0, "Master")], loop_bars=1)
    out = E.build_flp(song, E.FLEX_BANK_JUNGLE, double_for_seamless_render=False)
    got = sorted(E.read_flex_bank(out))
    assert got == sorted(NAMES), got
    return out


if __name__ == "__main__":
    print(main())
