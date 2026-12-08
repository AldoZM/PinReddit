"""Builds flp/flex_bank_crypt.flp (the extra FLEX presets of Crypt Table and Space Station) without opening FL.

Same trick as make_flex_bank_jungle.py: the General Midi Library "Warm Pad" state with the name changed, FLEX
loads the sound by name. Checked on 2026-12-07 against an unknown name: Distortion Guitar, Overdriven Guitar,
Synth Bass 1, Synth Bass 2 and Reed Organ exist; "DistortionGt", "OverdriveGt" and "Distortion Gt" do NOT.

Usage: python make_flex_bank_crypt.py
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

NAMES = ["Distortion Guitar", "Overdriven Guitar", "Synth Bass 1", "Synth Bass 2", "Reed Organ"]


def main() -> pathlib.Path:
    base = E.read_flex_bank(E.FLEX_BANK)[BASE]
    clones = {nm: clone(base, nm) for nm in NAMES}
    E.flex_presets = lambda: clones  # only for this build
    channels = [ChannelSpec(nm, "flex", nm, 1) for nm in NAMES]
    song = SongSpec("FLEX bank: Crypt Table", 120, channels, [PatternSpec(1, "bank", 1, [Note(0, 0.0, 1.0, 60, 0.0)])],
                    [ClipSpec(1, 0, 1, 1)], [MixerFxSpec(0, "Master")], loop_bars=1)
    out = E.build_flp(song, E.FLEX_BANK_CRYPT, double_for_seamless_render=False)
    got = sorted(E.read_flex_bank(out))
    assert got == sorted(NAMES), got
    return out


if __name__ == "__main__":
    print(main())
