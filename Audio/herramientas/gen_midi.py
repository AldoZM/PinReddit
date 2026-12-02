"""Write one .mid per layer and the playlist positions for an FL project.

Usage: python Audio/herramientas/gen_midi.py <project>
Output: Audio/midi/<project>/NN-<sound>-<layer>.mid and posiciones.txt
"""
import sys
from pathlib import Path

from midi import BAR, ms_to_ticks, track_bytes, write_mid
from sounds import Layer, Sound, by_project

ROOT = Path(__file__).resolve().parents[2]


def layer_events(s: Sound, layer: Layer) -> list[tuple[int, int, int, int]]:
    events = []
    for v in range(s.variations):
        base = v * s.bars * BAR
        for note in layer.notes:
            start = base + ms_to_ticks(layer.offsets_ms[v] + note.start_ms)
            vel = max(1, min(127, round(127 * note.vel * layer.vels[v])))
            events.append((note.pitch, start, max(1, ms_to_ticks(note.length_ms)), vel))
    return events


def playlist_positions(project: str) -> list[tuple[str, int]]:
    # sounds back to back with one empty bar between them, 1-based bars
    out, bar = [], 1
    for s in by_project(project):
        out.append((s.name, bar))
        bar += s.variations * s.bars + 1
    return out


def generate(project: str, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for i, s in enumerate(by_project(project), start=1):
        for layer in s.layers:
            path = out_dir / f"{i:02d}-{s.name}-{layer.name}.mid"
            write_mid(path, [track_bytes(layer_events(s, layer), f"{s.name} - {layer.name}")])
            written.append(path)
    lines = [f"{bar}  {name}" for name, bar in playlist_positions(project)]
    pos = out_dir / "posiciones.txt"
    pos.write_text("\n".join(lines) + "\n", encoding="utf-8")
    written.append(pos)
    return written


if __name__ == "__main__":
    project = sys.argv[1]
    for p in generate(project, ROOT / "Audio" / "midi" / project):
        print(p.relative_to(ROOT))
