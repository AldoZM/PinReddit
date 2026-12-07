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

### `flipper_down` (nivel 1, 2 variaciones, 30 a 45 ms, mono)

Misma estructura que `flipper_up` (receta 1, versión Down).

**Canal `flipper_down · clic`**: 3x Osc igual que el de `flipper_up` (nota con velocidad 0.5, unos −6 dB).
- Insert: EQ 2 con Low pass en 2,200 Hz (suena a paleta que reposa en el tope de goma).

**Canal `flipper_down · bobina`**: Fruit Kick 150 → 65 Hz, la caída de tono más corta que en Up; la nota dura 30 ms.
- Insert: EQ 2 con High pass en 55 Hz y −3 dB en 350 Hz.

**Bus `sfx_flipper_down`**: Convolver con `gabinete_35ms.wav` (wet −15 dB) y Limiter con techo −1 dB. Fader: pico entre −10 y −7 dBFS (nivel 1).

### `plunger_tick` (nivel 2, 1 variación, 25 ms, mono)

**Canal `plunger_tick · tick`**: Fruity DX10 (receta 2.1), nota C6.
- Modulador con relación ≈ 3.7 (COARSE y FINE del modulador), cantidad de FM ≈ 35 %.
- Envolvente de volumen: ataque 0, caída 22 ms, sostenido 0.
- Caída de tono de +600 cents a 0 en 12 ms (envolvente de PITCH del canal en Channel settings).
- Insert: EQ 2 con High pass en 800 Hz.

**Bus `sfx_plunger_tick`**: Limiter con techo −1 dB. En el juego se sube el `playbackRate` de 0.85 a 1.45 en cada 10 % de carga.

### `plunger_release_soft` y `plunger_release_hard` (nivel 3, 1 variación, 160 a 240 ms, mono)

**Canal `<sonido> · resorte`**: Fruity DX10 (receta 2.3), relación del modulador ≈ 2.4, FM ≈ 45 %.
- Envolvente de PITCH del canal: sube +900 cents en 25 ms y baja a −200 cents en 120 ms.
- Insert: Fruity Convolver con un IR de resorte recortado a 140 ms (`Patches/Impulses/Spring Reverb`), wet 25 %.

**Canal `<sonido> · golpe`**: Fruit Kick 300 → 110 Hz, la nota empieza a los 15 ms y dura 30 ms.

**Diferencias:**
- `soft`: EQ 2 en el bus con Low pass en 2,400 Hz.
- `hard`: agudos abiertos hasta 10 kHz y Distructor con saturación ligera en el bus.

**Bus**: Limiter con techo −1 dB. Fader: pico entre −4 y −2.5 dBFS (nivel 3).

### `bumper_mech` (nivel 3, 3 variaciones, 70 a 95 ms, mono)

**Canal `bumper_mech · bobina`**: Fruit Kick 320 → 95 Hz, caída de tono ≈ 22 ms, click 25 %; la nota dura 65 ms.
- Insert: Fruity WaveShaper con un arco suave convexo (más armónicos de 150 a 400 Hz, que se oyen en bocinas de celular).

**Canal `bumper_mech · aro`**: Fruity DX10 en G5, relación del modulador ≈ 4.1, FM ≈ 55 %, caída de volumen 40 ms.
- Insert: EQ 2 con High pass en 1,100 Hz.

**Variaciones:** velocidades 1.0, 0.93 y 0.97; el aro se retrasa 0, 1 y 2 ms.

**Bus `sfx_bumper_mech`**: Convolver con `gabinete_35ms.wav` y Limiter con techo −1 dB. Pico entre −4 y −2.5 dBFS.

### `sling` (nivel 2, 3 variaciones, 45 a 60 ms, mono)

**Canal `sling · goma`**: 3x Osc con ruido, caída de volumen 28 ms.
- Insert: EQ 2 con una banda Band pass (Q ≈ 3) cuya frecuencia sube de 750 a 2,400 Hz en 25 ms, automatizada dentro del patrón (o el filtro de Distructor).

**Canal `sling · bobina`**: Fruit Kick 210 → 115 Hz; la nota dura 35 ms.

**Canal `sling · ping`**: Fruity DX10 en C6, 30 ms, velocidad 0.4 (unos −8 dB).

**Bus `sfx_sling`**: Limiter con techo −1 dB. Pico entre −6 y −4 dBFS.

### `target_mech` (nivel 3, 2 variaciones, 55 a 75 ms, mono)

**Canal `target_mech · tok`**: Fruity DX10 en C6, relación del modulador ≈ 2.8, FM ≈ 60 %, caída 60 ms.
- Insert: EQ 2 con Band pass en 1,300 Hz (sustituye al filtro BP de Sytrus).

**Canal `target_mech · ruido`**: 3x Osc con ruido, 20 ms, en el mismo Band pass de 1,300 Hz.

**Bus `sfx_target_mech`**: Limiter con techo −1 dB. Pico entre −4 y −2.5 dBFS.

### `drain` (nivel 4, 1 variación, ~420 ms, mono)

**Canal `drain · caida`**: Fruity DX10 con onda suave (receta 11): G4, D4 y A3 de 90 ms cada una, a 0, 95 y 190 ms.

**Canal `drain · canaleta`**: Fruit Kick a ~120 Hz; la nota empieza a los 300 ms y dura 100 ms.
- Insert: EQ 2 con Low pass en 600 Hz.

**Bus `sfx_drain`**: Limiter con techo −1 dB. Pico entre −2.5 y −1.5 dBFS.

### `game_over` (nivel 5, 1 variación, ~1.4 s, estéreo)

**Canal `game_over · melodia`**: Fruity DX10: G4, F#4 y F4 de 250 ms (a 0, 280 y 560 ms) y E4 de 500 ms (a 840 ms), con vibrato leve en la última (LFO de PITCH del canal).

**Canal `game_over · apagado`**: 3x Osc con ruido, empieza a los 1,050 ms y dura 300 ms.
- Insert: EQ 2 con Low pass que baja de 2,000 a 150 Hz (automatizado dentro del patrón).

**Bus `sfx_game_over`**: Fruity Reeverb 2 corto para dar estéreo y Limiter con techo −1 dB. Pico entre −3 y −1 dBFS.

## Sonidos del menú (proyecto `menu`)

No tienen canales propios: `Audio/herramientas/build_menu_sfx.py` toca sus notas en canales de este proyecto (tabla `SOURCE` del script) y renderiza con FL por línea de comandos, con FL cerrado. Después: `python Audio/herramientas/process_render.py menu`.
