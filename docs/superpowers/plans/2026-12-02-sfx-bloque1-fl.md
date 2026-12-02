# Efectos de sonido, bloque 1 en FL Studio: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Herramientas de FL al juego (catálogo, generador de `.mid` y procesador del render), la prueba de punta a punta con `flipper_up` y los 10 sonidos del bloque 1 en `mecanica.flp`, ya como `.m4a` en el juego con su manifiesto.

**Architecture:** Un catálogo en Python describe cada sonido (capas, notas, variaciones, nivel y duración). De él salen los `.mid` de cada capa y la lista de posiciones del playlist. FL exporta con "Split mixer tracks". El procesador corta las variaciones del WAV de cada bus, quita el silencio, revisa los niveles y convierte a `.m4a`.

**Tech Stack:** Python 3.14 + numpy + pytest (ya instalados), ffmpeg 8.1 (winget, en el PATH), FL Studio 2026 Fruity Edition 26.1.3.

**Spec:** `docs/superpowers/specs/2026-12-02-efectos-sonido-fl-design.md` (más las recetas de `docs/GUIA_SFX_PINBALL_FL_STUDIO.md`).

**Alcance:** este plan cubre las herramientas y el bloque 1. El bloque 2, los 5 proyectos de mesa y el bloque 3 van en planes siguientes, después de que Aldo escuche el bloque 1: lo que aprenda de su oído cambia las recetas.

## Global Constraints

- El código va en inglés, con comentarios breves. Los nombres de archivo de sonido y de carpeta siguen el diseño (`Audio/`, `herramientas/`, `sfx_<sonido>`).
- Commits sin `Co-Authored-By` ni ninguna firma de IA (regla de Aldo). Sin push hasta que Aldo lo pida.
- FL: 120 BPM, 48 kHz, 480 ticks por negra; un compás = 1920 ticks = 2 s; 1 tick ≈ 1.04 ms. MIDI 60 = C5 (convención de FL).
- Solo plugins desbloqueados: 3x Osc, Fruity DX10, Fruit Kick, FLEX, Patcher, Fruity Convolver, Distructor, Fruity WaveShaper, Fruity Limiter, Fruity Parametric EQ 2, Fruity Reeverb 2 y Fruity Phaser. **Nunca** Sytrus, Edison ni Transient Processor.
- Una capa = un canal = un insert con nombre `<sonido> · <capa>`. Un sonido = un insert bus `sfx_<sonido>`, un patrón `<sonido>` y una pista del playlist `<sonido>`.
- Máximo 125 inserts por proyecto.
- Silencio de corte: −60 dBFS y huecos de ≥ 0.6 s. Fade de salida de 5 ms. 0 ms de silencio al inicio.
- Niveles de pico por nivel (dBFS): 1 = −10 a −7, 2 = −6 a −4, 3 = −4 a −2.5, 4 = −2.5 a −1.5, 5 = −3 a −1. Cualquier pico por encima de −1.0 es error (CLIP).
- `.m4a`: AAC, 48 kHz, mono 64 kbps; estéreo 96 kbps solo si el sonido es estéreo. WAV maestros: 48 kHz, 24 bits.
- No escribir notas con el MCP de FL ni cambiar de patrón con él (congela FL). Las notas entran importando cada `.mid` desde el piano roll de su canal. Antes de automatizar la interfaz, confirmar con una captura que FL está al frente y que Aldo no está usando la PC.

## Review Focus

- **Una cola más larga que su espacio junta dos variaciones:** el procesador debe fallar nombrando el sonido y diciendo cuántas variaciones esperaba y cuántas encontró, no exportar archivos mal cortados. → Task 2, `test_merged_variations_raise`.
- **Falta el WAV de un bus o hay dos que coinciden** (un render repetido como `... (2).wav`): error con el nombre del sonido. → Task 2, `test_find_bus_missing_and_duplicate`.
- **Silencio al inicio después de codificar a AAC:** el `.m4a` decodificado debe empezar en ≤ 5 ms; si no, avisar. → Task 2, `test_m4a_starts_immediately`.
- **Un pico por encima de −1.0 dBFS** (incluido un render en float con valores > 1.0): marcado como CLIP aunque el nivel del sonido permita más. → Task 2, `test_level_check`.
- **Procesar un proyecto no debe borrar del manifiesto los sonidos de otro.** → Task 2, `test_manifest_keeps_other_projects`.

---

### Task 1: Catálogo de sonidos y generador de `.mid`

**Files:**
- Create: `Audio/herramientas/midi.py`, `Audio/herramientas/sounds.py`, `Audio/herramientas/gen_midi.py`
- Create: `Audio/herramientas/tests/test_midi.py`, `Audio/herramientas/tests/test_sounds.py`
- Modify: `.gitignore` (agregar `Audio/render/`)
- Modify: `docs/superpowers/specs/2026-12-02-efectos-sonido-fl-design.md` (los nombres de los scripts pasan a `gen_midi.py` y `process_render.py`)

**Interfaces:**
- Produces:
  - `midi.py`: `TPQ = 480`, `BAR = 1920`, `ms_to_ticks(ms: float) -> int` (`round(ms * 0.96)`), `track_bytes(notes: list[tuple[int, int, int, int]], name: str, bpm: int = 120) -> bytes` (notas como `(pitch, start_tick, length_ticks, velocity_0_127)`; tempo y compás solo si `bpm` no es `None`), `write_mid(path: Path, tracks: list[bytes]) -> None` (formato 1). Se adapta el escritor de `D:\Codigo Abierto\ProyectoMusica\medianoche\generar.py`; la nota de apagado va antes que una de encendido en el mismo tick.
  - `sounds.py`: dataclasses congeladas
    - `Note(pitch: int, start_ms: float, length_ms: float, vel: float)`
    - `Layer(name: str, plugin: str, notes: tuple[Note, ...], offsets_ms: tuple[float, ...], vels: tuple[float, ...])`: `offsets_ms` y `vels` tienen una entrada por variación.
    - `Sound(name: str, project: str, block: int, level: int, stereo: bool, variations: int, bars: int, max_s: float, layers: tuple[Layer, ...], exact_s: float | None = None, loop: bool = False)`
    - `SOUNDS: tuple[Sound, ...]` y `by_project(project: str) -> list[Sound]`, en el orden del catálogo.
  - `gen_midi.py`: `layer_events(s: Sound, layer: Layer) -> list[tuple[int, int, int, int]]` (variación `v` empieza en `v * s.bars * BAR`, más `ms_to_ticks(offsets_ms[v] + note.start_ms)`; velocidad `round(127 * note.vel * vels[v])`, limitada a 1..127); `playlist_positions(project: str) -> list[tuple[str, int]]` (sonido y compás de inicio en base 1: el primero en el compás 1 y cada uno después del anterior, con un compás vacío entre sonidos); `generate(project: str, out_dir: Path) -> list[Path]`, que escribe `NN-<sonido>-<capa>.mid` (NN = índice del sonido en el proyecto empezando en 01, dos dígitos) y `posiciones.txt` (una línea por sonido: `<compás>  <sonido>`). CLI: `python Audio/herramientas/gen_midi.py mecanica` escribe en `Audio/midi/mecanica/`.
- Consumes: nada.

- [ ] **Step 1: Escribir las pruebas que fallan**

`test_midi.py`:
- `test_ms_to_ticks`: `ms_to_ticks(15) == 14`, `ms_to_ticks(0) == 0`, `ms_to_ticks(1000) == 960`.
- `test_track_roundtrip`: un `track_bytes([(60, 0, 100, 100)], "x")` empieza con `b"MTrk"`, contiene `bytes([0x90, 60, 100])` y `bytes([0x80, 60, 0])`, y el tempo `\xff\x51\x03` codifica 500000 µs.
- `test_write_mid_header`: el archivo empieza con `MThd`, formato 1, el número de pistas indicado y división 480.

`test_sounds.py` (validan el catálogo entero; deben pasar con cualquier sonido que se agregue después):
- `test_names_unique`: los nombres de `SOUNDS` no se repiten entre proyectos.
- `test_variation_arrays_match`: en cada capa, `len(offsets_ms) == len(vels) == sound.variations`.
- `test_tail_fits_slot`: `sound.max_s <= sound.bars * 2.0 - 0.6` en todos.
- `test_long_sounds_use_two_bars`: si `max_s > 1.0`, entonces `bars >= 2`.
- `test_exact_only_single`: `exact_s` solo con `variations == 1` y `exact_s <= max_s`.
- `test_levels_valid`: `level` entre 1 y 5.
- `test_inserts_fit`: por proyecto, capas + sonidos ≤ 125.
- `test_only_unlocked_plugins`: `plugin` ∈ {`3x Osc`, `Fruity DX10`, `Fruit Kick`, `FLEX`}.
- `test_layer_events_offsets`: con un `Sound` de prueba de 3 variaciones y `bars=1`, una capa con una nota en `start_ms=0` y `offsets_ms=(0, 1, 3)` produce inicios `0`, `1920 + 1` y `3840 + 3`.
- `test_playlist_positions`: dos sonidos de prueba (3 variaciones × 1 compás y 1 × 2 compases) quedan en los compases 1 y 5.

- [ ] **Step 2: Correr las pruebas y ver que fallan**

Run: `python -m pytest Audio/herramientas/tests -q`
Expected: FAIL (módulos inexistentes).

- [ ] **Step 3: Implementar `midi.py`, `sounds.py` (solo con `flipper_up`) y `gen_midi.py`**

`flipper_up` según la receta 1 de la guía: proyecto `mecanica`, bloque 1, nivel 2, mono, 3 variaciones, 1 compás, `max_s=0.065`. Capas:
- `clic`, `3x Osc`, una nota C5 (60) de 15 ms, vel 1.0, `offsets_ms=(0, 1.5, 3)`, `vels=(1.0, 0.92, 0.97)`;
- `bobina`, `Fruit Kick`, una nota C5 de 40 ms, vel 1.0, `offsets_ms=(0, 0, 0)`, `vels=(1.0, 0.94, 1.0)`.

Agregar `Audio/render/` a `.gitignore` y cambiar los dos nombres de script en el diseño.

- [ ] **Step 4: Correr las pruebas y ver que pasan**

Run: `python -m pytest Audio/herramientas/tests -q` → todo PASS.
Run: `python Audio/herramientas/gen_midi.py mecanica` → crea `Audio/midi/mecanica/01-flipper_up-clic.mid`, `01-flipper_up-bobina.mid` y `posiciones.txt` con `1  flipper_up`.

- [ ] **Step 5: Commit**

```bash
git add .gitignore Audio/herramientas Audio/midi docs/superpowers/specs/2026-12-02-efectos-sonido-fl-design.md
git commit -m "Audio: catalogo de sonidos y generador de .mid por capa (flipper_up)"
```

---

### Task 2: Procesador del render

**Files:**
- Create: `Audio/herramientas/process_render.py`
- Create: `Audio/herramientas/tests/test_process_render.py`

**Interfaces:**
- Consumes: `sounds.by_project`, `Sound` (Task 1).
- Produces (`process_render.py`):
  - `read_audio(path: Path) -> tuple[np.ndarray, int]`: decodifica con ffmpeg a float32, forma `(n, canales)`; acepta WAV de 16, 24 o 32 bits en float.
  - `write_wav(path: Path, x: np.ndarray, sr: int) -> None`: 24 bits con ffmpeg.
  - `segments(x: np.ndarray, sr: int, thresh_db: float = -60.0, gap_s: float = 0.6) -> list[tuple[int, int]]`: tramos con sonido separados por huecos ≥ `gap_s`, medidos sobre el máximo absoluto entre canales.
  - `trim(seg: np.ndarray, sr: int, thresh_db: float = -60.0, fade_ms: float = 5.0) -> np.ndarray`: empieza en la primera muestra sobre el umbral, termina en la última y aplica un fade lineal de salida.
  - `fit_exact(seg: np.ndarray, sr: int, seconds: float) -> np.ndarray`: rellena con ceros o recorta (con fade de 5 ms) a `round(seconds * sr)` muestras.
  - `close_loop(seg: np.ndarray, sr: int, xfade_s: float = 0.15) -> np.ndarray`: mezcla los últimos `xfade_s` sobre el inicio con fundido de igual potencia; el resultado mide `len(seg) - xfade_samples`.
  - `peak_db(seg: np.ndarray) -> float`.
  - `check_level(level: int, peak: float) -> str | None`: `None` si el pico está en el rango del nivel; si no, un texto. Si `peak > -1.0`, el texto empieza con `CLIP`.
  - `find_bus(render_dir: Path, name: str) -> Path`: el único `.wav` cuyo nombre sin extensión termina en `sfx_<name>` con el carácter anterior no alfanumérico (o al principio). Si no hay ninguno o hay más de uno, lanza `ValueError` con el nombre del sonido.
  - `leading_silence_ms(path: Path, thresh_db: float = -60.0) -> float`: decodifica (también `.m4a`) y mide.
  - `process(project: str, render_dir: Path, masters_dir: Path, sfx_dir: Path, manifest_path: Path) -> list[str]`: por cada sonido del proyecto, busca el bus, corta en `segments`, exige `len == sound.variations` (si no, `ValueError` con nombre, esperadas y encontradas), recorta, aplica `fit_exact`/`close_loop` si corresponde, pasa a mono si `stereo` es falso (promedio de canales), escribe `masters_dir/sfx_<name>[_NN].wav` (sufijo `_01`… solo si `variations > 1`) y `sfx_dir/<mismo nombre>.m4a`, y revisa el nivel y el silencio inicial del `.m4a` (aviso si supera 5 ms). Actualiza el manifiesto y devuelve los avisos.
  - Manifiesto (`sfx_manifest.json`): `{"version": 1, "sounds": {"<name>": {"project": str, "files": [str], "duration_s": [float], "peak_db": [float], "channels": 1|2, "level": int, "loop": bool}}}`. Solo reemplaza las entradas del proyecto procesado.
  - CLI: `python Audio/herramientas/process_render.py mecanica` usa `Audio/render/mecanica`, `Audio/masters_wav`, `pindungeon-daily/public/assets/sfx` y `pindungeon-daily/public/assets/sfx/sfx_manifest.json`. Imprime una línea por archivo (nombre, duración en ms, pico) y luego los avisos; termina con código 1 si hubo errores.

- [ ] **Step 1: Escribir las pruebas que fallan**

Con señales sintéticas de numpy (ráfagas de seno de 440 Hz a 48 kHz) y archivos temporales en `tmp_path`:
- `test_segments_counts_variations`: tres ráfagas de 60 ms separadas 2 s → 3 tramos; dos ráfagas separadas 0.3 s → 1 tramo.
- `test_trim_starts_at_sound`: 100 ms de ceros + ráfaga → el resultado empieza con una muestra sobre −60 dBFS y sus últimos 5 ms decrecen hasta 0.
- `test_fit_exact`: una ráfaga de 0.5 s ajustada a 0.8 s mide 38400 muestras; una de 1.0 s, también.
- `test_close_loop_length_and_seam`: el resultado mide `len - 7200`, y la diferencia entre la última y la primera muestra es menor que la diferencia máxima entre dos muestras vecinas del original.
- `test_level_check`: `check_level(2, -5.0) is None`; `check_level(2, -8.0)` no es `None`; `check_level(5, -0.5).startswith("CLIP")`; `check_level(5, 0.3).startswith("CLIP")`.
- `test_find_bus_missing_and_duplicate`: encuentra `mecanica_sfx_flipper_up.wav` y `Insert 3 - sfx_flipper_up.wav`; no confunde `sfx_flipper_up` con `sfx_flipper_up_x.wav`; lanza `ValueError` sin archivo y con `sfx_flipper_up.wav` + `x sfx_flipper_up.wav` juntos.
- `test_merged_variations_raise`: con el catálogo real, un WAV de bus de `flipper_up` con solo 2 ráfagas → `ValueError` cuyo texto contiene `flipper_up`, `3` y `2`.
- `test_process_end_to_end`: WAV estéreo con 3 ráfagas a −5 dBFS separadas 2 s como `sfx_flipper_up.wav` → crea `sfx_flipper_up_01..03.wav` (mono) y sus `.m4a`, el manifiesto lista 3 archivos con `channels == 1` y no hay avisos.
- `test_m4a_starts_immediately`: en el caso anterior, `leading_silence_ms` de cada `.m4a` ≤ 5.
- `test_manifest_keeps_other_projects`: un manifiesto previo con un sonido de proyecto `espacio` sigue ahí después de procesar `mecanica`.

- [ ] **Step 2: Correr las pruebas y ver que fallan**

Run: `python -m pytest Audio/herramientas/tests/test_process_render.py -q` → FAIL.

- [ ] **Step 3: Implementar `process_render.py`**

Entrada y salida de audio siempre por ffmpeg (`-f f32le` por stdin/stdout); los canales se leen con `ffprobe`. Para `.m4a`: `-c:a aac -b:a 64k|96k -ar 48000 -ac 1|2 -movflags +faststart`. Si `test_m4a_starts_immediately` falla, no cambiar de formato por cuenta propia: reportarlo con la medida.

- [ ] **Step 4: Correr todas las pruebas**

Run: `python -m pytest Audio/herramientas/tests -q` → todo PASS.

- [ ] **Step 5: Commit**

```bash
git add Audio/herramientas/process_render.py Audio/herramientas/tests/test_process_render.py
git commit -m "Audio: procesador del render (corte de variaciones, niveles, m4a y manifiesto)"
```

---

### Task 3: Prueba de punta a punta con `flipper_up` en FL

Esta tarea es en FL: no lleva pruebas automáticas y su verificación es el procesador más el oído de Aldo.

**Files:**
- Create: `Audio/fl/mecanica.flp`, `Audio/recetas/mecanica.md`
- Create (salida): `Audio/masters_wav/sfx_flipper_up_01..03.wav`, `pindungeon-daily/public/assets/sfx/sfx_flipper_up_01..03.m4a`, `pindungeon-daily/public/assets/sfx/sfx_manifest.json`

**Interfaces:**
- Consumes: los `.mid` y `posiciones.txt` de Task 1; el CLI de `process_render.py` de Task 2.
- Produces: `Audio/recetas/mecanica.md` con un encabezado de proyecto (tempo, audio a 48 kHz, ajustes de exportación, cómo se ajustan las perillas) y una ficha por canal (plugin, valores de cada perilla, efectos del insert) y por bus (efectos y fader). Las fichas siguen la receta de la guía cambiando lo que está en prueba (Global Constraints).

- [ ] **Step 1: Preparar FL.** `fl_ping` debe dar `READY`; si da `NO_HEARTBEAT`, reiniciar FL con loopMIDI abierto antes y volver a probar. Nuevo proyecto vacío, 120 BPM, audio a 48 kHz, guardado como `Audio/fl/mecanica.flp`.
- [ ] **Step 2: Escribir las fichas de `flipper_up` en `Audio/recetas/mecanica.md`.** `clic`: 3x Osc con ruido y la envolvente de la receta 1, EQ 2 en el insert (HPF 1,400 Hz, +4 dB en 3,200 Hz, LPF 11 kHz). `bobina`: Fruit Kick 240 → 78 Hz, decay 38 ms, click 15 %, dist 10 %, EQ 2 (HPF 55 Hz, −3 dB en 350 Hz). Bus `sfx_flipper_up`: Fruity Convolver con un IR de cuarto o caja pequeña recortado a 35 ms, wet 12 %, y Fruity Limiter suave al final.
- [ ] **Step 3: Armar la estructura.** Dos canales (`flipper_up · clic`, `flipper_up · bobina`), cada uno en su insert con ese nombre y mandado solo al bus `sfx_flipper_up`, que va al Master. Patrón `flipper_up`. Importar cada `.mid` en el piano roll de su canal con ese patrón activo y guardar (Ctrl+S) después de cada importación. Colocar el patrón en la pista `flipper_up` del playlist, en el compás que dice `posiciones.txt`. Los canales, inserts y la pista de un mismo sonido llevan el mismo color.
- [ ] **Step 4: Probar las perillas con el MCP.** `fl_plugin_set_params` sobre Fruit Kick para fijar Max y Min. Si funciona sin congelar FL, se usa para todas las fichas; si FL se congela o no responde en 10 s, se cierra FL desde el administrador de tareas solo con el permiso de Aldo, y en adelante Aldo ajusta las perillas a mano con la ficha. Anotar el resultado en el encabezado de la receta.
- [ ] **Step 5: Exportar.** File > Export > WAV a `Audio/render/mecanica/`, con Split mixer tracks, 24 bits, 48 kHz, tail "Leave remainder", HQ for all plugins. Anotar en la receta el nombre exacto que FL le da a los archivos.
- [ ] **Step 6: Procesar.** Run: `python Audio/herramientas/process_render.py mecanica`. Expected: tres archivos `sfx_flipper_up_0N` de 40 a 80 ms, picos entre −6 y −4 dBFS, sin avisos y con código de salida 0. Si sale un aviso de nivel, mover el fader del bus y repetir los pasos 5 y 6.
- [ ] **Step 7: Aldo escucha** el carrete en FL y los `.m4a` (abrirlos en Edge). Si pide cambios, se hacen en la capa correspondiente, se repiten los pasos 5 y 6 y se actualiza la ficha.
- [ ] **Step 8: Commit** cuando Aldo apruebe el sonido.

```bash
git add Audio/fl/mecanica.flp Audio/recetas/mecanica.md Audio/masters_wav pindungeon-daily/public/assets/sfx
git commit -m "Audio: flipper_up producido en FL y procesado de punta a punta"
```

---

### Task 4: Catálogo y recetas del resto del bloque 1

**Files:**
- Modify: `Audio/herramientas/sounds.py`, `Audio/recetas/mecanica.md`
- Create: `Audio/midi/mecanica/*.mid` (generados)

**Interfaces:**
- Consumes: `Sound`, `Layer`, `Note` y las pruebas de `test_sounds.py` (Task 1).
- Produces: los 9 sonidos de abajo en `SOUNDS`, en este orden después de `flipper_up`, y sus fichas en la receta.

Valores del catálogo (proyecto `mecanica`, bloque 1, mono salvo donde se indica; notas en convención de FL, C5 = 60):
- `flipper_down`: nivel 1, 2 variaciones, 1 compás, `max_s=0.045`. Capas `clic` (3x Osc, 12 ms, vel 0.5) y `bobina` (Fruit Kick, 30 ms). Receta 1, versión Down.
- `plunger_tick`: nivel 2, 1 variación, `max_s=0.03`. Capa `tick` (DX10, 25 ms). Receta 2.1 con DX10 (relación del modulador ≈ 3.7).
- `plunger_release_soft` y `plunger_release_hard`: nivel 3, 1 variación, `max_s=0.24`. Capas `resorte` (DX10, 200 ms) y `golpe` (Fruit Kick, 30 ms, empieza a los 15 ms). Receta 2.3; la versión soft con LPF a 2,400 Hz, la hard con Distructor y agudos abiertos.
- `bumper_mech`: nivel 3, 3 variaciones, `max_s=0.095`. Capas `bobina` (Fruit Kick, 65 ms) y `aro` (DX10 en G5 = 67, 40 ms). Receta 3; variaciones con `vels` (1.0, 0.93, 0.97) y `offsets_ms` del aro (0, 1, 2).
- `sling`: nivel 2, 3 variaciones, `max_s=0.06`. Capas `goma` (3x Osc con ruido, 28 ms), `bobina` (Fruit Kick, 35 ms) y `ping` (DX10, 30 ms, vel 0.4). Receta 4; el barrido de filtro de la goma con Distructor o EQ 2 automatizado dentro del patrón.
- `target_mech`: nivel 3, 2 variaciones, `max_s=0.075`. Capas `tok` (DX10, 60 ms) y `ruido` (3x Osc, 20 ms). Receta 5.
- `drain`: nivel 4, 1 variación, `max_s=0.45`. Capas `caida` (DX10: G4 = 55 a 0 ms, D4 = 50 a 95 ms y A3 = 45 a 190 ms, cada nota de 90 ms) y `canaleta` (Fruit Kick, 100 ms, empieza a los 300 ms). Receta 11.
- `game_over`: nivel 5, **estéreo**, 1 variación, 2 compases, `max_s=1.4`. Capas `melodia` (DX10 o FLEX: G4 = 55, F#4 = 54 y F4 = 53 de 250 ms cada una, a 0, 280 y 560 ms, y E4 = 52 de 500 ms a 840 ms) y `apagado` (3x Osc con ruido, 300 ms, empieza a los 1,050 ms). Receta 11.

- [ ] **Step 1: Agregar los 9 sonidos a `sounds.py`.**
- [ ] **Step 2: Correr las pruebas del catálogo.** Run: `python -m pytest Audio/herramientas/tests/test_sounds.py -q` → PASS (en particular `test_inserts_fit`: 20 capas + 10 sonidos = 30).
- [ ] **Step 3: Generar los `.mid`.** Run: `python Audio/herramientas/gen_midi.py mecanica` → 20 archivos `.mid` y `posiciones.txt` con 10 líneas.
- [ ] **Step 4: Escribir una ficha por canal y por bus en `Audio/recetas/mecanica.md`** con los valores de la receta indicada, cambiando Sytrus por DX10 (la relación de cada operador se aproxima con COARSE y FINE del modulador) y Transient Processor por envolventes más cortas y el Fruity Limiter del bus.
- [ ] **Step 5: Commit**

```bash
git add Audio/herramientas/sounds.py Audio/midi/mecanica Audio/recetas/mecanica.md
git commit -m "Audio: catalogo, .mid y recetas del bloque 1"
```

---

### Task 5: Producir el bloque 1 en FL

**Files:**
- Modify: `Audio/fl/mecanica.flp`, `Audio/recetas/mecanica.md` (ajustes que pida Aldo)
- Create (salida): los `.wav` y `.m4a` de los 9 sonidos; `sfx_manifest.json` actualizado
- Modify: `BITACORA.md` (sección del 2 de diciembre: qué se hizo, cómo se ajustan las perillas, qué sigue)

**Interfaces:**
- Consumes: los `.mid`, `posiciones.txt` y las fichas de Task 4; el CLI de Task 2; la forma de trabajo confirmada en Task 3.
- Produces: el bloque 1 completo en el manifiesto (10 sonidos, 18 archivos), del que va a partir el diseño del motor de audio del juego.

- [ ] **Step 1: Armar los 9 sonidos** con la misma estructura que `flipper_up` (canales, inserts, buses, patrones, `.mid` importados y pistas del playlist en los compases de `posiciones.txt`), ajustando las perillas como se decidió en Task 3. Guardar después de cada sonido.
- [ ] **Step 2: Exportar y procesar.** Igual que en Task 3, pasos 5 y 6. Expected: 18 archivos `.m4a`, el manifiesto con 10 sonidos y código de salida 0. Los avisos de nivel se corrigen con el fader del bus y se vuelve a exportar.
- [ ] **Step 3: Revisión de Aldo.** Escucha el carrete completo en FL. Antes, la prueba de bocina de celular de la guía (sección 8.2): el EQ 2 del Master con HPF a 250 Hz y LPF a 6,500 Hz; ningún sonido debe desaparecer. Se apaga antes de exportar. Los cambios se hacen en la capa que toque y se repiten el paso 2 y esta revisión.
- [ ] **Step 4: Actualizar `BITACORA.md`.**
- [ ] **Step 5: Commit** cuando Aldo apruebe el bloque.

```bash
git add Audio pindungeon-daily/public/assets/sfx BITACORA.md
git commit -m "Audio: bloque 1 de efectos de sonido producido en FL"
```
