# Diseño: efectos de sonido de PinReddit producidos en FL Studio

Fecha: 2026-12-02
Base: `docs/INVESTIGACION_SONIDO_PINBALL.md` y `docs/GUIA_SFX_PINBALL_FL_STUDIO.md` (rama `docs/investigacion-sonido-fl-studio`, commit 00e663c).

## Para qué

PinReddit no tiene audio. Aldo quiere sus propios efectos de sonido hechos en su FL Studio, con una identidad sonora por mesa (futurista, jungla, espacio, etc.). La música viene después, en otro diseño.

La condición de Aldo para el trabajo en FL: **cada capa de cada sonido va en su propio canal, con su propio insert del mixer y su propio patrón**, para poder cambiar una capa o agregarle una nota sin tocar lo demás.

## Metas

- Todos los efectos del inventario (abajo) producidos en FL, editables capa por capa.
- Un camino repetible de FL al juego: exportar, cortar, revisar niveles y convertir con un solo script.
- Los mismos golpes mecánicos en las 5 mesas y una capa electrónica propia en cada mesa.

## No metas

- Música de fondo (siguiente diseño).
- El motor de audio en el juego (Web Audio, paneo, escalada de notas en rachas, botón de silencio): es el siguiente proyecto y lleva su propio diseño. Aquí solo se entregan los archivos y su manifiesto.
- Sonido distinto por bola (queda para el final, si sobra tiempo).
- Foley grabado: Fruity Edition no graba audio y Edison está en prueba.

## Lo que lo haría un fracaso aunque funcione

- Que cambiar una capa obligue a rehacer el sonido entero (rompe la condición de Aldo).
- Que los archivos lleguen al juego con silencio al inicio (el flipper se sentiría tarde).
- Que un clic de menú suene igual de fuerte que un premio grande.
- Usar plugins en prueba (TRIAL): el proyecto no se podría volver a abrir igual.

## Restricciones

- **FL Studio 2026 Fruity Edition 26.1.3.** Desbloqueados: 3x Osc, Fruity DX10 (FM), Fruit Kick, FLEX, Patcher, Fruity Convolver, Distructor, Fruity WaveShaper, Fruity Limiter, Fruity Parametric EQ 2, Fruity Reeverb 2, Fruity Phaser. **En prueba, no se usan:** Sytrus, Edison y Transient Processor.
- Reemplazos de la guía: Sytrus → **Fruity DX10** (campanas, chimes, resortes FM) o 3x Osc; Transient Processor → envolventes cortas de Fruit Kick y 3x Osc más Fruity Limiter; Edison → el script de corte (abajo).
- El mixer tiene 125 inserts por proyecto.
- El MCP de FL congela FL al escribir notas o cambiar de patrón. Las notas entran como `.mid` importados desde el piano roll de cada canal.
- Hackathon: cierra el 2026-12-08. El motor de audio del juego también tiene que entrar antes.

## Enfoques considerados

1. **Un solo proyecto con todo.** Descartado: entre 100 y 150 canales no caben en 125 inserts, y es difícil de navegar.
2. **Un proyecto por sonido (unos 50 `.flp`).** Cada sonido queda muy aislado, pero son demasiados archivos que abrir y exportar.
3. **Seis proyectos: `mecanica` y uno por mesa.** **Elegido por Aldo.** Cada proyecto cabe en el mixer y agrupa lo que se edita junto.

## Cómo se organiza

### Carpetas (en la raíz del repo)

```
Audio/
  fl/            mecanica.flp, espacio.flp, gemini.flp, ciberciudad.flp, templo.flp, nocturna.flp
  midi/<proyecto>/NN-<sonido>-<capa>.mid
  recetas/<proyecto>.md      ajustes de cada canal (plugin, perillas, efectos del insert)
  herramientas/generar_midi.py, procesar_render.py
  render/<proyecto>/         lo que exporta FL (se ignora en git)
  masters_wav/               WAV finales recortados, 48 kHz (se suben al repo)
pindungeon-daily/public/assets/sfx/   .m4a para el juego + sfx_manifest.json
```

### Dentro de cada proyecto

- **Una capa = un canal** del channel rack, con nombre `<sonido> · <capa>` (por ejemplo `flipper_up · clic`, `flipper_up · bobina`), mandado a **su propio insert** con el mismo nombre. Los efectos propios de la capa van en ese insert.
- **Un sonido = un bus**: los inserts de sus capas van solo a un insert bus llamado igual que el archivo final (`sfx_flipper_up`). El bus lleva lo común del sonido (el Convolver de gabinete en los mecánicos) y su fader fija el nivel del sonido. Del bus sale al Master.
- **Un sonido = un patrón** con el nombre del sonido, que contiene las notas de todas sus capas. Cada capa se importa con su `.mid` dentro de ese patrón.
- **Un sonido = una pista del playlist**, con su nombre y el patrón colocado en su compás. Los sonidos van uno tras otro (120 BPM, un compás = 2 s), así que al darle play se escuchan todos en orden, como un carrete de prueba.
- **Variaciones** (`_01`, `_02`, `_03`): dentro del mismo patrón, una por compás. Se distinguen por la velocidad de la nota y por desfasar unos milisegundos las capas entre sí (a 120 BPM y 480 ticks por negra, un tick ≈ 1 ms). El juego después agrega un pequeño cambio de tono al azar.
- Tempo **120 BPM** y audio a **48 kHz** (como en la guía).
- Colores: una paleta por proyecto, y cada sonido con sus capas del mismo color.

### Exportar y procesar

1. En FL: File > Export > WAV con **"Split mixer tracks"**: sale un WAV por insert y el script solo usa los buses `sfx_*`.
2. `procesar_render.py <proyecto>`:
   - corta cada archivo de bus donde hay silencio largo (≥ 0.6 s), una parte por variación, numeradas en orden;
   - quita el silencio del inicio (0 ms antes del primer sonido) y el del final, con un fade de 5 ms;
   - revisa el pico y el volumen contra los niveles objetivo de la guía (sección 8.1) y avisa qué sonido se sale (el ajuste se hace en el fader del bus, en FL);
   - guarda el WAV en `masters_wav/`, convierte a `.m4a` (AAC, 48 kHz, mono 64 kbps; estéreo 96 kbps solo para fanfarrias) en `public/assets/sfx/` y actualiza `sfx_manifest.json` (nombre, variaciones, duración, pico, canales).
3. `render/` se borra o se ignora; lo que cuenta es `masters_wav/` y los `.m4a`.

### Quién hace qué

- **Claude:** escribe las recetas, genera los `.mid` (con el mismo escritor de MIDI de `ProyectoMusica/medianoche/generar.py`, sin dependencias), arma la estructura de los proyectos en FL (canales, inserts, ruteo y nombres) cuando Aldo no esté usando la PC, procesa el render y mide los niveles.
- **Ajuste de perillas:** primero se prueba con el MCP (`fl_plugin_set_params`) en un canal. Si congela FL, Aldo las ajusta a mano siguiendo la receta del canal.
- **Aldo:** escucha. Cada bloque se aprueba al oírlo en FL; los cambios se hacen en la capa que toque y se vuelve a exportar.

## Inventario por proyecto

**`mecanica.flp`** (común a las 5 mesas)
- Bloque 1 (lo mínimo para que el juego se sienta vivo): `flipper_up` ×3, `flipper_down` ×2, `plunger_tick`, `plunger_release_soft`, `plunger_release_hard`, `bumper_mech` ×3, `sling` ×3, `target_mech` ×2, `drain`, `game_over`.
- Bloque 2: `plunger_max`, `rail_in`, `rail_loop` (loop sin costura), `rail_back`, `rail_out`, `lock_in` (0.80 s exactos), `lock_fire`, `kickout_in` (0.90 s exactos), `kickout_fire`, `valla_save`, `valla_break`, `knocker`, `skill_shot`, `new_record`, `ball_serve`.
- Bloque 3 (detalle): `hit_soft` ×2, `hit_hard` ×2, `nudge`, `ui_move`, `ui_confirm`, `ui_back`, `ui_ball_select`.

**Un proyecto por mesa** (bloque 3): `<mesa>_bumper_c5` y `<mesa>_target_c5` (una sola nota en C5; el juego la sube por la escala de la mesa en las rachas), más el premio propio de la mesa:
- `espacio` (Space Station, espacial y cristalino): `espacio_portal`.
- `gemini` (Crypt Table, cripta oscura): `gemini_balcon` (premio de 10,000).
- `ciberciudad` (Neon City, futurista synthwave): `ciber_portal`.
- `templo` (Jungle Temple, jungla, marimba y madera): `templo_gong`.
- `nocturna` (Night City, ciudad noir, vibráfono): `nocturna_hotel`, `nocturna_metro`.

El carácter de cada mesa sigue la sección 6.2 de la guía, con Sytrus cambiado por DX10 o FLEX.

## Orden

1. Prueba corta en `mecanica.flp` con un solo sonido (`flipper_up`): armar sus canales, buses y patrón, ver si el MCP puede mover perillas, exportar con Split mixer tracks y pasar el script de punta a punta. Esto confirma el camino antes de hacer los demás.
2. Bloque 1 completo. Aldo lo escucha y lo aprueba.
3. Bloque 2.
4. Los 5 proyectos de mesa.
5. Bloque 3 de mecánica.

El motor de audio del juego puede empezar en cuanto exista el bloque 1.

## Decisiones de Claude (Aldo puede cambiarlas)

- Los sonidos de más de 1 s (`game_over`, `new_record`, `rail_loop`, premios de mesa) ocupan 2 compases por variación, para que el corte por silencio no se confunda.
- `rail_loop` no se cierra en FL: el script lo convierte en loop sin costura cruzando el final con el inicio (sin Edison).
- `lock_in` y `kickout_in` salen con su duración exacta (0.80 s y 0.90 s): el script los rellena o recorta a esa medida, porque el juego los sincroniza con la pausa de la física.
- El script tiene una lista con el nivel objetivo (1 a 5 de la guía) y si es mono o estéreo cada sonido.
- Los archivos de FL se reconocen por el nombre del insert bus (`sfx_*`); los inserts de capa se ignoran.

## Lo que decide quien lo construya

- Los valores exactos de cada perilla (la guía da el punto de partida; lo final lo decide el oído de Aldo).
- Los nombres de los colores y el orden de los sonidos en el playlist.
- El umbral exacto de silencio del corte, si 0.6 s falla con algún sonido.
