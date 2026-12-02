# Recetas: `mecanica.flp`

Golpes mecánicos comunes a las 5 mesas. Diseño: `docs/superpowers/specs/2026-12-02-efectos-sonido-fl-design.md`. Valores de partida: `docs/GUIA_SFX_PINBALL_FL_STUDIO.md` (con Sytrus cambiado por Fruity DX10 y Transient Processor quitado).

## Proyecto

- Tempo **120 BPM**. El controlador de audio de FL ("Controlador primario de sonido") solo abre a 44,100 Hz, así que FL exporta a 44.1 kHz y `process_render.py` remuestrea a **48,000 Hz**.
- **Una capa = un canal** `<sonido> · <capa>` con **su propio insert**, mandado solo al bus del sonido. **Un sonido = un insert bus** `sfx_<sonido>` → Master, **un patrón** `<sonido>` y **una pista del playlist** `<sonido>`. Un mismo color para todo lo de un sonido.
- Notas: cada `.mid` de `Audio/midi/mecanica/` se importa en el piano roll de su canal, con el patrón del sonido activo (clic derecho en el nombre del canal > Piano roll > menú del piano roll > File > Import MIDI file). Ctrl+S después de cada importación.
- Playlist: cada patrón en su pista, en el compás que indica `Audio/midi/mecanica/posiciones.txt`.
- Perillas: por la conexión MCP (probado en `flipper_up` el 2026-12-02, sin congelar FL tras el arreglo de la pausa de 20 ms). Los valores van **normalizados de 0 a 1**; cada ficha da el valor normalizado y entre paréntesis lo que muestra FL. A mano: clic derecho en la perilla > Type in value… y escribir el valor normalizado.
- Escalas medidas (render + análisis de tono):
  - EQ 2, nivel de banda: `0.5 + dB/36` (−18 a +18 dB). Tipo de banda: 0 Disabled, 0.1429 Low pass, 0.2857 Band pass, 0.4286 High pass, 0.5714 Notch, 0.7143 Low shelf, 0.8571 Peaking, 1.0 High shelf. La frecuencia se lee en Hz al escribirla.
  - Fruit Kick con la nota C5: MAX en 0 % ≈ 1,020 Hz y baja 1 octava por cada 33 % (en 0.0 = −67 % ≈ 255 Hz, el mínimo posible). MIN en 0 % ≈ 70 Hz y sube 1 octava por cada 100 %. La capa dura lo que la nota del `.mid`, así que AMP DECAY solo da forma dentro de esa duración.
  - Envolvente de volumen y caída del Fruit Kick: FL solo muestra %; los tiempos de abajo son medidos en el render.
  - Fader de un insert: 0.8 = 0 dB. **No usar la unidad `db` del MCP para faders**: convierte como si fuera lineal (pedir −3.5 dB bajó ~8 dB). Usar el valor normalizado.
- Efectos: cargarlos con el mouse (ranura del insert > menú de plugins); el MCP no carga plugins. Después sus perillas sí van por MCP (`slot` 0 = ranura 1).

## Exportar

File > Export > WAV a `Audio/render/mecanica/`:
- **Split mixer tracks: ON**
- WAV 24-bit, 48,000 Hz
- Tail: Leave remainder
- HQ for all plugins: ON
- Mode: **Full song**.
- Nombre que da FL a cada archivo: `mecanica_<nombre del insert>.wav` (por ejemplo `mecanica_sfx_flipper_up.wav`; también salen `mecanica_Master.wav`, `mecanica_Current.wav` y uno por capa). El procesador solo lee el del bus `sfx_<sonido>`.

Luego: `python Audio/herramientas/process_render.py mecanica`.

## Sonidos

### `flipper_up` (nivel 2, 3 variaciones, ~66 ms, mono)

**Canal `flipper_up · clic`**: 3x Osc
- OSC 1: forma **Noise**, volumen 100 %. OSC 2 y OSC 3: volumen 0 %.
- Channel settings > INS (envolvente de VOL activada, `Use envelope` = 1.0): DEL 0, ATT 0, HOLD 0.05 (5 %), DEC 0.12 (12 %), SUS 0, REL 0.05 (5 %). Medido: 25 ms sobre −20 dB, 35 ms sobre −40 dB.
- Insert `flipper_up · clic`: Fruity Parametric EQ 2. Banda 1 High pass (21 = 0.4286) en 1,400 Hz (7 = 0.6150). Banda 6 Peaking +4 dB (5 = 0.6111) en 3,200 Hz (12 = 0.7347), ancho por defecto. Banda 7 Low pass (27 = 0.1429) en 11,000 Hz (13 = 0.9135).

**Canal `flipper_up · bobina`**: Fruit Kick
- MAX 0.0 (−67 %, ≈255 Hz; 240 Hz queda fuera del rango), MIN 0.58 (16 %, ≈78 Hz), FREQ DECAY 0.22 (22 %), AMP DECAY 0.25 (25 %), CLICK 0.15 (16 %), DIST 0.10 (10 %). Medido: llega a ~75 Hz a los 12 ms y se queda ahí; 43 ms sobre −20 dB.
- Insert `flipper_up · bobina`: Fruity Parametric EQ 2. Banda 1 High pass (21 = 0.4286) en 55 Hz (7 = 0.1464). Banda 3 Peaking −3 dB (2 = 0.4167) en 350 Hz (9 = 0.4143).

**Bus `sfx_flipper_up`**
- Fruity Convolver (ranura 1): IR `Audio/ir/gabinete_35ms.wav` (ruido de 250 Hz a 6 kHz con caída de 7 ms y 5 reflexiones tempranas; se genera con `python Audio/herramientas/make_ir.py`), cargado con File > Load sample. Dry 1.0 (0 dB), Wet 0.75 (−15 dB, ≈12 % de amplitud).
- Fruity Limiter (ranura 2): Ceiling 0.4667 (−1.0 dB), Attack 0.05 (0.73 ms), Gain 0.5 (0 dB).
- Fader: 0.725 normalizado. Picos procesados: −5.3, −6.0 y −5.2 dBFS (el ruido del clic cambia en cada render, ±0.7 dB).
- Color de canales e inserts: `#D68C3C`.
