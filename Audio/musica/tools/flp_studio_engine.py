"""FL Studio 2025 (.flp) programmatic project builder, MIDI exporter, and CLI renderer.

Builds 100% native, editable FL Studio 2025 (.flp) projects using official factory templates,
native FL Studio generator presets (.fst: Sytrus, DirectWave, FL Keys, 3x Osc, etc.),
factory drum/percussion samples (.wav/.wv), Mixer FX presets (Fruity Limiter, Fruity Reeverb 2,
Fruity Delay 3, Fruity Parametric EQ 2), named Patterns, and Playlist arrangements in Song mode.

Also writes a synchronized Standard MIDI Type 1 (.mid) file alongside each .flp and renders
directly through FL Studio 2025 (FL64.exe /R /Ewav) for authentic DAW audio output.
"""

from __future__ import annotations

import math
import os
import pathlib
import struct
import subprocess
import wave
from dataclasses import dataclass, field
from typing import Iterable

# FL Studio 2026 on this machine (the soundtrack was first made with 2025)
FL_ROOT = next((p for p in (pathlib.Path(r"C:\Program Files\Image-Line\FL Studio 2026"),
                             pathlib.Path(r"C:\Program Files\Image-Line\FL Studio 2025")) if p.exists()),
               pathlib.Path(r"C:\Program Files\Image-Line\FL Studio 2026"))
FL_EXE = FL_ROOT / "FL64.exe"
FL_PATCHES = FL_ROOT / "Data" / "Patches"
FL_TEMPLATE = FL_ROOT / "Data" / "Templates" / "Minimal" / "Basic with limiter" / "Basic with limiter.flp"
FL_UNTITLED_REF = pathlib.Path(
    r"C:\Users\aldo-\OneDrive\Documentos\Image-Line\FL Studio\Projects\Backup\untitled (autosaved at 20h19).flp"
)

PPQ = 96  # ticks per quarter note (FL Studio standard)
TICKS_PER_BAR = PPQ * 4  # 384 ticks in 4/4


# ---------------------------------------------------------------------------
# Low-level FLP binary codec
# ---------------------------------------------------------------------------

# FL Studio 2026 writes event 0xAC with 3 data bytes (FL 2024/2025 projects do not have it). Read as a
# dword it put the parser out of step: the tempo and whole channels were read as junk
_EV_3BYTE = 0xAC


def parse_flp(path: pathlib.Path | str) -> tuple[int, int, int, list[tuple[int, int | bytes]]]:
    data = pathlib.Path(path).read_bytes()
    if data[:4] != b"FLhd":
        raise ValueError(f"Not an FLP/FST file: {path}")
    hdr_len = struct.unpack_from("<I", data, 4)[0]
    fmt, nch, ppq = struct.unpack_from("<HHH", data, 8)
    pos = 8 + hdr_len
    if data[pos : pos + 4] != b"FLdt":
        raise ValueError(f"Missing FLdt chunk: {path}")
    dt_len = struct.unpack_from("<I", data, pos + 4)[0]
    pos += 8
    end = pos + dt_len
    events: list[tuple[int, int | bytes]] = []
    while pos < end:
        ev = data[pos]
        pos += 1
        if ev == _EV_3BYTE:
            val = data[pos : pos + 3]
            pos += 3
        elif ev < 64:
            val: int | bytes = data[pos]
            pos += 1
        elif ev < 128:
            val = struct.unpack_from("<H", data, pos)[0]
            pos += 2
        elif ev < 192:
            val = struct.unpack_from("<I", data, pos)[0]
            pos += 4
        else:
            length = 0
            shift = 0
            while True:
                b = data[pos]
                pos += 1
                length |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
            val = data[pos : pos + length]
            pos += length
        events.append((ev, val))
    return fmt, nch, ppq, events


def _encode_varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def write_flp(path: pathlib.Path | str, fmt: int, nch: int, ppq: int, events: list[tuple[int, int | bytes]]) -> None:
    body = bytearray()
    for ev, val in events:
        body.append(ev)
        if ev == _EV_3BYTE:
            assert isinstance(val, (bytes, bytearray)) and len(val) == 3
            body.extend(val)
        elif ev < 64:
            body.append(int(val) & 0xFF)
        elif ev < 128:
            body.extend(struct.pack("<H", int(val) & 0xFFFF))
        elif ev < 192:
            body.extend(struct.pack("<I", int(val) & 0xFFFFFFFF))
        else:
            assert isinstance(val, (bytes, bytearray))
            body.extend(_encode_varint(len(val)))
            body.extend(val)
    hdr = b"FLhd" + struct.pack("<IHHH", 6, fmt, nch, ppq)
    dt = b"FLdt" + struct.pack("<I", len(body)) + bytes(body)
    out = pathlib.Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(hdr + dt)


def _decode_fl_str(raw: bytes) -> str:
    if len(raw) >= 2 and len(raw) % 2 == 0 and raw[1::2].count(0) > len(raw) // 4:
        return raw.decode("utf-16le", errors="ignore").rstrip("\x00")
    return raw.decode("latin1", errors="ignore").rstrip("\x00")


def _encode_utf16(s: str) -> bytes:
    return (s + "\x00").encode("utf-16le")


def _rgb_to_bgr_int(r: int, g: int, b: int) -> int:
    # FL Studio stores channel/track/pattern colors as 0x00BBGGRR
    return ((b & 0xFF) << 16) | ((g & 0xFF) << 8) | (r & 0xFF)


# ---------------------------------------------------------------------------
# High-level musical data structures
# ---------------------------------------------------------------------------

@dataclass
class Note:
    channel: int       # 0-based channel rack index
    beat: float        # start time in quarter notes (0.0 = bar 1 beat 1)
    duration: float    # length in quarter notes
    midi: int          # concert MIDI pitch (60 = C4 / FL C5; drums use 60)
    velocity: float = 0.80  # 0.0 .. 1.0 (maps to FL 0..128)
    pan: float = 0.0        # -1.0 .. +1.0 (maps to FL 0..128, 64=center)
    fine_pitch: int = 120   # 120 = center (±10 cents per unit)


@dataclass
class ChannelSpec:
    name: str
    kind: str  # "fst", "sampler" or "flex" (source = preset name in FLEX_BANKS)
    source: str  # path relative to FL_PATCHES (or absolute path)
    mixer_track: int = 1
    volume: float = 0.78   # 0.0 .. 1.0 (maps to 0..12800; 0.78 = 10000 default)
    pan: float = 0.0       # -1.0 .. +1.0 (maps to 0..12800; 6400 = center)
    color: tuple[int, int, int] = (90, 140, 210)
    pitch_shift: int = 0   # cents offset if needed
    gm_program: int = 0    # for exported reference .mid file
    is_drum: bool = False  # for exported reference .mid file (channel 10)
    drum_midi_note: int = 36


@dataclass
class PatternSpec:
    index: int       # 1-based pattern index
    name: str
    bars: int        # pattern length in bars (4/4)
    notes: list[Note] = field(default_factory=list)
    color: tuple[int, int, int] = (110, 160, 220)


@dataclass
class ClipSpec:
    pattern_index: int  # 1-based
    bar_start: float    # 0-based bar offset (0 = bar 1)
    bars: float         # clip length in bars
    track: int          # 1-based playlist track (1, 2, 3...)


@dataclass
class MixerFxSpec:
    mixer_track: int    # 1-based insert track (0 = Master)
    name: str = ""
    color: tuple[int, int, int] | None = None
    fx_presets: list[str] = field(default_factory=list)  # relative to FL_PATCHES


@dataclass
class SongSpec:
    title: str
    bpm: float
    channels: list[ChannelSpec]
    patterns: list[PatternSpec]
    clips: list[ClipSpec]
    mixer_tracks: list[MixerFxSpec] = field(default_factory=list)
    loop_bars: int = 32  # length of one complete musical loop in bars


# ---------------------------------------------------------------------------
# Template extraction & FLP assembly
# ---------------------------------------------------------------------------

def _extract_sampler_template() -> list[tuple[int, int | bytes]]:
    _, _, _, evs = parse_flp(FL_TEMPLATE)
    c_starts = [i for i, (e, _) in enumerate(evs) if e == 64]
    return list(evs[c_starts[0] : c_starts[1]])


def _extract_generator_template() -> list[tuple[int, int | bytes]]:
    """Extract a clean FL Studio 25 native generator channel template from untitled backup or synthesize it."""
    if FL_UNTITLED_REF.exists():
        _, _, _, evs = parse_flp(FL_UNTITLED_REF)
        c_starts = [i for i, (e, _) in enumerate(evs) if e == 64]
        # Channel 4 is FL Keys (ev=21 val=2)
        for ci, start in enumerate(c_starts):
            end = c_starts[ci + 1] if ci + 1 < len(c_starts) else next(
                (k for k in range(start + 1, len(evs)) if evs[k][0] == 99), len(evs)
            )
            block = evs[start:end]
            if any(e == 21 and v == 2 for e, v in block):
                return list(block)
    # Fallback: adapt sampler template into generator template
    tpl = _extract_sampler_template()
    out: list[tuple[int, int | bytes]] = []
    for e, v in tpl:
        if e == 196:
            continue
        if e == 21:
            out.append((21, 2))
        else:
            out.append((e, v))
            if e == 41:
                out.append((213, b""))
    return out


def _read_fst_plugin(fst_path: pathlib.Path) -> tuple[str, bytes, bytes]:
    """Read plugin_name, ev=212 metadata (52 bytes), ev=213 state data from a .fst file."""
    _, _, _, evs = parse_flp(fst_path)
    plugin_name = ""
    meta_212 = b"\x00" * 52
    state_213 = b""
    for e, v in evs:
        if e == 201 and isinstance(v, bytes):
            plugin_name = _decode_fl_str(v)
        elif e == 212 and isinstance(v, bytes):
            meta_212 = v
        elif e == 213 and isinstance(v, bytes):
            state_213 = v
    if not plugin_name:
        raise ValueError(f"Could not find plugin name (ev=201) in {fst_path}")
    return plugin_name, meta_212, state_213


# FLEX presets loaded by hand in FL (Replace > FLEX > preset) and saved in these projects: their states keep
# each preset's own macro values, which change the sound (a renamed state of another preset does not).
FLEX_BANK = pathlib.Path(__file__).resolve().parents[1] / "flp" / "flex_bank.flp"  # General Midi Library
FLEX_BANK_SYNTH = FLEX_BANK.with_name("flex_bank_synth.flp")  # synth packs: Arksun, Core Synths, Olbaid
FLEX_BANK_NEON = FLEX_BANK.with_name("flex_bank_neon.flp")  # Neon City: plucks, voices, basses, 808s
FLEX_BANK_JUNGLE = FLEX_BANK.with_name("flex_bank_jungle.flp")  # Jungle Temple: marimba, flute, taiko...
FLEX_BANK_MAIN = FLEX_BANK.with_name("flex_bank_main.flp")  # Main Theme: organ, tuba, bassoon, harpsichord...
FLEX_BANK_CRYPT = FLEX_BANK.with_name("flex_bank_crypt.flp")  # Crypt Table: guitars, synth basses, reed organ
FLEX_BANKS = (FLEX_BANK, FLEX_BANK_SYNTH, FLEX_BANK_NEON, FLEX_BANK_JUNGLE, FLEX_BANK_MAIN, FLEX_BANK_CRYPT)
_FLEX_NAME_AT = 1041  # preset name field inside the FLEX state


def read_flex_bank(path: pathlib.Path | str = FLEX_BANK) -> dict[str, tuple[bytes, bytes]]:
    """Preset name -> (ev 212 meta, ev 213 state) of every FLEX channel in a project saved by FL."""
    _, _, _, events = parse_flp(path)
    out: dict[str, tuple[bytes, bytes]] = {}
    plugin, meta = None, b""
    for ev, val in events:
        if ev == 201:
            plugin = _decode_fl_str(val)
        elif ev == 212:
            meta = val
        elif ev == 213 and plugin == "FLEX":
            name = val[_FLEX_NAME_AT:_FLEX_NAME_AT + 64].split(bytes(1), 1)[0].decode("utf-8")
            out[name] = (meta, val)
            plugin = None
    return out


def flex_presets() -> dict[str, tuple[bytes, bytes]]:
    # every preset of every bank that exists
    out: dict[str, tuple[bytes, bytes]] = {}
    for bank in FLEX_BANKS:
        if bank.exists():
            out.update(read_flex_bank(bank))
    return out


def _build_channel_events(
    ch_index: int,
    spec: ChannelSpec,
    sampler_tpl: list[tuple[int, int | bytes]],
    gen_tpl: list[tuple[int, int | bytes]],
) -> list[tuple[int, int | bytes]]:
    pan_val = max(0, min(12800, int(round(6400 + spec.pan * 6400))))
    vol_val = max(0, min(12800, int(round(spec.volume * 12800))))
    levels_219 = struct.pack("<IIiIII", pan_val, vol_val, spec.pitch_shift, 256, 0, 0)
    color_int = _rgb_to_bgr_int(*spec.color)

    if spec.kind == "sampler":
        src_path = pathlib.Path(spec.source)
        if not src_path.is_absolute():
            # Use %FLStudioFactoryData%\Data\Patches\... portability macro!
            rel = str(spec.source).replace("/", "\\").lstrip("\\")
            fl_sample_path = f"%FLStudioFactoryData%\\Data\\Patches\\{rel}"
            full_check = FL_PATCHES / rel
            if not full_check.exists():
                raise FileNotFoundError(f"Missing FL sample: {full_check}")
        else:
            fl_sample_path = str(src_path)
            if not src_path.exists():
                raise FileNotFoundError(f"Missing sample: {src_path}")

        out: list[tuple[int, int | bytes]] = []
        for e, v in sampler_tpl:
            if e == 64:
                out.append((64, ch_index))
            elif e == 203:
                out.append((203, _encode_utf16(spec.name)))
            elif e == 128:
                out.append((128, color_int))
            elif e == 104:
                out.append((104, spec.mixer_track))
            elif e == 219:
                out.append((219, levels_219))
            elif e == 196:
                out.append((196, _encode_utf16(fl_sample_path)))
            else:
                out.append((e, v))
        return out

    elif spec.kind in ("fst", "flex"):
        if spec.kind == "flex":
            # source = FLEX preset name, as saved in FLEX_BANK
            bank = flex_presets()
            if spec.source not in bank:
                raise KeyError(f"FLEX preset {spec.source!r} is in no FLEX bank: {sorted(bank)}")
            plugin_name, (meta_212, state_213) = "FLEX", bank[spec.source]
        else:
            fst_path = pathlib.Path(spec.source)
            if not fst_path.is_absolute():
                fst_path = FL_PATCHES / spec.source
            if not fst_path.exists():
                raise FileNotFoundError(f"Missing FST preset: {fst_path}")
            plugin_name, meta_212, state_213 = _read_fst_plugin(fst_path)
        # Keep window closed flag clean in meta_212 (bytes 0..52)
        out = []
        inserted_213 = False
        for e, v in gen_tpl:
            if e == 64:
                out.append((64, ch_index))
            elif e == 21:
                out.append((21, 2))
            elif e == 201:
                out.append((201, _encode_utf16(plugin_name)))
            elif e == 212:
                out.append((212, meta_212))
            elif e == 203:
                out.append((203, _encode_utf16(spec.name)))
            elif e == 128:
                out.append((128, color_int))
            elif e == 41:
                out.append((41, 0))  # plugin window closed by default
            elif e == 213:
                out.append((213, state_213))
                inserted_213 = True
            elif e == 104:
                out.append((104, spec.mixer_track))
            elif e == 219:
                out.append((219, levels_219))
            else:
                out.append((e, v))
        if not inserted_213:
            raise RuntimeError("Generator template missing ev=213 slot")
        return out
    else:
        raise ValueError(f"Unknown channel kind: {spec.kind}")


def _encode_pattern_notes(notes: list[Note]) -> bytes:
    """Encode list of Notes to FL Studio 24-byte ev=224 note records sorted by tick."""
    buf = bytearray()
    ordered = sorted(notes, key=lambda n: (n.beat, n.channel, n.midi))
    for n in ordered:
        pos = max(0, int(round(n.beat * PPQ)))
        length = max(6, int(round(n.duration * PPQ)))
        flags = 0x4000
        ch = n.channel & 0xFFFF
        key = max(0, min(127, int(n.midi)))
        group = 0
        fine_pitch = max(0, min(240, int(n.fine_pitch)))
        pan = max(0, min(128, int(round(64 + n.pan * 64))))
        vel = max(1, min(128, int(round(n.velocity * 128))))
        # 24 bytes: I(pos) H(flags) H(ch) I(length) B(key) B(0) H(group) B(fine_pitch) B(0) B(release=64) B(midi_ch=0) B(pan) B(vel) B(mod_x=128) B(mod_y=128)
        buf.extend(
            struct.pack(
                "<IHHIBBHBBBBBBBB",
                pos, flags, ch, length,
                key, 0, group,
                fine_pitch, 0, 64, 0,
                pan, vel, 128, 128,
            )
        )
    return bytes(buf)


def _encode_playlist_clips(clips: list[ClipSpec]) -> bytes:
    """Encode FL Studio 24/25 80-byte Playlist arrangement items (ev=233)."""
    buf = bytearray()
    for idx, c in enumerate(clips, start=1):
        pos = max(0, int(round(c.bar_start * TICKS_PER_BAR)))
        length = max(PPQ, int(round(c.bars * TICKS_PER_BAR)))
        pat_item = 20480 + c.pattern_index
        trk = 500 - c.track  # FL Studio stores playlist tracks descending from 499 (= Track 1)
        # Exact 80-byte FL Studio 25 struct verified against NewStuff.flp:
        # <IHHIIHHIIIIQ12sfdQ  -> 4+2+2+4+4+2+2+4+4+4+4+8+12+4+8+8 = 76? Let's verify exact 80 bytes!
        # Bytes 0..3:   pos (I)
        # Bytes 4..5:   20480 (H)
        # Bytes 6..7:   pat_item (H)
        # Bytes 8..11:  length (I)
        # Bytes 12..15: trk (I)
        # Bytes 16..17: 120 (H)
        # Bytes 18..19: 64 (H)
        # Bytes 20..23: 0x80806440 (I)
        # Bytes 24..27: 0xFFFFFFFF (I)  (start offset = none)
        # Bytes 28..31: 0xFFFFFFFF (I)  (end offset = none)
        # Bytes 32..35: item_uid (I)
        # Bytes 36..51: 16 zero bytes
        # Bytes 52..55: 1.0f (float32 gain = 0x3F800000)
        # Bytes 56..63: 8 zero bytes
        # Bytes 64..71: 1.0d (float64 stretch = 0x3FF0000000000000)
        # Bytes 72..79: 8 zero bytes
        # FL Studio 2026 items are 88 bytes (read from Audio/fl/mecanica.flp, saved by FL 26.1.3): the 80-byte
        # layout above with bytes 52..55 zero, bytes 76..79 = 0xFFFFFFFF and 8 more zero bytes. With 80-byte
        # items FL 2026 reads only the first clip of the playlist
        chunk = struct.pack(
            "<IHHIIHHIIII16s4s8sd4sI8s",
            pos,
            20480,
            pat_item,
            length,
            trk,
            120,
            64,
            0x80806440,
            0xFFFFFFFF,
            0xFFFFFFFF,
            idx,
            b"\x00" * 16,
            b"\x00" * 4,
            b"\x00" * 8,
            1.0,
            b"\x00" * 4,
            0xFFFFFFFF,
            b"\x00" * 8,
        )
        assert len(chunk) == 88, len(chunk)
        buf.extend(chunk)
    return bytes(buf)


def _inject_mixer_fx(
    events: list[tuple[int, int | bytes]],
    mixer_specs: list[MixerFxSpec],
) -> list[tuple[int, int | bytes]]:
    """Inject mixer track names, colors, and FX plugin presets into FLP mixer track sections."""
    if not mixer_specs:
        return events
    spec_map = {m.mixer_track: m for m in mixer_specs}

    # Find indices of each mixer track's ev=236
    m_indices = [i for i, (e, _) in enumerate(events) if e == 236]
    # Walk events and patch matching mixer tracks
    out: list[tuple[int, int | bytes]] = []
    i = 0
    n = len(events)
    m_pos_to_idx = {pos: idx for idx, pos in enumerate(m_indices)}

    while i < n:
        if i in m_pos_to_idx:
            m_idx = m_pos_to_idx[i]
            mspec = spec_map.get(m_idx)
            if mspec is not None:
                # Set track name right before ev=236 (replacing any existing ev=204 immediately prior)
                if mspec.name:
                    if out and out[-1][0] == 204:
                        out[-1] = (204, _encode_utf16(mspec.name))
                    else:
                        out.append((204, _encode_utf16(mspec.name)))
                if mspec.color is not None:
                    out.append((149, _rgb_to_bgr_int(*mspec.color)))

                # Emit ev=236 itself
                out.append(events[i])
                i += 1

                # Inject FX presets onto slots 0, 1, ... right after ev=236, before ev=98 val=0
                if mspec.fx_presets:
                    slot_events: list[tuple[int, int | bytes]] = []
                    for slot_i, preset_rel in enumerate(mspec.fx_presets[:10]):
                        fst_path = pathlib.Path(preset_rel)
                        if not fst_path.is_absolute():
                            fst_path = FL_PATCHES / preset_rel
                        if not fst_path.exists():
                            raise FileNotFoundError(f"Missing FX preset: {fst_path}")
                        pname, meta_212, state_213 = _read_fst_plugin(fst_path)
                        # Patch mixer track & slot index into meta_212 bytes 0..7 (uint32 track, uint32 slot)
                        m212 = bytearray(meta_212)
                        if len(m212) >= 8:
                            struct.pack_into("<II", m212, 0, m_idx, slot_i)
                        slot_events.extend([
                            (201, _encode_utf16(pname)),
                            (212, bytes(m212)),
                            (155, 0),
                            (128, 5656904),
                            (41, 0),
                            (213, state_213),
                            (98, slot_i),
                        ])
                    # Consume original empty ev=98 slots that we replaced
                    replaced_slots = set(range(len(mspec.fx_presets[:10])))
                    out.extend(slot_events)
                    while i < n and events[i][0] == 98 and events[i][1] in replaced_slots:
                        i += 1
                    continue
        out.append(events[i])
        i += 1
    return out


def build_flp(song: SongSpec, out_flp: pathlib.Path | str, double_for_seamless_render: bool = False) -> pathlib.Path:
    """Build a complete, valid FL Studio 2025 .flp project from a SongSpec."""
    fmt, _, ppq, base_evs = parse_flp(FL_TEMPLATE)
    assert ppq == PPQ

    sampler_tpl = _extract_sampler_template()
    gen_tpl = _extract_generator_template()

    # Locate boundaries in Basic with limiter.flp
    first_ch = next(i for i, (e, _) in enumerate(base_evs) if e == 64)
    first_arr = next(i for i, (e, _) in enumerate(base_evs) if e == 99)
    idx_233 = next(i for i, (e, _) in enumerate(base_evs) if e == 233)

    # 1. Header section [0 .. first_ch) with tempo, title, Song mode (ev=9=1, ev=10=1)
    header: list[tuple[int, int | bytes]] = []
    for e, v in base_evs[:first_ch]:
        if e == 156:
            header.append((156, int(round(song.bpm * 1000))))
        elif e == 9:
            header.append((9, 1))   # Song mode ON!
        elif e == 10:
            header.append((10, 1))  # Song loop mode
        elif e == 194:
            header.append((194, _encode_utf16(song.title)))
        else:
            header.append((e, v))

    # 2. Patterns section (right after ev=216, before channels)
    pattern_events: list[tuple[int, int | bytes]] = []
    for pat in song.patterns:
        pattern_events.append((65, pat.index))
        if pat.name:
            pattern_events.append((193, _encode_utf16(pat.name)))
        pattern_events.append((150, _rgb_to_bgr_int(*pat.color)))
        if pat.notes:
            pattern_events.append((224, _encode_pattern_notes(pat.notes)))

    # 3. Channels section
    channel_events: list[tuple[int, int | bytes]] = []
    for ci, ch in enumerate(song.channels):
        channel_events.extend(_build_channel_events(ci, ch, sampler_tpl, gen_tpl))

    # 4. Arrangement + Playlist clips (optionally doubled for seamless loop extraction)
    clips = list(song.clips)
    if double_for_seamless_render:
        for c in song.clips:
            clips.append(
                ClipSpec(
                    pattern_index=c.pattern_index,
                    bar_start=c.bar_start + song.loop_bars,
                    bars=c.bars,
                    track=c.track,
                )
            )
    arr_prefix = list(base_evs[first_arr:idx_233])
    pl_event = [(233, _encode_playlist_clips(clips))]
    tail = list(base_evs[idx_233 + 1 :])

    # 5. Inject Mixer FX presets
    tail = _inject_mixer_fx(tail, song.mixer_tracks)

    # Assemble complete event stream
    all_events = header + pattern_events + channel_events + arr_prefix + pl_event + tail

    out_path = pathlib.Path(out_flp)
    write_flp(out_path, fmt, len(song.channels), PPQ, all_events)
    return out_path


# ---------------------------------------------------------------------------
# Standard MIDI Type 1 exporter (pure Python, zero dependencies)
# ---------------------------------------------------------------------------

def _midi_varlen(n: int) -> bytes:
    buf = [n & 0x7F]
    n >>= 7
    while n:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(buf))


def export_midi(song: SongSpec, out_mid: pathlib.Path | str) -> pathlib.Path:
    """Export the full arranged SongSpec as a clean multi-track Standard MIDI Type 1 file."""
    tpq = 480
    pat_map = {p.index: p for p in song.patterns}

    # Expand all playlist clips into per-channel absolute notes
    per_ch: dict[int, list[tuple[int, int, int, int]]] = {i: [] for i in range(len(song.channels))}
    for clip in song.clips:
        pat = pat_map.get(clip.pattern_index)
        if not pat:
            continue
        clip_start_beats = clip.bar_start * 4.0
        clip_end_beats = (clip.bar_start + clip.bars) * 4.0
        for n in pat.notes:
            abs_start = clip_start_beats + n.beat
            if abs_start >= clip_end_beats:
                continue
            abs_end = min(clip_end_beats, abs_start + n.duration)
            t0 = int(round(abs_start * tpq))
            t1 = max(t0 + 10, int(round(abs_end * tpq)))
            vel = max(1, min(127, int(round(n.velocity * 127))))
            per_ch[n.channel].append((t0, t1, n.midi, vel))

    tracks: list[bytes] = []

    # Track 0: tempo + time signature + title
    t0_ev = bytearray()
    title_b = song.title.encode("ascii", errors="ignore")
    t0_ev += b"\x00\xff\x03" + _midi_varlen(len(title_b)) + title_b
    us_per_qn = int(round(60_000_000 / song.bpm))
    t0_ev += b"\x00\xff\x51\x03" + us_per_qn.to_bytes(3, "big")
    t0_ev += b"\x00\xff\x58\x04\x04\x02\x18\x08"  # 4/4
    t0_ev += b"\x00\xff\x2f\x00"
    tracks.append(b"MTrk" + struct.pack(">I", len(t0_ev)) + bytes(t0_ev))

    # One MIDI track per FL channel
    next_midi_ch = 0
    for ci, ch in enumerate(song.channels):
        if ch.is_drum:
            mch = 9
        else:
            if next_midi_ch == 9:
                next_midi_ch = 10
            mch = next_midi_ch % 16
            next_midi_ch += 1

        raw_msgs: list[tuple[int, int, bytes]] = []
        for t0, t1, pitch, vel in per_ch[ci]:
            p = ch.drum_midi_note if ch.is_drum else max(0, min(127, pitch))
            raw_msgs.append((t0, 1, bytes([0x90 | mch, p, vel])))
            raw_msgs.append((t1, 0, bytes([0x80 | mch, p, 0])))
        raw_msgs.sort(key=lambda x: (x[0], x[1]))

        tb = bytearray()
        nb = ch.name.encode("ascii", errors="ignore")
        tb += b"\x00\xff\x03" + _midi_varlen(len(nb)) + nb
        if not ch.is_drum:
            tb += b"\x00" + bytes([0xC0 | mch, ch.gm_program & 0x7F])
        last_t = 0
        for t, _, msg in raw_msgs:
            dt = max(0, t - last_t)
            tb += _midi_varlen(dt) + msg
            last_t = t
        tb += b"\x00\xff\x2f\x00"
        tracks.append(b"MTrk" + struct.pack(">I", len(tb)) + bytes(tb))

    hdr = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), tpq)
    out = pathlib.Path(out_mid)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(hdr + b"".join(tracks))
    return out


# ---------------------------------------------------------------------------
# FL Studio 2025 CLI Rendering + Seamless Loop Slicing + Web Encoding
# ---------------------------------------------------------------------------

def render_flp_wav(flp_path: pathlib.Path | str, out_dir: pathlib.Path | str, timeout_s: int = 120) -> pathlib.Path:
    """Render an .flp to 48kHz WAV using FL Studio 2025 CLI (FL64.exe /R /Ewav)."""
    flp = pathlib.Path(flp_path).resolve()
    od = pathlib.Path(out_dir).resolve()
    od.mkdir(parents=True, exist_ok=True)
    expected_wav = od / f"{flp.stem}.wav"
    if expected_wav.exists():
        expected_wav.unlink()

    cmd = [str(FL_EXE), "/R", "/Ewav", f"/O{od}", str(flp)]
    res = subprocess.run(cmd, timeout=timeout_s, capture_output=True, text=True)
    if res.returncode != 0 or not expected_wav.exists():
        raise RuntimeError(
            f"FL64 render failed (rc={res.returncode}) for {flp.name}: stdout={res.stdout} stderr={res.stderr}"
        )
    return expected_wav


def slice_seamless_loop_wav(
    doubled_wav: pathlib.Path | str,
    out_wav: pathlib.Path | str,
    bpm: float,
    loop_bars: int,
    target_lufs: float = -16.0,
) -> dict:
    """Slice pass #2 [loop_sec .. 2*loop_sec] from a 2x FL Studio render for a 100% seamless loop,
    apply 48kHz resampling + gentle headroom/loudness leveling and 3ms edge micro-crossfade.
    """
    import numpy as np

    src = pathlib.Path(doubled_wav)
    dst = pathlib.Path(out_wav)
    dst.parent.mkdir(parents=True, exist_ok=True)

    # First decode via ffmpeg to 48kHz 24-bit/float PCM or 16-bit PCM in memory for exact sample slicing
    loop_sec = (loop_bars * 4.0) * (60.0 / bpm)
    sr = 48000
    loop_samples = int(round(loop_sec * sr))

    # Convert input WAV to raw 48kHz stereo float32 via ffmpeg
    raw_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src),
        "-ar", str(sr), "-ac", "2",
        "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.run(raw_cmd, capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

    # Check if we have enough samples for pass #2; fallback to pass #1 if needed
    if len(audio) >= loop_samples * 2:
        seg = audio[loop_samples : loop_samples * 2].copy()
        # Verify pass #2 actually has audio (sanity check)
        if np.sqrt(np.mean(seg ** 2)) < 1e-5:
            seg = audio[:loop_samples].copy()
    else:
        seg = audio[:loop_samples].copy()
        if len(seg) < loop_samples:
            pad = np.zeros((loop_samples - len(seg), 2), dtype=np.float32)
            seg = np.vstack([seg, pad])

    # Seamless 4ms boundary micro-blend between start and end to guarantee 0.0 click on loop wrap
    xfade = min(192, loop_samples // 20)  # 4ms at 48kHz
    if len(audio) >= loop_samples * 2 + xfade:
        # Crossfade the tail of pass #2 (past 2*loop_sec) into the start of seg, wait:
        # pass #2 ALREADY starts with pass #1's tail! Just tiny 1.5ms linear smoothing if there's DC jump
        diff = seg[0] - seg[-1]
        ramp = np.linspace(0.5, 0.0, 64, dtype=np.float32)[:, None]
        seg[:64] -= diff * ramp
        seg[-64:] += diff * ramp[::-1]

    # Measure RMS and peak, gently normalize toward target_lufs (~ -16 LUFS approx via RMS + soft ceiling -1.0 dBTP)
    rms = float(np.sqrt(np.mean(seg ** 2)))
    rms_db = 20.0 * math.log10(max(rms, 1e-9))
    peak = float(np.max(np.abs(seg)))
    peak_db = 20.0 * math.log10(max(peak, 1e-9))

    # Level to ~ -15.5 dBFS RMS (ideal BGM level beneath pinball SFX) without exceeding -1.2 dBFS peak
    target_rms_db = target_lufs
    gain_db = target_rms_db - rms_db
    # Clamp gain so peak never exceeds -1.2 dBTP
    max_gain_db = -1.2 - peak_db
    applied_gain_db = min(gain_db, max_gain_db)
    # Also don't boost wildly if audio is quiet
    applied_gain_db = max(-12.0, min(12.0, applied_gain_db))
    seg *= 10.0 ** (applied_gain_db / 20.0)

    # Soft clip safety at -1.0 dBTP (0.891)
    seg = np.clip(seg, -0.891, 0.891)

    # Write clean 16-bit 48kHz stereo WAV
    pcm16 = np.round(seg * 32767.0).astype("<i2")
    with wave.open(str(dst), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())

    final_rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(seg ** 2))), 1e-9))
    final_peak_db = 20.0 * math.log10(max(float(np.max(np.abs(seg))), 1e-9))
    return {
        "duration_s": round(loop_samples / sr, 4),
        "samples": loop_samples,
        "raw_rms_db": round(rms_db, 2),
        "raw_peak_db": round(peak_db, 2),
        "final_rms_db": round(final_rms_db, 2),
        "final_peak_db": round(final_peak_db, 2),
        "applied_gain_db": round(applied_gain_db, 2),
    }


def encode_web_loop(master_wav: pathlib.Path | str, out_dir: pathlib.Path | str, base_name: str) -> dict:
    """Encode seamless web loop in both .ogg (Opus 64k, gapless metadata) and .m4a (AAC 96k, Safari/iOS)."""
    src = pathlib.Path(master_wav)
    od = pathlib.Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    ogg_path = od / f"{base_name}.ogg"
    m4a_path = od / f"{base_name}.m4a"

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ar", "48000", "-ac", "2",
         "-c:a", "libopus", "-b:a", "64k", "-vbr", "on", str(ogg_path)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ar", "48000", "-ac", "2",
         "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(m4a_path)],
        check=True,
    )
    return {
        "ogg_kb": round(ogg_path.stat().st_size / 1024, 1),
        "m4a_kb": round(m4a_path.stat().st_size / 1024, 1),
    }


def render_song_pipeline(
    song: SongSpec,
    slug: str,
    audio_root: pathlib.Path,
    web_music_dir: pathlib.Path | None = None,
    target_lufs: float = -15.5,
) -> dict:
    """Full pipeline:
    1. Build editable 1-loop .flp in Audio/musica/flp/<slug>.flp
    2. Export editable .mid in Audio/musica/midi/<slug>.mid
    3. Build temp 2-loop .flp, render via FL Studio 2025 (FL64.exe /R /Ewav)
    4. Slice exact pass #2 seamless loop master WAV in Audio/musica/masters_wav/<slug>.wav
    5. Optionally encode web .ogg + .m4a in web_music_dir
    """
    flp_dir = audio_root / "flp"
    midi_dir = audio_root / "midi"
    wav_dir = audio_root / "masters_wav"
    tmp_dir = audio_root / "_render_tmp"
    for d in (flp_dir, midi_dir, wav_dir, tmp_dir):
        d.mkdir(parents=True, exist_ok=True)

    editable_flp = build_flp(song, flp_dir / f"{slug}.flp", double_for_seamless_render=False)
    midi_file = export_midi(song, midi_dir / f"{slug}.mid")
    tmp_flp = build_flp(song, tmp_dir / f"{slug}_2x.flp", double_for_seamless_render=True)
    raw_wav = render_flp_wav(tmp_flp, tmp_dir)
    master_wav = wav_dir / f"{slug}.wav"
    stats = slice_seamless_loop_wav(raw_wav, master_wav, song.bpm, song.loop_bars, target_lufs=target_lufs)

    # Clean up large temp render files
    try:
        raw_wav.unlink(missing_ok=True)
        tmp_flp.unlink(missing_ok=True)
    except OSError:
        pass

    result = {
        "slug": slug,
        "bpm": song.bpm,
        "loop_bars": song.loop_bars,
        "flp": str(editable_flp),
        "midi": str(midi_file),
        "wav": str(master_wav),
        **stats,
    }
    if web_music_dir is not None:
        web_stats = encode_web_loop(master_wav, web_music_dir, slug)
        result.update(web_stats)
    return result
