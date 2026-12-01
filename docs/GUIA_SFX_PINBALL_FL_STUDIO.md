# Guía Detallada de Producción de SFX de Pinball en FL Studio (PinReddit)

Fecha: 2026-11-30  
Proyecto: **PinReddit / PinDungeon Daily** (`pindungeon-daily`)  
Documento base relacionado: [INVESTIGACION_SONIDO_PINBALL.md](./INVESTIGACION_SONIDO_PINBALL.md)  
Objetivo: Manual práctico paso a paso para diseñar, grabar (foley opcional), mezclar, masterizar y exportar por lotes todos los efectos de sonido de PinReddit usando **FL Studio** (solo plugins nativos) y conectarlos de forma óptima a **Web Audio API / Devvit Web**.

---

## 1. Estrategia Central: Cómo Traducir la Investigación a FL Studio

En la investigación vimos que *Space Cadet*, Williams DCS y *Visual Pinball* funcionan gracias a la **Regla de las Dos Capas** (Capa Mecánica + Capa Electrónica). Al producir en FL Studio para un juego web con **5 mesas diarias**, el truco profesional que ahorra 80% de trabajo y hace que el juego suene 3 veces mejor es **exportar algunas capas separadas y mezclarlas en tiempo real desde el código**:

| Tipo de sonido | ¿Horneado (1 archivo) o Separado (2 capas)? | Por qué |
|---|---|---|
| **Flippers, Plunger, Muros, Vallas, Nudge, Drain, Knocker** | **1 archivo horneado (Capa Mecánica universal)** | Son iguales en las 5 mesas; suenan físicos y consistentes siempre. |
| **Pop Bumpers y Blancos (`bumper`, `blanco`)** | **Separado:** 1 golpe mecánico universal (`sfx_bumper_mech`) + 1 nota base electrónica por mesa (`sfx_espacio_bumper_c5`, etc.) | Cuando el jugador encadena un combo (`3 HIT`, `5 HIT`, `10 HIT`), el juego **sube el pitch solo de la capa electrónica** (escala pentatónica) mientras la bobina mecánica mantiene su peso real sin sonar aguda ni artificial ("efecto ardilla"). |
| **Premios grandes, Portales, Skill Shot, Nuevo Récord, Game Over** | **1 archivo horneado por evento/tema** | Son momentos musicales cortos (`0.4–1.4 s`) que necesitan mezcla, compresión y cola de reverb coherentes desde FL Studio. |
| **Rodamiento en riel (`wireform`)** | **1 archivo en loop perfecto sin costura** | El juego controla su volumen y filtro/pitch en tiempo real según la velocidad de `RailRide`. |

---

## 2. Configuración del Proyecto Maestro (`PinReddit_SFX.flp`)

Antes de diseñar el primer sonido, arma esta plantilla en FL Studio. Te evitará problemas de latencia, volumen inconsistente y exportaciones sucias.

### 2.1 Ajustes de Proyecto y Audio
1. **Sample Rate (`Options > Audio Settings`):** configurar a **`48000 Hz`** (48 kHz).
   - *Motivo:* iPhone/iPad (Safari iOS) y casi todos los celulares Android operan nativamente a 48 kHz. Exportar a 48 kHz evita que el navegador haga *resampling* en tiempo real al disparar 8 bumpers seguidos.
2. **Tempo del proyecto:** **`120 BPM`**.
   - *Motivo matemático clave:* a `120 BPM`:
     - `1 Beat` (negra) = **`500 ms`** exactos (`0.5 s`).
     - `1/2 Beat` (corchea) = **`250 ms`**.
     - `1 Step` (semicorchea) = **`125 ms`**.
     - En `fisicaGemini.js`, `TUNING.lockTime = 0.8 s` (`1.6 beats`) y `TUNING.kickoutTime = 0.9 s` (`1.8 beats`). Medir duraciones exactas en la rejilla del Playlist se vuelve inmediato.
3. **Snap de la rejilla:** cambiar a `1/4 step` o `(none)` al alinear transientes de impactos mecánicos.

### 2.2 Arquitectura del Mixer (Buses y Ruteo)

```mermaid
flowchart LR
    I1["Insert 1: MEC_Transiente"] --> B4["Insert 4: BUS_MECANICO (Mono)"]
    I2["Insert 2: MEC_Cuerpo"] --> B4
    I3["Insert 3: MEC_Foley"] --> B4
    I5["Insert 5: ELEC_Synth"] --> B6["Insert 6: BUS_ELECTRONICO"]
    I7["Insert 7: BUS_FANFARRIAS (Estereo)"] --> M["MASTER"]
    B4 --> M
    B6 --> M
    M --> E["Edison (Captura/Revision)"]
```

Configura los Inserts del Mixer así (para rutear un Insert a un Bus: selecciona el Insert origen, haz clic derecho en la flecha inferior del Bus destino y elige **`Route to this track only`**):

| Insert | Nombre | Estéreo / Mono | Cadena de plugins nativos recomendada | Uso |
|---|---|---|---|---|
| **1** | `MEC_Transiente` | Mono | `Fruity Parametric EQ 2` (HPF 800 Hz) → `Transient Processor` (Attack +20% a +40%) | Clics metálicos, micro-switches, ataque de bobinas. |
| **2** | `MEC_Cuerpo` | Mono | `Fruity Parametric EQ 2` (HPF 45 Hz, realce leve 120–180 Hz) → `Fruity Waveshaper` (saturación suave) | Peso grave del solenoide, golpe de madera/gabinete. |
| **3** | `MEC_Foley` | Mono | `Fruity Parametric EQ 2` (limpieza) → `Transient Processor` | Grabaciones caseras (resortes, canicas, engrapadora). |
| **4** | **`BUS_MECANICO`** | **Mono** (`Stereo Separation` **100% derecha**) | `Fruity Convolver` (IR de caja/cuarto ultracorto `20–45 ms`, Wet `10–15%`) → `Fruity Limiter` (compresión pegamento suave 2:1) | Une las 3 capas mecánicas para que suenen dentro del mismo gabinete de pinball. |
| **5** | `ELEC_Synth` | Mono (para notas base) | `Distructor` (crusher/filtro opcional) → `Fruity Parametric EQ 2` (HPF 180 Hz para no chocar con el cuerpo mecánico) | `Sytrus`, `3x Osc`, `FLEX` para bumpers, blancos, rollovers. |
| **6** | **`BUS_ELECTRONICO`** | Mono / Estéreo leve | `Fruity Reverb 2` (Decay `0.35 s`, Low Cut `400 Hz`, Wet `8–12%`) | Da aire arcade sin crear colas largas que ensucien rebotes rápidos. |
| **7** | **`BUS_FANFARRIAS`** | **Estéreo** (moderado) | `Fruity Parametric EQ 2` → `Fruity Reverb 2` (`0.6–0.9 s`, Wet `15%`) → `Fruity Limiter` | `skill`, `balcon`, `new_record`, `game_over`, portales `hotel`/`metro`. |
| **10** | `REC_FOLEY` | Mono (Input mic) | **`Edison`** en Slot 1 (activar modo *On input* o *Now*) | Grabar foley casero sin ruido de efectos del Master. |
| **Master** | **`Master`** | Estéreo | 1) `Fruity Parametric EQ 2` (HPF estricto a `35 Hz` 24 dB/oct)<br>2) `Fruity Limiter` (Ceiling **`-1.0 dB`**, Gain `0 dB`, sin comprimir fuerte)<br>3) `Fruity Parametric EQ 2` **(DESACTIVADO — solo para test "Bocina de Celular")**<br>4) **`Edison`** (para muestreo y exportación por regiones) | Seguridad de picos y control de calidad. |

> **Nota crítica sobre Mono en el Mixer de FL Studio:**  
> En cada canal del Mixer, la perilla **`Stereo Separation`** (justo debajo del EQ de 3 bandas) funciona así:
> - **Giro completo a la DERECHA (sentido horario / morado):** suma L+R a **100% MONO**.
> - **Centro:** señal original sin cambios.
> - **Giro a la IZQUIERDA (azul):** ensancha el estéreo (evitar en SFX puntuales de mesa).

---

## 3. Caja de Herramientas: Plugins Nativos de FL Studio para Pinball

No necesitas comprar ningún plugin externo. Todos los sonidos de PinReddit se construyen con herramientas integradas en FL Studio:

| Plugin nativo | Rol exacto en Pinball SFX |
|---|---|
| **`Sytrus`** | Rey absoluto para campanas metálicas FM (chimes, bumpers, targets), barridos láser (*Space Cadet*), resortes metálicos, órganos de cripta y fanfarrias retro 16-bit. |
| **`3x Osc`** | Generación ultrarrápida de **ruido blanco** (transientes de impacto, goma de slingshot, siseo de riel *wireform*) y ondas puras (`sine`/`triangle`/`square`) para sub-golpes de bobinas y UI. |
| **`Fruity Kick`** | Excelente para crear en 10 segundos el golpe grave (*thump*) de un solenoide de flipper, bumper o *nudge* gracias a su barrido de pitch incorporado (`Max Freq → Min Freq`). |
| **`FLEX`** | Presets rápidos de marimba, vibráfono, campanas de hotel, órganos o brass sintético para diferenciar las 5 mesas diarias sin programar cada timbre desde cero. |
| **`Patcher`** | Contenedor para crear tu propio generador reusable de 2 capas o de 5 temas con perillas Macro. |
| **`Edison`** | Editor de audio, grabación de foley, reducción de ruido (`Clean up`), corte al milisegundo, creación de loops sin costura (`Ctrl + L`) y exportación masiva por marcadores (`M` → `Export regions`). |
| **`Transient Processor`** | El secreto para que los golpes de pinball se sientan rápidos y físicos: dispara el ataque (`Attack`) de los primeros `5–15 ms` y recorta resonancias fangosas (`Release`). |
| **`Fruity Waveshaper`** | Distorsión por curva dibujada: convierte un golpe blando en un **Knocker** brutal o da brillo metálico agresivo a chimes y blancos. |
| **`Distructor`** | Módulo todo-en-uno con **`Crusher`** (bitcrusher/sample-rate reduction ideal para el pixel art Endesga 32 de PinReddit), saturación y filtros de FLEX. |
| **`Fruity Convolver`** | Reverb por convolución (Impulse Responses). Con un IR de **resorte (Spring)** o de **caja de madera pequeña** convierte cualquier sinte seco en una pieza real dentro de una máquina arcade. |
| **`Fruity Parametric EQ 2`** | Limpieza de frecuencias (separar el golpe mecánico `< 250 Hz` de los tonos electrónicos `> 400 Hz` y del clic `2–6 kHz`). |
| **`Fruity Limiter`** | Protección de techo en `-1.0 dBTP` para evitar clipeo en bocinas de celular. |

---

## 4. Taller de Foley Casero (Opcional) + Limpieza Profesional en Edison

Si quieres que la **Capa Mecánica** tenga textura orgánica real (incluso mezclada al 30% con síntesis), puedes grabar en 15 minutos con un micrófono o la grabadora de voz del celular (en el cuarto más silencioso, acercando el mic a `5–15 cm` del objeto):

### 4.1 Tabla de Objetos Caseros → Sonido de Pinball

| Sonido de pinball | Qué grabar en casa | Cómo grabarlo y procesarlo en FL Studio |
|---|---|---|
| **Solenoide (Flipper / Bumper)** | Engrapadora metálica pesada cerrando en vacío, perforadora de 2 hoyos, palanca de tostador, broche de carpeta metálico grande (*binder clip*). | Hacer 10 golpes seguidos dejando 1 segundo entre cada uno. En FL: cortar el ataque exacto, subir `Transient Processor` Attack y sumar capa grave (`120 Hz`) en `Insert 2`. |
| **Resorte del Plunger** | Tope de puerta flexible de resorte (en la pared), un *Slinky* metálico tensado y soltado, o varillas de un batidor de globo metálico. | Bajar pitch `-3` a `-7 semitonos` en el Channel Sampler (`Pitch` / `Stretch` en modo `Resample`) para que un resorte chico suene a resorte industrial de acero. |
| **Bola rodando / Wireform** | Canica pesada o dado metálico/balero rodando sobre: (a) charola de horno metálica (*wireform*), (b) tabla de picar de madera (*playfield*), (c) borde de sartén/plato metálico. | Aplicar `EQ 2` pasa-altos en `300 Hz` + realce resonante en `1.8–2.5 kHz`, luego usar **`Tune Loop` (`Ctrl + L`)** en Edison para crear un loop infinito suave. |
| **Goma de Slingshot** | Liga elástica gruesa estirada sobre una caja de cartón o regla, soltada cerca del mic + golpe seco con dedo en suela de tenis/goma. | Recortar a máximo `60–80 ms` y comprimir fuerte. |
| **Golpe de Gabinete (`nudge` / `knocker`)** | Golpe seco con la palma o nudillo contra el costado de un escritorio de madera hueco; para el *Knocker*, golpear una cuchara gruesa contra una lata/placa de metal apoyada en madera. | Unir el golpe metálico seco + golpe de madera grave, pasarlo por `Fruity Waveshaper` suave y `Transient Processor`. |

### 4.2 Flujo Exacto de Limpieza en Edison (Paso a Paso)
1. Arrastra tu archivo grabado al `Edison` del Insert 10.
2. **Eliminar ruido de fondo (si grabaste con mic/celular):**
   - Selecciona `0.5 s` donde solo se escuche el ruido de ambiente (sin golpes).
   - Clic derecho en la onda → `Tools > Clean up (denoise)` (o icono de cepillo).
   - Pulsa **`Acquire noise profile`**.
   - Selecciona todo (`Ctrl + A`), vuelve a abrir `Clean up (denoise)`, deja `Amount` moderado (**`30–50%`** para no crear artefactos metálicos) y pulsa `Accept`.
3. **Recortar silencios laterales:**
   - Haz zoom al golpe que elegiste (rueda del mouse).
   - Si hay ruido al final, ajusta la banda verde de umbral en el medidor de picos y haz clic en el botón **`Trim side noise`** de la barra superior.
4. **Cero latencia en el arranque (CRÍTICO):**
   - Haz zoom máximo al inicio del sonido. Selecciona y borra (`Del`) cualquier milisegundo de silencio antes de la primera subida de la onda.
   - Activa la edición libre de clics (tecla **`C`**) para que Edison corte en cruces por cero (*zero-crossing*).
5. **Salida limpia sin clic final:**
   - Selecciona los últimos `5–15 ms` del golpe y haz **clic derecho en el icono `Fade out`** para aplicar **`Declick out`**.
6. **Convertir a Mono:**
   - Pulsa **`F2`** (Sample Properties) o usa el menú de canales de Edison para convertir a mono (o procesa a través del `BUS_MECANICO` con `Stereo Separation` 100% derecha).
7. **Normalizar referencia:**
   - Pulsa **`Ctrl + N`** (*Normalize*) si vas a usarlo como materia prima en el Channel Rack (el volumen final de juego se controla en el Mixer, no dejando todo a 0 dB).

---

## 5. Recetas Paso a Paso en FL Studio para Cada SFX de PinReddit

Cada receta incluye **objetivo acústico**, **duración exacta**, **plugins nativos**, **parámetros numéricos** y **nombre de archivo final**. Todos estos eventos corresponden 1:1 con `src/client/pinball/fisicaGemini.js` y `lanzador.ts`.

---

### Receta 1: Flipper Up (`sfx_flipper_up_01..03`) y Flipper Down (`sfx_flipper_down_01..02`)
- **Duración objetivo:** Up = `45–65 ms` | Down = `30–45 ms`.
- **Carácter:** Seco, instantáneo, mecánico, **cero cola tonal** (el jugador lo escucha cientos de veces por partida).
- **Construcción en 3 capas (todas a `BUS_MECANICO`):**
  1. **Capa A — Clic de tope metálico (`3x Osc` → Insert 1):**
     - `Osc 1`: **Noise** (icono de dado), `Vol 100%`. `Osc 2` y `Osc 3`: `Vol 0%`.
     - Pestaña `Envelope / Instrument Settings` → `VOL`: activar envolvente: `DEL 0`, **`ATT 0 ms`**, `HOLD 4 ms`, **`DEC 14 ms`**, `SUS 0%`, `REL 10 ms`.
     - En `Insert 1`, `EQ 2`: corte *High-Pass* en **`1,400 Hz`**, pequeño pico `+4 dB` en **`3,200 Hz`** (Q medio), corte *Low-Pass* en `11 kHz`.
     - *(Opcional: sustituir o mezclar al 50% con foley de engrapadora/perforadora).*
  2. **Capa B — Patada de bobina (`Fruity Kick` → Insert 2):**
     - `Max Freq`: **`240 Hz`** | `Min Freq`: **`78 Hz`** | `Decay`: **`38 ms`** | `Pitch Decay`: **`18 ms`** | `Click`: `15%` | `Distortion`: `10%`.
     - En `Insert 2`, `EQ 2`: *High-Pass* en `55 Hz`, recorte leve `-3 dB` en `350 Hz` (quita sonido a "cartón").
  3. **Capa C — Aglutinación (`BUS_MECANICO`):**
     - `Transient Processor`: `Attack +25%`, `Release -15%`.
     - `Fruity Convolver`: cargar IR de sala muy pequeña o gabinete (en Browser `Packs > Impulses > Real spaces` o `Special`), recortar el IR en su envolvente a **`35 ms`**, `Wet` en **`12%`**.
- **Para `Flipper Down`:** duplica el patrón de `Flipper Up`, baja `Fruity Kick` `Max Freq` a `150 Hz → 65 Hz`, quita `-6 dB` a la Capa A (clic) y aplica un *Low-Pass* en `2,200 Hz` (suena a paleta reposando suavemente sobre el tope de goma).
- **Variaciones `_01..03`:** mueve el pitch global de la Capa B `±25 cents` y retrasa la Capa A `0 ms`, `1.5 ms` y `3 ms`.

---

### Receta 2: Plunger — Ticks de Carga (`sfx_plunger_tick`), Max (`sfx_plunger_max`) y Disparo (`sfx_plunger_release`)
Sincronizado con `lanzador.ts` (carga `0% → 100%`, 10 LEDs en carril, banda Skill Shot `72–84%`, vibración `≥ 85%`):

1. **Tick de trinquete/resorte al cargar (`sfx_plunger_tick`, duración `25 ms`):**
   - `Sytrus` → Preset `Default`:
     - `OP1` (Carrier, `Sine`, Ratio `1.0`), `OP2` (Modulator, `Sine`, Ratio **`3.71`** — no entero = metálico).
     - En la matriz FM: sube perilla `OP2 → OP1` a **`35%`**.
     - `OP1 VOL Envelope`: `ATT 0 ms`, `DEC 22 ms`, `SUS 0%`.
     - `OP1 PITCH Envelope`: caída rapidísima de `+600 cents` a `0` en `12 ms`.
   - En el juego, dispara este mismo archivo cada vez que `charge` cruza `10%, 20%, ..., 100%`, subiendo su `playbackRate` de `0.85` a `1.45`. ¡Suena a resorte tensándose paso a paso sincronizado con los 10 LEDs!
2. **Pulso de tensión al 100% (`sfx_plunger_max`, duración `80 ms`):**
   - Doble golpe muy rápido del tick metálico + tono corto `Square` filtrado (`1,200 Hz`) en `C6` (`-8 dB`).
3. **Disparo al soltar (`sfx_plunger_release_soft` y `sfx_plunger_release_hard`, duración `160–240 ms`):**
   - **Resorte (*twang*):** `Sytrus` `OP1` (`Triangle`, Ratio `1.0`) modulado por `OP2` (`Sine`, Ratio **`2.41`**, FM `45%`). Dibujar `PITCH Envelope` que sube rápido `+900 cents` en `25 ms` y cae de vuelta a `-200 cents` en `120 ms` (sensación de resorte expandiéndose y vibrando). Pasarlo por `Fruity Convolver` con un IR `Spring` recortado a `140 ms` (`Wet 25%`).
   - **Golpe a la bola:** añadir una copia de `Fruity Kick` (`300 Hz → 110 Hz`, `Decay 30 ms`) justo en el milisegundo `15 ms` (después del inicio del resorte) para simular el impacto del émbolo golpeando la bola de acero.
   - **Versión `soft` vs `hard`:** para `soft`, baja el `Low-Pass` a `2,400 Hz` y quita el `Transient Processor`; para `hard`, abre agudos hasta `10 kHz` y añade `Distructor` saturación ligera.

---

### Receta 3: Pop Bumper — Capa Mecánica (`sfx_bumper_mech_01..03`)
- **Duración objetivo:** `70–95 ms`.
- **Carácter:** Más redondo, profundo y "eléctrico" que el flipper. Debe sentirse una patada radial potente.
- **Receta en FL Studio (`BUS_MECANICO`):**
  1. **Patada de bobina (`Fruity Kick` → Insert 2):** `Max Freq 320 Hz`, `Min Freq 95 Hz`, `Decay 65 ms`, `Pitch Decay 22 ms`, `Click 25%`.
  2. **Aro metálico (*skirt ping*, `Sytrus` → Insert 1):** `OP1` (`Sine`, Ratio `1.0`) + `OP2` (`Sine`, Ratio **`4.13`**, FM `55%`), nota `G5`, `VOL DEC 40 ms`. EQ *High-Pass* en `1,100 Hz`.
  3. **Saturación punch (`Fruity Waveshaper` en Insert 2):** sube ligeramente el centro de la curva diagonal hacia arriba (arco suave convexo) para engordar los armónicos medios-graves (`150–400 Hz`) que sí se escuchan en bocinas de celular.
  4. **Exportar 3 variaciones (`_01`, `_02`, `_03`)** cambiando el `Pitch` de la bobina en `-20`, `0`, `+20 cents` y el brillo del EQ `±2 dB` en `2.5 kHz`.

---

### Receta 4: Slingshot (`sfx_sling_01..03`)
- **Duración objetivo:** `45–60 ms` (más corto y tenso que el bumper).
- **Carácter:** Chasquido elástico de goma tensada + patada rápida lateral.
- **Receta en FL Studio:**
  1. **Chasquido de goma (`3x Osc` → Insert 1):** `Noise`, `VOL DEC 28 ms`. Pasa por `Fruity Parametric EQ 2` en modo **Band-Pass** (o filtro resonante en `Distructor`) automatizando la frecuencia de corte de **`750 Hz → 2,400 Hz`** en **`25 ms`** con resonancia media (`Q ~ 3`). Ese barrido rápido hacia arriba crea el *¡ZAP-SLAP!* elástico de una banda de hule.
  2. **Bobina corta (`Fruity Kick` → Insert 2):** `Max Freq 210 Hz`, `Min Freq 115 Hz`, `Decay 35 ms`.
  3. **Micro-ping discreto (`Sytrus` → Insert 5, `-8 dB`):** nota muy corta (`30 ms`) para recordar que dio `+10 pts` sin tapar el bumper.

---

### Receta 5: Blanco / Target (`sfx_target_mech_01..02`)
- **Duración objetivo:** `55–75 ms`.
- **Carácter:** Golpe rígido contra placa acrílica/plástica (como los *Drop Targets* de *Space Cadet*).
- **Receta en FL Studio:**
  1. `Sytrus`: `OP1` (`Triangle`) modulado por `OP2` (Ratio **`2.76`**, FM `60%`) + `OP3` (`Noise`, `20%` al filtro).
  2. `Filter 1` en `Sytrus`: modo `Band-Pass (BP)` en `1,300 Hz` con `Resonance 45%` y envolvente `CUT` cayendo rápido en `30 ms`. Eso produce el típico *"tok/clack"* plástico hueco de target de pinball.
  3. Capa electrónica separada por mesa (ver Sección 6) para el premio de `+250 pts`.

---

### Receta 6: Colisiones Pasivas `SoftHit` vs `HardHit` (El Secreto de *Space Cadet*)
Para muros, postes y gomas pasivas (`sfx_hit_soft_01..02` y `sfx_hit_hard_01..02`):
- **Duración objetivo:** `25–45 ms`.
- **`SoftHit`:** `Fruity Kick` muy suave (`Max 160 Hz → Min 90 Hz`, `Decay 22 ms`, `Click 0%`) + `EQ 2` *Low-Pass* en **`900 Hz`**. Suena a bola de acero tocando suavemente madera/goma (`-10 dB` abajo del flipper).
- **`HardHit`:** misma base + `3x Osc` ruido filtrado en `1,800 Hz` (`10 ms`) + `Transient Processor` Attack `+20%`, *Low-Pass* abierto a **`4,500 Hz`**.
- *Uso en código:* si velocidad normal de choque `< 350 px/s` → `sfx_hit_soft`; si `≥ 350 px/s` → `sfx_hit_hard` (con cooldown de `60 ms`).

---

### Receta 7: Rampa / Wireform (`sfx_rail_in`, `sfx_rail_loop`, `sfx_rail_back`, `sfx_rail_out`)
Esta es una de las mayores mejoras respecto a *Space Cadet*: escuchar la bola despegar y cantar sobre el riel de alambre metálico.

1. **`sfx_rail_in` (`180 ms`):**
   - Golpe metálico seco en la boca (`Sytrus` FM Ratio `5.12`, `DEC 30 ms`) + barrido ascendente (*whoosh* de `3x Osc` Noise con filtro `Band-Pass` subiendo de `500 Hz → 3,500 Hz` en `160 ms`).
2. **`sfx_rail_loop` (Loop infinito perfecto de `1.2–1.8 s`):**
   - Genera `2.5 segundos` de **ruido blanco** (`3x Osc`) + capa de foley de canica sobre metal si tienes.
   - Pasa por `Fruity Parametric EQ 2` con **3 picos resonantes estrechos** (simulan la vibración armónica de varillas de acero paralelas):
     - Corte *High-Pass* estricto en `650 Hz`.
     - Pico 1: `+8 dB` en `1,450 Hz` (`Q` estrecho).
     - Pico 2: `+6 dB` en `2,680 Hz` (`Q` estrecho).
     - Pico 3: `+5 dB` en `4,100 Hz` (`Q` estrecho).
   - Añade `Fruity Flanger` o `Fruity Phaser` muy sutil (`Depth 15%`, `Rate` lento `0.8 Hz`) para que el rodamiento tenga vida orgánica y no suene a estática de radio.
   - **Cómo crear el loop sin clics en Edison:**
     1. Graba `2.5 s` en Edison.
     2. Recorta el centro limpio (`1.5 s`, descartando inicio y final).
     3. Pulsa **`Ctrl + L`** (abre **`Tune Loop`**).
     4. Sube el slider **`Crossfade`** (`20–40%`) y ajusta **`Length`** hasta que al darle Play en modo Loop no se note ninguna costura ni salto de volumen. Pulsa `Accept`.
3. **`sfx_rail_back` (`220 ms`):**
   - Tono corto descendente (`Triangle` cayendo `5 semitonos` en `180 ms`) + desaceleración del filtro *Band-Pass* (`2,500 Hz → 600 Hz`). Comunica claramente "la bola no tuvo fuerza y se regresó".
4. **`sfx_rail_out` (`280–450 ms`):**
   - Caída metálica (`sfx_hit_hard`) + acorde arpegiado de 3 notas rápidas (`50 ms` entre notas, ej. `C5 → E5 → G5`) según el nivel del premio (`rielBajada` +500 vs `rampa`/`domo` +1,500–2,000).

---

### Receta 8: Lock (`0.80 s`) y Kickout (`0.90 s`) — Arcos de Suspenso Exactos
En `fisicaGemini.js`, la bola queda detenida exactamente **`0.8 s` en `lock`** y **`0.9 s` en `kickout`** antes de ser disparada. En FL Studio a **`120 BPM`**, diseña el sonido al milisegundo exacto:

- **`sfx_lock_cycle` (o separado en `sfx_lock_in` de `0.80 s` + `sfx_lock_fire` de `0.25 s`):**
  - `0 ms`: golpe hueco de captura (madera grave `140 Hz → 70 Hz`, `Low-Pass 1,200 Hz`).
  - `50 ms → 780 ms`: pulso ascendente de carga (`Sytrus` `Saw/Triangle` con filtro *Low-Pass* abriéndose de `300 Hz → 3,200 Hz` y LFO de volumen acelerando de `4 Hz → 16 Hz`, estilo carga de turbina/energía).
  - `800 ms` (`fire`): golpe de solenoide fuerte + acorde brillante de premio (`+2,500`).
- **`sfx_kickout_cycle` (`0.90 s` + expulsión):**
  - Mismo concepto pero más mecánico/pneumático: caída en hoyo (`0 ms`), zumbido de bobina cargando (`100–880 ms`), y disparo seco estilo escopeta/pistón al `900 ms` + chime de `+1,000`.

---

### Receta 9: Vallas de Outlane (`sfx_valla_save` y `sfx_valla_break`)
En `fisicaGemini.js`, cada valla aguanta `VALLA_PASADAS = 2` golpes antes de bajarse (`quedan === 1` vs `quedan === 0`):
- **`sfx_valla_save` (`quedan > 0`, duración `220 ms`):**
  - Choque metálico vibrante (`Sytrus` FM Ratio `3.14` + `Fruity Convolver` metálico corto) + pulso brillante ascendente (`C5 → G5` en `80 ms`). Comunica "¡Salvado por la valla!".
- **`sfx_valla_break` (`quedan === 0`, duración `350 ms`):**
  - El mismo choque metálico + **mecanismo bajando**: `Saw` filtrada cayendo `1 octava` (`400 Hz → 160 Hz`) + *clunk* mecánico final a los `250 ms`. El jugador escucha al instante que ese lado del outlane quedó desprotegido!

---

### Receta 10: El *Knocker* (`sfx_knocker`) + Nuevo Récord (`sfx_new_record`) + Skill Shot (`sfx_skill_shot`)
- **El *Knocker* clásico de Williams/Bally (`sfx_knocker`, duración `110 ms`):**
  1. **Crack inicial (`3x Osc` → Insert 1):** `Noise`, `ATT 0 ms`, `HOLD 6 ms`, `DEC 22 ms`. EQ *High-Pass* `900 Hz`, realce `+6 dB` en `2,800 Hz`.
  2. **Golpe de émbolo pesado (`Sytrus` → Insert 2):** `Square` con `PITCH Envelope` desplomándose de `480 Hz → 55 Hz` en **`22 ms`**, `VOL DEC 45 ms`.
  3. **Saturación agresiva (`Fruity Waveshaper` en Insert 2):** dibujar una curva tipo **hard-clip / escalón pronunciado** cerca del 70% para crear el estallido seco contra placa metálica.
  4. **`Transient Processor`:** `Attack +50%`, `Release -30%`.
  5. **Caja de madera (`Fruity Convolver`):** IR de golpe de madera/cuarto muy corto (`45 ms`), `Wet 18%`.
  - *Resultado:* un **¡CLACK-CRACK!** eléctrico e inconfundible que corta cualquier mezcla incluso en celular.
- **`sfx_skill_shot` (`550 ms`):** `sfx_knocker` (al `-4 dB`) + arpegio brillante en `Sytrus` (`C5 → E5 → G5 → C6`, cada nota `65 ms`, con `Distructor` Crusher muy leve para brillo pixel-art).
- **`sfx_new_record` (`950 ms`):** `sfx_knocker` pleno (`0 ms`) + fanfarria arcade triunfal de 5 notas (`C5 - G5 - E5 - G5 - C6`) en `BUS_FANFARRIAS` (estéreo).
- **`sfx_balcon_jackpot` (`1,100 ms`, `+10,000 pts`):** cascada rápida de chimes estilo máquina electromecánica (6 notas subiendo en `400 ms`) rematada con acorde abierto + `sfx_knocker`.

---

### Receta 11: Nudge (`sfx_nudge`), Drain (`sfx_drain`), Bola Servida (`sfx_ball_serve`) y Game Over (`sfx_game_over`)
- **`sfx_nudge` (`90 ms`):** `Fruity Kick` muy grave (`110 Hz → 45 Hz`, `Decay 75 ms`, `Low-Pass 400 Hz`) + micro-traqueteo de 2 clics suaves (`-14 dB`) como el péndulo del *tilt* moviéndose.
- **`sfx_drain` (`420 ms`):**
  - Descenso rápido (`Sytrus` `Triangle` cayendo `G4 → D4 → A3` en `280 ms`, volumen suave) + golpe hueco grave de canaleta metálica (`120 Hz`, `Low-Pass 600 Hz`) al `300 ms`.
- **`sfx_ball_serve` (`260 ms`, al aparecer bola nueva en el carril):**
  - Sonido de bobina de bandeja (*trough eject*: `Fruity Kick` corto) + la bola cayendo y rebotando 2 veces rápido contra el émbolo (`0 ms`, `90 ms` más suave, `145 ms` muy suave). Da una sensación física tremenda de "lista la bola 2".
- **`sfx_game_over` (`1,400 ms`):**
  - Cadencia arcade clásica de 4 notas descendentes (`G4 → F#4 → F4 → E4` o menor según gusto) con `Sytrus` + leve vibrato en la última nota + apagado eléctrico sutil al final (ruido filtrado bajando `2,000 Hz → 150 Hz`).

---

### Receta 12: UI y Menú (`ui_move`, `ui_confirm`, `ui_back`, `ui_ball_select`)
- **`ui_move` (`22 ms`):** micro-switch (`3x Osc` ruido `BP 3,500 Hz`, `DEC 8 ms`) + `Sine` `880 Hz` (`DEC 18 ms`, `-10 dB`).
- **`ui_confirm` (`140 ms`):** micro-switch + salto rápido de cuarta justa (`C5 → F5` o `G5`, `50 ms` cada nota).
- **`ui_back` (`110 ms`):** salto descendente suave (`F5 → C5`, filtro más cerrado).
- **`ui_ball_select` (`160 ms`):** golpe metálico brillante de bola de acero cayendo en su ranura (`Sytrus` FM Ratio `2.76` + `C6` corto).

---

## 6. Produciendo los 5 Temas de Mesa en FL Studio (Patcher "PinReddit Theme Lab")

Para que las 5 mesas diarias de `src/shared/tables.ts` tengan personalidad propia sin multiplicar el trabajo por 5, construye **un solo preset de `Patcher`** para generar la **Capa Electrónica** de cada mesa.

### 6.1 Cómo Armar el Patcher
1. Carga **`Patcher`** en el Channel Rack y rutéalo a `Insert 5 (ELEC_Synth)`.
2. Dentro del mapa (`Map`) de Patcher conecta:
   `From FL Studio (MIDI)` → **`Sytrus`** → **`Distructor`** → **`Fruity Parametric EQ 2`** → **`Fruity Convolver`** → `To FL Studio (Audio)`.
3. En la pestaña **`Surface`**, crea 5 controles (`Control Surface`) y enlázalos (clic derecho en el parámetro → `Activate`, luego cable rojo desde el knob):
   - **`FM Grit`** → profundidad `OP2 → OP1` en Sytrus (limpio a metálico).
   - **`FM Ratio`** → multiplicador de `OP2` (armónico vs campana inarmónica).
   - **`Retro Crush`** → `Mix` del módulo `Crusher` en Distructor (suave a 16-bit crujiente).
   - **`Tone Cutoff`** → corte *Low-Pass* del filtro en Distructor.
   - **`Space Mix`** → `Wet` de Fruity Convolver (`0–25%`).

### 6.2 Recetas Exactas para las 5 Mesas (Qué Exportar por Mesa)

**Truco clave de optimización:** para `bumper_elec` y `target_elec` de cada mesa, exporta **UNA SOLA NOTA BASE limpia en `C5` (`523.25 Hz`)** de `150–220 ms`. Luego el código en Web Audio calcula `playbackRate = 2 ** (semitones / 12)` para subirla por la escala musical de la mesa durante las rachas sin pesar ni 1 KB extra!

| Mesa (`TableId`) | `bumper_elec_c5` (Sytrus / FLEX) | `target_elec_c5` | Portales / Premios únicos de la mesa | Escala en código (semitonos) |
|---|---|---|---|---|
| **`espacio`** (*Space Station* — Homenaje *Space Cadet*) | `Sytrus`: `Sine` + `OP2` Ratio `2.0`, FM `18%`, pitch drop `+150 cents` en `15 ms`. Limpio, cristalino. | `Sytrus`: `Triangle` con filtro `BP` + `Distructor` Crusher `10%`. | `sfx_espacio_portal`: barrido *wormhole* con `Fruity Phaser` (`Depth 80%`) + pitch subiendo/bajando en onda `Sine`. | Pentatónica mayor: `[0, 2, 4, 7, 9, 12, 14, 16]` |
| **`gemini`** (*Crypt Table* — *Devil's Crush* / *Medieval Madness*) | `Sytrus`: campana FM oscura (`OP2` Ratio `3.14`, FM `42%`, `Low-Pass 3,200 Hz`, Convolver piedra `20%`). | `FLEX` órgano/clavecín corto (`DEC 140 ms`) + ligera distorsión. | `sfx_gemini_balcon`: acorde menor dramático de campana + órgano (`C5-Eb5-G5-C6`). | Menor armónica: `[0, 2, 3, 5, 7, 8, 11, 12]` |
| **`ciberciudad`** (*Neon City* — Synthwave / *Pinball Dreams*) | `Sytrus`: `Saw` + `Square` desafinados `±7 cents`, filtro *Low-Pass* con envolvente rápida `4,500 → 800 Hz`, `Distructor` Crusher `20%`. | Pulso láser FM corto (`Pitch` cae `1 octava` en `60 ms`). | `sfx_ciber_portal`: arpegio ultrarrápido tipo módem/chip (`1/32` a 120 BPM) subiendo 1 octava. | Menor pentatónica: `[0, 3, 5, 7, 10, 12, 15, 17]` |
| **`templo`** (*Jungle Temple* — Aventura / Ritual) | `FLEX` (Marimba o Xylophone seco) o `Sytrus` (`Sine` + `OP2` Ratio `4.0`, FM `30%`, `DEC 90 ms`). | Madera resonante (*woodblock* en `Sytrus`: `BP 1,100 Hz` + pitch drop corto). | `sfx_templo_gong`: gong metálico filtrado (`Sytrus` FM Ratio `1.414` + `2.76`, ataque `15 ms`, cola `750 ms`). | Hirajoshi: `[0, 2, 3, 7, 8, 12, 14, 15]` |
| **`nocturna`** (*Night City* — Arcade urbano / Noir) | `FLEX` (Vibráfono / Electric Piano Rhodes con ataque rápido y `DEC 160 ms`) + `Distructor` calidez `Tape/Tube`. | Campana eléctrica corta brillante (`C5` + `G5` muy suave). | **`sfx_nocturna_hotel`:** campana clásica de recepción/elevador (`Sytrus` FM Ratio `2.76` en `E6`, cola limpia `550 ms`).<br>**`sfx_nocturna_metro`:** estruendo subterráneo (ruido `BP 280→900 Hz` + acorde grave de bocina de tren `120 Hz` filtrado, `700 ms`). | Blues: `[0, 3, 5, 6, 7, 10, 12, 15]` |

---

## 7. Cómo Generar Variaciones *Round-Robin* Rápido en FL Studio

Para los 4 sonidos que más se repiten (`flipper_up`, `bumper_mech`, `sling`, `hit_soft/hard`), genera **3 variaciones** (`_01`, `_02`, `_03`) en menos de 2 minutos sin rehacer el sonido:

1. Dibuja 3 golpes seguidos en el Playlist separados por **`1 compás`** (`2 segundos` a 120 BPM) para que sus colas nunca se mezclen.
2. En el Piano Roll de cada golpe, cambia ligeramente:
   - **Velocity:** `100%` / `94%` / `105%`.
   - **Fine Pitch** (en la ventana inferior `Control > Note fine pitch`): `-25 cents` / `0 cents` / `+25 cents`.
3. Opcional: crea un pequeño *Automation Clip* en una banda del `EQ 2` (`2.5 kHz`) variando `-1.5 dB`, `0 dB`, `+1.5 dB` en cada compás.
4. Graba la pasada completa en **Edison** y aplica el Método A de exportación por regiones (Sección 9).

---

## 8. Mezcla, Volúmenes y Control de Calidad para Celular

### 8.1 Tabla de Niveles Objetivo (Consistencia Percibida)
No normalices todos los SFX finales a `0 dB` (si haces eso, un clic de menú sonará igual de fuerte que un Jackpot de +10,000 pts). Ajusta los faders del Mixer para respetar esta jerarquía:

| Categoría | Ejemplos en PinReddit | Pico objetivo (`dBTP`) | Loudness corto aprox. | Canal de exportación |
|---|---|---|---|---|
| **Nivel 1 — Pasivo / UI / Fondo** | `hit_soft`, `flipper_down`, `rail_loop`, `ui_move` | `-10 a -7 dBTP` | `-24 a -20 LUFS` | **Mono** |
| **Nivel 2 — Base táctil continua** | `flipper_up`, `plunger_tick`, `sling`, `hit_hard`, `nudge` | `-6 a -4 dBTP` | `-18 a -16 LUFS` | **Mono** |
| **Nivel 3 — Impactos de puntaje** | `bumper_mech`, `bumper_elec`, `target_mech`, `target_elec`, `plunger_release`, `valla_save` | `-4 a -2.5 dBTP` | `-16 a -14 LUFS` | **Mono** |
| **Nivel 4 — Eventos clave y premios** | `rail_in`, `rail_out`, `lock`, `kickout`, `valla_break`, `drain`, `portal` | `-2.5 a -1.5 dBTP` | `-14 a -12 LUFS` | **Mono** (o Estéreo leve en portales) |
| **Nivel 5 — Clímax / Alerta máxima** | `knocker`, `skill_shot`, `balcon_jackpot`, `new_record`, `game_over` | **`-1.0 dBTP` (techo estricto)** | `-12 a -10 LUFS` | **Mono** (`knocker`) / **Estéreo** (fanfarrias) |

### 8.2 Prueba Obligatoria de "Bocina de Celular" y "Caos de 3 Bumpers"
Antes de exportar definitivamente, haz estas 2 pruebas en el Master de FL Studio:
1. **Test Bocina de Celular:** activa el `EQ 2` de prueba del Master con un corte *High-Pass* en **`250 Hz`** y *Low-Pass* en **`6,500 Hz`**. Reproduce `flipper_up`, `bumper_mech`, `plunger_release` y `knocker`.
   - *Si alguno desaparece o pierde fuerza:* su energía estaba atrapada abajo de `100 Hz`. Sube saturación suave en `Fruity Waveshaper` o realza el rango `180–350 Hz` y `2–4 kHz`.
   - **Apaga ese EQ de prueba antes de exportar!**
2. **Test Caos de 3 Bumpers:** pon 8 golpes rápidos de `bumper_mech` + `bumper_elec` en semicorcheas (`1/16`) + `sling` al mismo tiempo. Escucha si el `Fruity Limiter` del Master bombea feo o si las colas se hacen bola. Si se ensucian, acorta el `DEC` de la reverb o de los bumpers en `20–40 ms`.

---

## 9. Exportación por Lotes en FL Studio (2 Métodos Exactos)

Exporta siempre primero **másteres en `.WAV` (`24-bit` o `16-bit`, `48000 Hz`)** a una carpeta fuente fuera del build web, por ejemplo: `PinReddit/Audio/masters_wav/`.

### Método A — Edison `Export regions` (El Más Rápido para Variaciones y Foley)
Ideal cuando grabaste una sesión con muchos golpes seguidos (`flipper_up_01`, `_02`, `_03`, `bumper_mech_01..03`, etc.):
1. Graba toda la tira de sonidos en el **Edison** del Master (dejando ~1 segundo de silencio entre cada sonido).
2. Coloca el cursor exactamente al inicio del primer sonido (con zoom, **0 ms de silencio previo**) y pulsa **`M`** (agrega un marcador).
3. Haz **clic derecho en la banderita del marcador → `Rename`** y escribe el nombre exacto (ej. `flipper_up_01`).
4. Repite `M` + `Rename` en el inicio de cada sonido (si hay silencio largo al final de un sonido antes del siguiente, selecciona y borra el sobrante o aplica `Declick out` al final de cada cola).
5. Ve a **`File > Export regions > For common use`** *(NO uses "For sampler use", porque mete metadatos de nota raíz innecesarios)*.
6. Elige la carpeta `Audio/masters_wav/` y pon el prefijo `sfx` (o déjalo corto): FL Studio exportará automáticamente `sfx_flipper_up_01.wav`, `sfx_flipper_up_02.wav`, etc.

### Método B — `Export all playlist tracks` (El Mejor para Proyecto Maestro Reproducible)
Ideal cuando quieres cambiar un plugin/EQ mañana y volver a exportar los 30 sonidos de un solo clic:
1. En el **Playlist**, pon **cada SFX en su propia pista horizontal** (Track 1, Track 2, Track 3…).
2. Haz clic derecho en el encabezado de cada pista → **`Rename, color and icon`** y pon el nombre exacto del archivo (ej. `sfx_flipper_up_01`, `sfx_bumper_mech_01`, `sfx_knocker`).
3. Ve a **`Playlist Menu` (flecha arriba a la izquierda del Playlist) `> Tools > Export all playlist tracks > From track start`**.
4. Configura la ventana de exportación **exactamente así**:
   - **Format:** `WAV` (`16-bit int` o `24-bit int`, **`48000 Hz`**).
   - **Tail:**
     - `Leave remainder` para fanfarrias, chimes y golpes con cola natural.
     - `Cut remainder` para loops (`sfx_rail_loop`) o clics exactos.
   - **Quality / Resampling:** `512-point sync` (o `128-point`), `HQ for all plugins: ON`.
   - **Miscellaneous:**
     - **`Trim PDC silence`: ON (OBLIGATORIO)** — evita que plugins con latencia inyecten silencio al principio del archivo y arruinen la sincronía táctil del pinball!
     - **`Save playlist markers` / `Save slice markers`:** OFF (ahorra bytes innecesarios en archivos finales).
     - **`Enable insert effects`: ON** | **`Enable master effects`: ON** (para que aplique tu `Fruity Limiter` en `-1.0 dB` y HPF `35 Hz`).

> **Advertencia sobre `Export all playlist tracks` y archivos Mono:**  
> FL Studio siempre escribe archivos WAV con 2 canales (estéreo idéntico L=R aunque hayas girado `Stereo Separation` a la derecha). En el paso siguiente con `ffmpeg` convertimos los SFX puntuales a **1 canal Mono real (`-ac 1`)**, reduciendo el peso a la mitad y dejándolos perfectos para `StereoPannerNode` en Web Audio.

---

## 10. Puente FL Studio → PinReddit (`pindungeon-daily` / Devvit Web)

### 10.1 Por Qué NO Usar `.WAV` ni `.MP3` Directos en el Juego
- **`.WAV`:** demasiado pesado para carga instantánea dentro de un post de Reddit en datos móviles (35 WAVs = `4–10 MB`).
- **`.MP3`:** el estándar MP3 inyecta `~26 ms` de silencio de relleno (*encoder delay*) al inicio del archivo. Eso provoca **latencia audible en flippers** y **saltos audibles en `sfx_rail_loop`**.
- **Formatos óptimos para Web + Safari iOS:**
  - **Opción 1 (Máxima compatibilidad universal y cero problemas en Safari iOS):** **`.m4a` (AAC-LC)** a `64–96 kbps`, `48 kHz`, Mono (`-ac 1`) para SFX puntuales y Estéreo (`-ac 2`) para fanfarrias. Funciona nativo en iOS Safari, Chrome, Firefox, Edge y Reddit WebView.
  - **Opción 2 (Calidad/peso óptimo + fallback):** **`.webm` / `.ogg` (Opus a `48–64 kbps`)** con fallback `.m4a` si se quiere raspar hasta el último KB.
  - **Excepción recomendada para `sfx_rail_loop`:** si notas cualquier micro-salto al loopeo de AAC en Safari, deja solo `sfx_rail_loop` como `.ogg` (Opus) o `.wav` muy corto (`22 kHz` mono, `1.2 s` ≈ `50 KB`) o sintetizado en Web Audio.

### 10.2 Conversión Automática por Lotes desde tus `.WAV` de FL Studio (`ffmpeg`)
Una vez exportados los másteres en `Audio/masters_wav/`, este script de PowerShell convierte toda la carpeta en 2 segundos, recorta silencio residual mínimo, convierte a **Mono real `48 kHz`** los SFX puntuales y a **Estéreo `48 kHz`** las fanfarrias:

```powershell
$origen = "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\Audio\masters_wav"
$destino = "C:\Users\aldo-\OneDrive\Documentos\CodigoAbierto\PinReddit\pindungeon-daily\public\assets\sfx"
New-Item -ItemType Directory -Force -Path $destino | Out-Null

$estereo = @("sfx_new_record", "sfx_game_over", "sfx_balcon_jackpot", "sfx_skill_shot", "sfx_nocturna_metro", "sfx_nocturna_hotel")

Get-ChildItem "$origen\*.wav" | ForEach-Object {
    $base = $_.BaseName
    $out = Join-Path $destino "$base.m4a"
    $canales = if ($estereo -contains $base) { 2 } else { 1 }
    $bitrate = if ($canales -eq 2) { "96k" } else { "64k" }
    ffmpeg -y -i $_.FullName -ac $canales -ar 48000 -c:a aac -b:a $bitrate -movflags +faststart $out
}
```

**Presupuesto de peso estimado con este pipeline:**
- 30 SFX mono (`0.05–0.4 s` a `64 kbps`) ≈ `2–4 KB` cada uno → **`~90 KB`**.
- 6 fanfarrias/portales estéreo (`0.6–1.4 s` a `96 kbps`) ≈ `10–18 KB` cada uno → **`~85 KB`**.
- **Total del paquete completo de audio de PinReddit: `~175 KB`** (menos que una sola imagen PNG mediana) y con calidad de estudio real hecha en FL Studio!

---

## 11. Inventario Maestro (Checklist de Producción en FL Studio)

Usa esta tabla como lista de trabajo directa mientras produces en FL Studio.

### Bloque 1 — MVP Jugable (Prioridad 1: 18 archivos — con esto el juego ya se siente vivo)
- [ ] `sfx_flipper_up_01.wav`, `_02.wav`, `_03.wav` (Mono, ~50 ms)
- [ ] `sfx_flipper_down_01.wav`, `_02.wav` (Mono, ~35 ms)
- [ ] `sfx_plunger_tick.wav` (Mono, ~25 ms — el juego sube el pitch cada 10%)
- [ ] `sfx_plunger_release_soft.wav` y `sfx_plunger_release_hard.wav` (Mono, ~180 ms)
- [ ] `sfx_bumper_mech_01.wav`, `_02.wav`, `_03.wav` (Mono, ~80 ms)
- [ ] `sfx_sling_01.wav`, `_02.wav`, `_03.wav` (Mono, ~50 ms)
- [ ] `sfx_target_mech_01.wav`, `_02.wav` (Mono, ~65 ms)
- [ ] `sfx_drain.wav` (Mono, ~400 ms)
- [ ] `sfx_game_over.wav` (Estéreo, ~1.3 s)

### Bloque 2 — Mecánicas Avanzadas de Mesa (Prioridad 2: 14 archivos)
- [ ] `sfx_rail_in.wav` (Mono, ~180 ms)
- [ ] `sfx_rail_loop.wav` (Mono, loop `Ctrl+L` en Edison, ~1.4 s)
- [ ] `sfx_rail_back.wav` (Mono, ~220 ms)
- [ ] `sfx_rail_out.wav` (Mono, ~300 ms)
- [ ] `sfx_lock_in.wav` (Mono, exacto `0.80 s`) y `sfx_lock_fire.wav` (Mono, ~250 ms)
- [ ] `sfx_kickout_in.wav` (Mono, exacto `0.90 s`) y `sfx_kickout_fire.wav` (Mono, ~250 ms)
- [ ] `sfx_valla_save.wav` (Mono, ~220 ms) y `sfx_valla_break.wav` (Mono, ~350 ms)
- [ ] `sfx_knocker.wav` (Mono, ~110 ms)
- [ ] `sfx_skill_shot.wav` (Estéreo, ~550 ms)
- [ ] `sfx_new_record.wav` (Estéreo, ~950 ms)
- [ ] `sfx_ball_serve.wav` (Mono, ~260 ms)

### Bloque 3 — Identidad de las 5 Mesas + Detalle Fino (Prioridad 3: 18 archivos)
- [ ] **Espacio:** `sfx_espacio_bumper_c5.wav`, `sfx_espacio_target_c5.wav`, `sfx_espacio_portal.wav`
- [ ] **Cripta (`gemini`):** `sfx_gemini_bumper_c5.wav`, `sfx_gemini_target_c5.wav`, `sfx_balcon_jackpot.wav`
- [ ] **Ciberciudad:** `sfx_ciber_bumper_c5.wav`, `sfx_ciber_target_c5.wav`, `sfx_ciber_portal.wav`
- [ ] **Templo:** `sfx_templo_bumper_c5.wav`, `sfx_templo_target_c5.wav`, `sfx_templo_gong.wav`
- [ ] **Nocturna:** `sfx_nocturna_bumper_c5.wav`, `sfx_nocturna_target_c5.wav`, `sfx_nocturna_hotel.wav`, `sfx_nocturna_metro.wav`
- [ ] **Física pasiva y UI:** `sfx_hit_soft_01.wav`, `sfx_hit_hard_01.wav`, `sfx_nudge.wav`, `ui_move.wav`, `ui_confirm.wav`, `ui_back.wav`

---

## 12. Cómo Se Conectan Estos Archivos en `pindungeon-daily` (Siguiente Paso en Código)

Cuando tengas el **Bloque 1** exportado desde FL Studio en `Audio/masters_wav/`, el código en `pindungeon-daily` hará lo siguiente sin que tengas que exportar cientos de variantes:
1. Precarga y decodifica todos los `.m4a` en memoria una sola vez (`audioContext.decodeAudioData`) → **0 ms de latencia real**.
2. Selecciona variantes `_01.._03` en *round-robin* (nunca repite la misma dos veces seguidas) + aplica `playbackRate` aleatorio sutil (`0.97–1.03`).
3. En `bumper` y `blanco`, dispara **simultáneamente** `sfx_bumper_mech_0X` (pitch fijo) + `sfx_<mesa>_bumper_c5` (escalando `playbackRate` por los semitonos de la escala de esa mesa conforme sube la racha).
4. Mapea la coordenada `x` de cada evento a un `StereoPannerNode` (`-0.42` a `+0.42`) aprovechando que tus archivos salieron en Mono real.
5. Pasa todo por un `DynamicsCompressorNode` en el master de Web Audio y expone un botón de Mute persistente + desbloqueo automático en el primer toque para Safari iOS.
