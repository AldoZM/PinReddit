"""Minimal standard MIDI file writer (format 1), no dependencies.

Adapted from ProyectoMusica/medianoche/generar.py. Pitches follow FL Studio: MIDI 60 = C5.
"""
from pathlib import Path

TPQ = 480  # ticks per quarter note
BAR = TPQ * 4  # one 4/4 bar = 1920 ticks = 2 s at 120 BPM
BPM = 120


def ms_to_ticks(ms: float) -> int:
    # 120 BPM: one tick = 500 ms / 480, so ticks = ms * 0.96
    return round(ms * TPQ * BPM / 60000)


def _vlq(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    parts = []
    while n:
        parts.append(n & 0x7F)
        n >>= 7
    parts.reverse()
    return bytes([p | 0x80 for p in parts[:-1]] + [parts[-1]])


def track_bytes(notes: list[tuple[int, int, int, int]], name: str, bpm: int | None = BPM) -> bytes:
    """notes: (pitch, start_tick, length_ticks, velocity 0-127)."""
    events = []
    if bpm is not None:
        us = int(60_000_000 / bpm)
        events.append((0, 0, b"\xff\x51\x03" + us.to_bytes(3, "big")))
        events.append((0, 0, b"\xff\x58\x04\x04\x02\x18\x08"))
    for pitch, start, length, vel in notes:
        events.append((start, 2, bytes([0x90, pitch, vel])))
        # note-off sorts before a note-on at the same tick
        events.append((start + max(1, length), 1, bytes([0x80, pitch, 0])))
    data = bytearray()
    raw_name = name.encode("ascii")
    data += b"\x00\xff\x03" + _vlq(len(raw_name)) + raw_name
    prev = 0
    for tick, _, payload in sorted(events, key=lambda e: (e[0], e[1])):
        data += _vlq(tick - prev) + payload
        prev = tick
    data += b"\x00\xff\x2f\x00"
    return b"MTrk" + len(data).to_bytes(4, "big") + bytes(data)


def write_mid(path: Path, tracks: list[bytes]) -> None:
    head = b"MThd" + (6).to_bytes(4, "big") + (1).to_bytes(2, "big") \
        + len(tracks).to_bytes(2, "big") + TPQ.to_bytes(2, "big")
    Path(path).write_bytes(head + b"".join(tracks))
