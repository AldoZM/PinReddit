import json
import subprocess

import numpy as np
import pytest

import process_render as pr
import sounds

SR = 48000


@pytest.fixture(autouse=True)
def _only_flipper_up(monkeypatch):
    # the fake renders below only hold the flipper_up bus
    monkeypatch.setattr(pr, "by_project", lambda p: [s for s in sounds.by_project(p) if s.name == "flipper_up"])


def burst(ms=60, db=-5.0, freq=440.0):
    t = np.arange(int(SR * ms / 1000)) / SR
    return (10 ** (db / 20) * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def bursts(n, spacing_s=2.0, lead_s=0.0, ms=60, db=-5.0, channels=1):
    total = int(SR * (lead_s + spacing_s * n))
    x = np.zeros(total, dtype=np.float32)
    b = burst(ms, db)
    for i in range(n):
        start = int(SR * (lead_s + i * spacing_s))
        x[start:start + len(b)] = b
    return np.stack([x] * channels, axis=1)


def test_segments_counts_variations():
    assert len(pr.segments(bursts(3), SR)) == 3
    assert len(pr.segments(bursts(2, spacing_s=0.3), SR)) == 1


def test_trim_starts_at_sound():
    x = np.concatenate([np.zeros((4800, 1), np.float32), bursts(1, spacing_s=0.2)])
    out = pr.trim(x, SR)
    assert abs(out[0, 0]) > 10 ** (-60 / 20)
    assert out[-1, 0] == 0.0
    fade = np.linspace(1.0, 0.0, 240)
    assert np.all(np.abs(out[-240:, 0]) <= fade * np.abs(out).max() + 1e-6)


def test_fit_exact():
    assert len(pr.fit_exact(bursts(1, spacing_s=0.5, ms=500), SR, 0.8)) == 38400
    assert len(pr.fit_exact(bursts(1, spacing_s=1.0, ms=1000), SR, 0.8)) == 38400


def test_close_loop_length_and_seam():
    rng = np.random.default_rng(1)
    x = (rng.standard_normal((SR, 1)) * 0.2).astype(np.float32)
    out = pr.close_loop(x, SR)
    assert len(out) == SR - 7200
    max_step = np.abs(np.diff(x[:, 0])).max()
    assert abs(out[-1, 0] - out[0, 0]) < max_step


def test_level_check():
    assert pr.check_level(2, -5.0) is None
    assert pr.check_level(2, -8.0) is not None
    assert pr.check_level(5, -0.5).startswith("CLIP")
    assert pr.check_level(5, 0.3).startswith("CLIP")


def _touch(path):
    path.write_bytes(b"")
    return path


def test_find_bus_missing_and_duplicate(tmp_path):
    a = tmp_path / "a"
    a.mkdir()
    hit = _touch(a / "mecanica_sfx_flipper_up.wav")
    _touch(a / "sfx_flipper_up_x.wav")
    assert pr.find_bus(a, "flipper_up") == hit
    b = tmp_path / "b"
    b.mkdir()
    hit = _touch(b / "Insert 3 - sfx_flipper_up.wav")
    assert pr.find_bus(b, "flipper_up") == hit
    with pytest.raises(ValueError, match="flipper_up"):
        pr.find_bus(tmp_path, "flipper_up")
    c = tmp_path / "c"
    c.mkdir()
    _touch(c / "sfx_flipper_up.wav")
    _touch(c / "x sfx_flipper_up.wav")
    with pytest.raises(ValueError, match="flipper_up"):
        pr.find_bus(c, "flipper_up")


def _dirs(tmp_path):
    render = tmp_path / "render"
    render.mkdir()
    return render, tmp_path / "masters", tmp_path / "sfx", tmp_path / "sfx" / "sfx_manifest.json"


def test_merged_variations_raise(tmp_path):
    render, masters, sfx, manifest = _dirs(tmp_path)
    pr.write_wav(render / "sfx_flipper_up.wav", bursts(2, channels=2), SR)
    with pytest.raises(ValueError) as err:
        pr.process("mecanica", render, masters, sfx, manifest)
    text = str(err.value)
    assert "flipper_up" in text and "3" in text and "2" in text


@pytest.fixture
def processed(tmp_path):
    render, masters, sfx, manifest = _dirs(tmp_path)
    pr.write_wav(render / "sfx_flipper_up.wav", bursts(3, lead_s=0.5, channels=2), SR)
    warnings = pr.process("mecanica", render, masters, sfx, manifest)
    return warnings, masters, sfx, manifest


def test_process_end_to_end(processed):
    warnings, masters, sfx, manifest = processed
    for i in (1, 2, 3):
        x, sr = pr.read_audio(masters / f"sfx_flipper_up_0{i}.wav")
        assert sr == SR and x.shape[1] == 1
        assert (sfx / f"sfx_flipper_up_0{i}.m4a").exists()
    data = json.loads(manifest.read_text())
    entry = data["sounds"]["flipper_up"]
    assert len(entry["files"]) == 3 and entry["channels"] == 1
    assert warnings == []


def test_m4a_starts_immediately(processed):
    _, _, sfx, _ = processed
    for i in (1, 2, 3):
        assert pr.leading_silence_ms(sfx / f"sfx_flipper_up_0{i}.m4a") <= 5.0


def test_manifest_keeps_other_projects(tmp_path):
    render, masters, sfx, manifest = _dirs(tmp_path)
    sfx.mkdir()
    other = {"project": "espacio", "files": ["sfx_espacio_portal.m4a"], "duration_s": [1.0],
             "peak_db": [-2.0], "channels": 2, "level": 4, "loop": False}
    manifest.write_text(json.dumps({"version": 1, "sounds": {"espacio_portal": other}}))
    pr.write_wav(render / "sfx_flipper_up.wav", bursts(3, channels=2), SR)
    pr.process("mecanica", render, masters, sfx, manifest)
    data = json.loads(manifest.read_text())
    assert data["sounds"]["espacio_portal"] == other
    assert "flipper_up" in data["sounds"]


def test_masters_are_48k_even_from_a_44k_render(tmp_path):
    # FL on a DirectSound device renders at 44.1 kHz; masters must still be 48 kHz
    render, masters, sfx, manifest = _dirs(tmp_path)
    x = bursts(3, lead_s=0.5, channels=2)
    idx = np.linspace(0, len(x) - 1, round(len(x) * 44100 / SR))
    x44 = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
    pr.write_wav(render / "sfx_flipper_up.wav", x44.astype(np.float32), 44100)
    assert pr.process("mecanica", render, masters, sfx, manifest) == []
    for i in (1, 2, 3):
        y, sr = pr.read_audio(masters / f"sfx_flipper_up_0{i}.wav")
        assert sr == 48000
        assert abs(len(y) / sr - 0.060) < 0.005
