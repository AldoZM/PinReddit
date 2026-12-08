# Soundtrack de PinReddit / PinDungeon Daily (FL Studio 2025)

Música 100% original producida con **FL Studio 2025** (`FL64.exe 25.1.6`, plugins nativos: `Sytrus`, `DirectWave`, `FL Keys`, `Fruity Reeverb 2`, `Fruity Limiter` y muestras de fábrica `Packs\Drums`). Cada tema tiene proyecto editable `.flp`, partitura `.mid`, máster `.wav` (48 kHz estéreo, loop sin costura extraído de la 2.ª vuelta con colas naturales de reverb) y assets web `.ogg` (Opus 64k) + `.m4a` (AAC-LC 96k) integrados en `pindungeon-daily/public/assets/music/`.

## Catálogo de pistas (7 temas)

| Track ID | Uso / Mesa | Género | Tonalidad | BPM | Compases | Duración loop |
|---|---|---|---|---:|---:|---:|
| `main_theme` | Menú de inicio (`splash.ts`) | Marcha de bruja en mazmorra: ostinato de clavecín y *oom-pah* (FLEX) | Re menor | 112 | 32 | 68.57 s |
| `bgm_gemini` | **CRYPT TABLE** (`gemini`) | Gótico barroco con metal (FLEX: órgano, clavecín, guitarras con distorsión), en *slowed + reverb* | E menor armónica (sonando ~3 semitonos abajo) | 112 | 32 | 68.57 s |
| `bgm_ciberciudad` | **NEON CITY** (`ciberciudad`) | Synthwave cálido con coro oscuro a medio tiempo (FLEX + LinnDrum), en *slowed + reverb* | B menor (sonando ~3 semitonos abajo) | 85 | 32 | 90.35 s |
| `bgm_espacio` | **SPACE STATION** (`espacio`) | Ciencia ficción retro (FLEX: lead, arpegio láser, celesta, theremín), en *slowed + reverb* | C menor / Eb mayor (sonando ~3 semitonos abajo) | 110 | 32 | 69.82 s |
| `bgm_templo` | **JUNGLE TEMPLE** (`templo`) | Swing de selva oscuro en *slowed + reverb* (FLEX) | La menor (sonando ~3 semitonos abajo) | 115 | 32 | 66.78 s |
| `bgm_nocturna` | **NIGHT CITY** (`nocturna`) | Balada de sintetizadores estilo Blade Runner (FLEX) | D menor | 72 | 32 | 106.67 s |
| `bgm_piano` | **GRAND PIANO** (`mapa_06_piano`) | Concierto Piano Virtuoso / Órgano Sinfónico | C menor / Eb mayor | 136 | 32 | 56.47 s |

## Estructura de archivos

- `flp/*.flp`: proyectos nativos editables de FL Studio 2025 (patrones nombrados, Playlist en modo Song, Mixer con Reverb/Limiter).
- `midi/*.mid`: respaldo MIDI multi-pista sincronizado.
- `masters_wav/*.wav`: másteres 48 kHz estéreo nivelados (~`-13` a `-14.5 LUFS`, pico seguro `≤ -1.1 dBTP`, salto de borde `0.0000`).
- `tools/`: generadores reproducibles (`flp_studio_engine.py`, `music_helpers.py`, `compose_batch1.py`, `compose_batch2.py`, `compose_batch3.py`).
- `pindungeon-daily/public/assets/music/`: loops web `.ogg` + `.m4a` listos para Devvit Web e itch.io.

## `bgm_nocturna` y `bgm_ciberciudad`: rehechas con FLEX (7 de diciembre)

- Scripts propios: `tools/compose_nocturna_balada.py` y `tools/compose_neon_city.py` (renderizan el loop; con `--web` también escriben los archivos del juego). Ya no salen de `compose_batch2.py` ni `compose_batch3.py`: **no volver a correr esos dos para estas pistas**.
- Los presets de FLEX solo se cargan desde FL (Replace > FLEX > buscar). Están guardados en tres bancos que el generador lee: `flp/flex_bank.flp` (General Midi Library), `flp/flex_bank_synth.flp` (Arksun Cityscape, Core Synths, Olbaid) y `flp/flex_bank_neon.flp` (plucks, voces, bajos y 808). En un `ChannelSpec` se usa `kind="flex"` y el nombre del preset como `source`.
- Algunos presets no suenan en la nota escrita: los bajos de Core Synths y los 808 suenan dos octavas abajo, Creeper Drone una octava abajo, y 5th Saw Wave, PLK Hermia y Underworld Sky una octava arriba. Cada script lo compensa.

## `main_theme`: Main Theme nueva (7 de diciembre)

- Referencias de estilo de Aldo: Banjo-Kazooie "Gruntilda's Lair" para empezar (melodía traviesa y tenebrosa, *oom-pah*) y Terraria "Dungeon" para el patrón (un ostinato oscuro que nunca para y capas encima). Melodías propias.
- `python tools/compose_main_theme.py --web`. Presets en `flp/flex_bank_main.flp` (`tools/make_flex_bank_main.py`): Church Org.1, Celeste, Pizzcato Strings y Timpani son los estados reales de `bgm_piano.flp`; Tuba, Bassoon, Harpsichord, Music Box, Oboe, Contrabass, Choir Aahs y Strings 1 son clones por nombre. Glockenspiel y Clarinet no existen en el paquete. Todos suenan en la nota escrita (medido con un La3).

## `bgm_gemini` y `bgm_espacio`: Crypt Table y Space Station con FLEX (7 de diciembre)

- Sin referencias nuevas: mismas melodías, armonía y forma que las versiones de Sytrus. `tools/compose_crypt_table.py` y `tools/compose_space_station.py` llaman a `build_bgm_gemini()` (`compose_batch1.py`) y `build_bgm_espacio()` (`compose_batch2.py`), cambian los canales por presets de FLEX y corrigen la octava de los que en Sytrus no sonaban en la nota escrita. **No volver a correr `compose_batch1.py` ni `compose_batch2.py`** para el juego: reescriben estas pistas (y la Main Theme y Neon City) con Sytrus.
- Capas nuevas: en Crypt Table una guitarra con distorsión en galope con acordes de quinta y timbales en cada cambio de acorde; en Space Station un theremín con las notas largas del lead y voces espaciales en las partes B y C.
- Banco nuevo `flp/flex_bank_crypt.flp` (`tools/make_flex_bank_crypt.py`): Distortion Guitar, Overdriven Guitar, Synth Bass 1, Synth Bass 2 y Reed Organ. Todo suena en la nota escrita salvo BAS Pulse Atrik y BAS Dark SQ (dos octavas abajo). Dystopian Lead suena unos 15 dB más bajo que el resto: va al volumen 1.0.
- Aldo eligió las dos en *slowed*. Cadena:
  `python tools/compose_crypt_table.py` y luego `python tools/make_slowed.py bgm_gemini 134 32 112 --web --web-as bgm_gemini` (56/67 de velocidad).
  `python tools/compose_space_station.py` y luego `python tools/make_slowed.py bgm_espacio 132 32 110 --soft-limit --web --web-as bgm_espacio` (5/6). `--soft-limit` redondea los picos de la batería muestra por muestra (toca el 1.4 % de las muestras) para que llegue a -15.5 sin costura.
- Las versiones de Sytrus quedan como `masters_wav/bgm_gemini_sytrus.wav` y `masters_wav/bgm_espacio_sytrus.wav` (sin subir).

## `bgm_ciberciudad`: slowed (7 de diciembre)

Aldo la prefirió en *slowed + reverb*. El máster original (`masters_wav/bgm_ciberciudad.wav`, 100 BPM) sigue siendo la fuente; el juego usa `masters_wav/bgm_ciberciudad_slowed.wav` (85 BPM, -2.81 semitonos):
`python tools/make_slowed.py bgm_ciberciudad 100 32 85 --web --web-as bgm_ciberciudad`

## `bgm_templo`: Jungle Temple nueva (7 de diciembre)

- Referencias de estilo de Aldo: "DK Island Swing" (Donkey Kong Country) y "Jungle" de Terraria. Lo que pidió: lo rápido de DK, sin volverla alegre (una versión en mayor se rechazó), luego "un poco más dark" y al final *slowed*.
- Cadena: `tools/compose_jungle_temple.py --dark` (138 BPM, La menor natural, 32 compases) escribe `masters_wav/bgm_templo_dark.wav`; después `python tools/make_slowed.py bgm_templo_dark 138 32 115 --out bgm_templo --web` la pone a 5/6 de velocidad (115 BPM, -3.16 semitonos) con reverb circular y escribe el máster y los archivos del juego. **No correr `compose_jungle_temple.py` sin `--dark`** para el juego: esa es la versión rápida sin oscurecer.
- Presets FLEX en `flp/flex_bank_jungle.flp`, hecho sin abrir FL con `tools/make_flex_bank_jungle.py`: FLEX carga el sonido por el nombre guardado en el estado, así que se clona el estado de Warm Pad con otro nombre (las perillas quedan las de Warm Pad). Nombres que sí existen: Marimba, Steel Drums, Pan Flute, Kalimba, Slap Bass 1, Brass Section 1, Strings 1, Choir Aahs, Taiko, Trumpet, French Horns. No existen: Brass Section, Strings, String Ensemble 1, Brass 1.
- La versión rápida sin oscurecer (aprobada antes del cambio a dark) está en `respaldos/templo_rapida_138/`.

## `bgm_piano`: editado a mano en FL (FLEX en vez de Sytrus)

El 6 de diciembre los cuatro canales de Sytrus del piano (que en FL Fruity Edition 26 está en modo de prueba) se cambiaron en FL por presets de **FLEX** del paquete *General Midi Library*: `Church Org.1` (órgano), `Pizzcato Strings` (así viene escrito en el paquete), `Timpani` y `Celeste`. Volumen de canal 0.519, 0.573, 0.617 y 0.525; paneo 0, -0.26, -0.16 y +0.28.

- **No volver a correr `compose_batch3.py` para `bgm_piano`:** reconstruye el `.flp` desde el código con Sytrus y borra este cambio.
- Para regenerar el loop del juego: en FL, File > Export > WAV con *Tail: Leave remainder*, y luego
  `python tools/loop_from_render.py <render.wav> bgm_piano 136 32`
  (suma la cola de reverb al inicio, nivela a -15.5 y escribe `masters_wav/` y los `.ogg`/`.m4a` del juego).

## Re-renderizar desde línea de comandos

```powershell
python C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Audio\musica\tools\compose_batch1.py
python C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Audio\musica\tools\compose_batch2.py
python C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Audio\musica\tools\compose_batch3.py
```

## Integración en `pindungeon-daily`

- `src/client/audio/musicaReglas.ts`: registro de pistas, mapeo `mesa -> track`, perfiles de *ducking* en eventos mayores (`lock`, `portal`, `skill`, `balcon`/`hotel`, `drain`, `game_over`), recorte de bucle AAC y estado de silencio persistido (`pdd_music_muted`).
- `src/client/audio/musica.ts`: reproductor Web Audio API sin costuras (`AudioBufferSourceNode.loop`), desbloqueo automático al primer toque/tecla (Safari iOS / Reddit WebView), pausa al ocultar pestaña (`visibilitychange`) y fallback automático `.ogg` ↔ `.m4a`.
- Botón pixel-art `BGM` / `MUTE` y atajo de teclado `N` tanto en el menú (`splash.ts`) como en el juego (`gameShell.ts` + `juegoGemini.js`).
