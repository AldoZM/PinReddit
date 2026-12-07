import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "musica" / "tools"))
from flp_studio_engine import (  # noqa: E402
    FLEX_BANK, ChannelSpec, ClipSpec, MixerFxSpec, Note, PatternSpec, SongSpec, build_flp, read_flex_bank,
)


def test_bank_has_the_night_city_presets():
    bank = read_flex_bank(FLEX_BANK)
    for name in ("Tenor Sax", "Fretless Bass", "Drum Brush Kit", "Warm Pad", "Vibraphone"):
        meta, state = bank[name]
        assert len(meta) == 52 and len(state) == 2707, name
        assert state[1041:1041 + len(name)] == name.encode(), name


def test_flex_channel_carries_the_preset_state(tmp_path):
    ch = [ChannelSpec("Sax", "flex", "Tenor Sax", 1)]
    song = SongSpec("t", 72, ch, [PatternSpec(1, "p", 1, [Note(0, 0.0, 1.0, 62, 0.8)])], [ClipSpec(1, 0, 1, 1)],
                    [MixerFxSpec(1, "t")], loop_bars=1)
    out = build_flp(song, tmp_path / "t.flp")
    data = out.read_bytes()
    assert read_flex_bank(FLEX_BANK)["Tenor Sax"][1] in data
    assert "FLEX".encode("utf-16-le") in data


def test_playlist_items_use_the_fl_2026_size():
    import struct

    from flp_studio_engine import _encode_playlist_clips

    data = _encode_playlist_clips([ClipSpec(1, 0, 8, 1), ClipSpec(2, 8, 8, 1)])
    assert len(data) == 2 * 88
    pos, _, item = struct.unpack_from("<IHH", data, 88)
    assert (pos, item) == (8 * 384, 20480 + 2)


def test_fl_2026_projects_parse_in_step():
    # FL 2026 writes event 0xAC with 3 bytes; read as a dword it swallowed the tempo and the channels
    from flp_studio_engine import parse_flp

    _, nch, _, events = parse_flp(FLEX_BANK)
    assert [i for i, _ in events].count(64) == nch == 5
    assert (156, 130000) in events  # the bank was saved at 130 BPM


def test_parse_and_write_round_trip(tmp_path):
    from flp_studio_engine import parse_flp, write_flp

    fmt, nch, ppq, events = parse_flp(FLEX_BANK)
    out = tmp_path / "copy.flp"
    write_flp(out, fmt, nch, ppq, events)
    assert out.read_bytes() == FLEX_BANK.read_bytes()


def test_bank_reads_presets_of_any_pack():
    from flp_studio_engine import FLEX_BANK_SYNTH

    meta, state = read_flex_bank(FLEX_BANK_SYNTH)["Chariot Horn"]
    assert len(meta) == 52 and state[16:32] == b"Arksun Cityscape"


def test_flex_channel_finds_presets_in_every_bank(tmp_path):
    from flp_studio_engine import FLEX_BANK_SYNTH

    ch = [ChannelSpec("Brass", "flex", "Chariot Horn", 1), ChannelSpec("Sax", "flex", "Tenor Sax", 2)]
    song = SongSpec("t", 72, ch, [PatternSpec(1, "p", 1, [Note(0, 0.0, 1.0, 62, 0.8)])], [ClipSpec(1, 0, 1, 1)],
                    [MixerFxSpec(1, "t")], loop_bars=1)
    data = build_flp(song, tmp_path / "t.flp").read_bytes()
    assert read_flex_bank(FLEX_BANK_SYNTH)["Chariot Horn"][1] in data
    assert read_flex_bank(FLEX_BANK)["Tenor Sax"][1] in data


def test_neon_bank_is_one_of_the_banks():
    from flp_studio_engine import FLEX_BANK_NEON, FLEX_BANKS, flex_presets

    assert FLEX_BANK_NEON in FLEX_BANKS
    assert flex_presets()["808 Astronomic"][1][16:25] == b"Core 808s"
