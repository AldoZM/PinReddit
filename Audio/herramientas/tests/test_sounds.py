from collections import Counter

from gen_midi import layer_events, playlist_positions
from midi import BAR
from sounds import SOUNDS, Layer, Note, Sound

UNLOCKED = {"3x Osc", "Fruity DX10", "Fruit Kick", "FLEX"}


def test_names_unique():
    counts = Counter(s.name for s in SOUNDS)
    assert [n for n, c in counts.items() if c > 1] == []


def test_variation_arrays_match():
    for s in SOUNDS:
        for layer in s.layers:
            assert len(layer.offsets_ms) == len(layer.vels) == s.variations, (s.name, layer.name)


def test_tail_fits_slot():
    for s in SOUNDS:
        assert s.max_s <= s.bars * 2.0 - 0.6, s.name


def test_long_sounds_use_two_bars():
    for s in SOUNDS:
        if s.max_s > 1.0:
            assert s.bars >= 2, s.name


def test_exact_only_single():
    for s in SOUNDS:
        if s.exact_s is not None:
            assert s.variations == 1 and s.exact_s <= s.max_s, s.name


def test_levels_valid():
    for s in SOUNDS:
        assert 1 <= s.level <= 5, s.name


def test_inserts_fit():
    per_project = Counter()
    for s in SOUNDS:
        per_project[s.project] += len(s.layers) + 1
    for project, inserts in per_project.items():
        assert inserts <= 125, project


def test_only_unlocked_plugins():
    for s in SOUNDS:
        for layer in s.layers:
            assert layer.plugin in UNLOCKED, (s.name, layer.name, layer.plugin)


def _sound(name, variations, bars, offsets):
    layer = Layer("a", "3x Osc", (Note(60, 0, 10, 1.0),), offsets, (1.0,) * variations)
    return Sound(name, "test", 1, 2, False, variations, bars, 0.1, (layer,))


def test_layer_events_offsets():
    s = _sound("t", 3, 1, (0, 1, 3))
    starts = [e[1] for e in layer_events(s, s.layers[0])]
    assert starts == [0, BAR + 1, 2 * BAR + 3]


def test_playlist_positions(monkeypatch):
    import gen_midi

    a = _sound("a", 3, 1, (0, 0, 0))
    b = _sound("b", 1, 2, (0,))
    monkeypatch.setattr(gen_midi, "by_project", lambda p: [a, b])
    assert playlist_positions("test") == [("a", 1), ("b", 5)]


BLOCK1 = ["flipper_up", "flipper_down", "plunger_tick", "plunger_release_soft", "plunger_release_hard",
          "bumper_mech", "sling", "target_mech", "drain", "game_over"]


def test_block1_catalog_order_and_inserts():
    from sounds import by_project
    mec = [s for s in by_project("mecanica") if s.block == 1]
    assert [s.name for s in mec] == BLOCK1
    assert sum(len(s.layers) + 1 for s in mec) == 30           # 20 layers + 10 buses
    assert sum(s.variations for s in mec) == 18                 # 18 files in block 1


def test_block1_only_game_over_is_stereo():
    from sounds import by_project
    assert [s.name for s in by_project("mecanica") if s.stereo and s.block == 1] == ["game_over"]


BLOCK2 = ["plunger_max", "rail_in", "rail_loop", "rail_back", "rail_out", "lock_in", "lock_fire", "kickout_in",
          "kickout_fire", "valla_save", "valla_break", "knocker", "skill_shot", "new_record", "ball_serve"]


def test_block2_catalog_follows_block1():
    from sounds import by_project
    mec = by_project("mecanica")
    assert [s.name for s in mec] == BLOCK1 + BLOCK2
    b2 = [s for s in mec if s.block == 2]
    assert sum(len(s.layers) for s in b2) == 31
    assert sum(s.variations for s in b2) == 15                  # one file per sound
    assert [s.name for s in b2 if s.stereo] == ["skill_shot", "new_record"]


def test_block2_lock_and_kickout_have_exact_length():
    from sounds import by_project
    exact = {s.name: s.exact_s for s in by_project("mecanica") if s.exact_s is not None}
    assert exact == {"lock_in": 0.80, "kickout_in": 0.90}


def test_block2_rail_loop_is_the_only_loop():
    from sounds import by_project
    assert [s.name for s in by_project("mecanica") if s.loop] == ["rail_loop"]


def test_interfaz_has_only_combo_pop():
    from sounds import by_project
    ui = by_project("interfaz")
    assert [s.name for s in ui] == ["combo_pop"]
    pop = ui[0]
    assert (pop.variations, pop.level, pop.stereo, pop.loop) == (3, 3, False, False)
    assert [l.plugin for l in pop.layers] == ["Fruit Kick", "3x Osc"]
    assert pop.max_s <= 0.08
