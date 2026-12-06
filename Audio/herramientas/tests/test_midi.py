from midi import TPQ, ms_to_ticks, track_bytes, write_mid


def test_ms_to_ticks():
    assert ms_to_ticks(15) == 14
    assert ms_to_ticks(0) == 0
    assert ms_to_ticks(1000) == 960


def test_track_roundtrip():
    data = track_bytes([(60, 0, 100, 100)], "x")
    assert data.startswith(b"MTrk")
    assert bytes([0x90, 60, 100]) in data
    assert bytes([0x80, 60, 0]) in data
    assert b"\xff\x51\x03" + (500000).to_bytes(3, "big") in data


def test_write_mid_header(tmp_path):
    path = tmp_path / "a.mid"
    write_mid(path, [track_bytes([(60, 0, 10, 90)], "a"), track_bytes([], "b", bpm=None)])
    raw = path.read_bytes()
    assert raw[:4] == b"MThd"
    assert int.from_bytes(raw[8:10], "big") == 1
    assert int.from_bytes(raw[10:12], "big") == 2
    assert int.from_bytes(raw[12:14], "big") == TPQ == 480
