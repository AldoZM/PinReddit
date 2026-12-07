import struct

from build_menu_sfx import MECANICA, SOURCE, channel_index, menu_events, sound_notes
from sounds import by_project

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "musica" / "tools"))
from flp_studio_engine import parse_flp  # noqa: E402


def test_menu_sounds_use_existing_channels():
    _, _, _, events = parse_flp(MECANICA)
    names = [s.name for s in by_project("menu")]
    assert sorted(names) == ["ui_back", "ui_ball_select", "ui_confirm", "ui_move"]
    for s in by_project("menu"):
        for layer in s.layers:
            assert channel_index(events, SOURCE[(s.name, layer.name)]) >= 0, (s.name, layer.name)


def test_menu_flp_keeps_one_pattern():
    _, _, ppq, events = parse_flp(MECANICA)
    sound = next(s for s in by_project("menu") if s.name == "ui_confirm")
    notes = sound_notes(events, sound, ppq)
    out = menu_events(events, notes)
    pats = [v for i, v in out if i == 224]
    assert len(pats) == 1 and len(pats[0]) == 24 * len(notes)
    # first note record: channel and key as asked
    pos, _, ch, _, key = struct.unpack("<IHHIB", pats[0][:13])
    assert (pos, ch, key) == (notes[0][1], notes[0][0], notes[0][3])
    plays = [v for i, v in out if i == 233]
    assert len(plays) == 1 and len(plays[0]) == 88
    pos, _, item = struct.unpack("<IHH", plays[0][:8])
    assert pos == 0 and item == 20480 + 2  # pattern 2 holds the notes
