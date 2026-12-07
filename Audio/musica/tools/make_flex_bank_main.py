"""Builds flp/flex_bank_main.flp (the FLEX presets of the Main Theme) without opening FL.

Church Org.1, Celeste, Pizzcato Strings and Timpani are the real states Aldo loaded by hand in bgm_piano.flp
(their own knobs). The rest are clones of "Warm Pad" with the name changed: FLEX loads the sound by name
(see make_flex_bank_jungle.py). Checked against an unknown name on 2026-12-07: Tuba, Bassoon, Harpsichord,
Music Box, Oboe and Contrabass exist; Glockenspiel and Clarinet do NOT (they fall back to the default sound).

Usage: python make_flex_bank_main.py
"""

from __future__ import annotations

import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import flp_studio_engine as E
from flp_studio_engine import ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec
from make_flex_bank_jungle import BASE, clone

FROM_PIANO = ["Church Org.1", "Celeste", "Pizzcato Strings", "Timpani"]
CLONED = ["Tuba", "Bassoon", "Harpsichord", "Music Box", "Oboe", "Contrabass", "Choir Aahs", "Strings 1"]


def main() -> pathlib.Path:
    piano = E.read_flex_bank(E.FLEX_BANK.with_name("bgm_piano.flp"))
    base = E.read_flex_bank(E.FLEX_BANK)[BASE]
    states = {nm: piano[nm] for nm in FROM_PIANO}
    states.update({nm: clone(base, nm) for nm in CLONED})
    E.flex_presets = lambda: states  # only for this build
    names = FROM_PIANO + CLONED
    channels = [ChannelSpec(nm, "flex", nm, 1) for nm in names]
    song = SongSpec("FLEX bank: Main Theme", 120, channels, [PatternSpec(1, "bank", 1, [Note(0, 0.0, 1.0, 60, 0.0)])],
                    [ClipSpec(1, 0, 1, 1)], [MixerFxSpec(0, "Master")], loop_bars=1)
    out = E.build_flp(song, E.FLEX_BANK_MAIN, double_for_seamless_render=False)
    got = sorted(E.read_flex_bank(out))
    assert got == sorted(names), got
    return out


if __name__ == "__main__":
    print(main())
