# Investigación de Efectos de Sonido en Máquinas y Juegos de Pinball

Fecha: 2026-11-30  
Proyecto: **PinReddit / PinDungeon Daily** (`pindungeon-daily`)  
Propósito: Documento base de investigación y referencia técnica para diseñar e implementar el sistema de audio propio de PinReddit (100% original y libre de IP).  
Guía práctica de producción en DAW: [GUIA_SFX_PINBALL_FL_STUDIO.md](./GUIA_SFX_PINBALL_FL_STUDIO.md)

---

## 1. Resumen Ejecutivo

En pinball, el sonido no es decoración: es **retroalimentación táctil y lectura espacial en tiempo real**. Como la bola se mueve a alta velocidad y el jugador mantiene la vista cerca de las paletas, el oído le informa qué golpeó arriba, con qué fuerza, si entró a una rampa, si mantiene una racha o si la bola está en peligro.

Tanto *3D Pinball for Windows – Space Cadet* como las grandes máquinas arcade (Williams/Bally, Stern) y el pinball digital moderno coinciden en una regla fundamental:

> **La Regla de las Dos Capas:**  
> Todo buen sonido de pinball combina una **Capa Mecánica** (golpe físico de solenoides, resortes, goma, acero y madera que "ancla" la bola en el mundo físico) con una **Capa Electrónica / Temática** (tonos, *chimes*, arpegios, efectos de ciencia ficción o fantasía que comunican puntaje, progresión y personalidad de la mesa).

Si un juego usa solo sintetizadores, la bola se siente "de papel" o sin peso. Si usa solo golpes mecánicos secos, el juego se siente plano y sin recompensa emocional.

### Restricciones de PinReddit a tener presentes
1. **100% original (regla del hackathon):** nada de extraer `.WAV` de *Space Cadet*, ROMs de Williams ni librerías con licencia restrictiva. Todo debe ser sintetizado en **Web Audio API** o compuesto con *foley*/samples propios/CC0.
2. **Devvit Web + móvil (Safari iOS / Android):** presupuesto de carga muy bajo, cero latencia al tocar la pantalla, desbloqueo de `AudioContext` en el primer gesto del usuario y botón de silencio persistente.
3. **5 mesas diarias con identidades distintas** (`src/shared/tables.ts`): `gemini` (*Crypt Table*), `ciberciudad` (*Neon City*), `espacio` (*Space Station*), `templo` (*Jungle Temple*) y `nocturna` (*Night City*).

---

## 2. Estudio Base: *3D Pinball for Windows – Space Cadet* (*Full Tilt! Pinball*, 1995)

Desarrollado por Cinematronics y publicado por Maxis (con audio y música de **Matt Ridgeway** y diseño sonoro de **Donald S. Griffin**), *Space Cadet* se convirtió en el referente universal del pinball digital porque logra una respuesta sumamente satisfactoria usando recursos muy compactos.

### 2.1 Arquitectura de Audio del Motor (`PINBALL.DAT` / `SpaceCadetPinball`)
Al analizar su estructura (documentada en la descompilación abierta `SpaceCadetPinball`):
- **Separación de medios:** los efectos sonoros son archivos PCM crudos (`.WAV` indexados numéricamente: `SOUND1.WAV` hasta índices altos como `SOUND56.WAV` y eventos especiales `SOUND104+` / `SOUND827`), mientras que la música ambiental corre por separado en formato MIDI (`PINBALL.MID`, `PINBALL2.MID`).
- **Disparo sensible a la intensidad (`SoftHitSound` vs `HardHitSound`):** dentro de `PINBALL.DAT`, los componentes físicos de la mesa definen dos referencias distintas de sonido:
  - `SoftHitSound`: contacto suave o rodamiento ligero sobre una pared/componente.
  - `HardHitSound`: colisión fuerte o patada activa del componente.
  - *Lección clave:* un mismo muro o poste nunca debe sonar igual cuando la bola apenas lo roza que cuando rebota a máxima velocidad.

### 2.2 Catálogo de Efectos por Categoría en *Space Cadet*

| Categoría | Evento / Componente en *Space Cadet* | Qué escucha el jugador | Función en el *game feel* |
|---|---|---|---|
| **Actuadores del jugador** | **Flippers (subida / bajada)** | *Clack* mecánico corto y seco al subir; golpe más apagado al caer. | Confirma respuesta instantánea de las teclas/toques. |
| | **Plunger (carga y disparo)** | Resorte tensándose al mantener pulsado; latigazo metálico + salida por el carril al soltar. | Transmite energía acumulada y potencia real del tiro. |
| | **Nudge / Tilt** | Sacudida grave de gabinete; alarma electrónica severa y apagón de paletas en *Tilt*. | Advierte el límite antes de castigar al jugador. |
| **Impactos base** | **Pop Bumpers (Attack / Launch)** | Golpe seco de bobina + tono electrónico agudo/metálico; cambia de color/valor al subir de nivel. | Núcleo rítmico de la mesa; da energía a los rebotes rápidos. |
| | **Slingshots (Kicker izquierdo/derecho)** | Rebote elástico de goma con patada rápida, más corto y tenso que el bumper. | Mantiene ritmo y tensión cerca de los outlanes. |
| | **Paredes, postes y gomas** | Golpe sordo amortiguado (`SoftHit` vs `HardHit`). | Da "peso" de acero a la bola sin competir con los premios. |
| **Objetivos y carriles** | **Rollovers (Fuel / Launch / Re-entry)** | *Blip* corto y limpio, ascendente al encender luces en serie. | Enseña al jugador que completó parte de un set. |
| | **Drop Targets (Hazard / Mission / Spot)** | *Clunk* mecánico de pieza que cae + pulso electrónico; tono especial al tumbar todo el banco. | Satisfacción táctil clara de "objetivo derribado". |
| | **Flag / Spinner** | Clics rápidos repetidos proporcionales a la velocidad de giro. | Recompensa auditiva directa a la velocidad del tiro. |
| **Mecánicas temáticas** | **Launch Ramp / Hyperspace Chute** | Barrido ascendente (*whoosh* / barrido de filtro) que acompaña la subida. | Comunica "tiro exitoso a zona alta". |
| | **Wormholes (Amarillo / Rojo / Verde)** | Sonido de succión/teletransporte modulado al absorber + expulsión energética al salir. | Diferencia un portal/lock de un choque común. |
| | **Gravity Well / Black Hole** | Zumbido grave pulsante que retiene la bola y la escupe con fuerza. | Crea suspenso breve antes del lanzamiento. |
| | **Re-entry / Kickback (Salvavidas)** | Descarga eléctrica rápida + golpe metálico que devuelve la bola desde el outlane. | Alivio inmediato ("te salvaste por poco"). |
| **Estado y progresión** | **Inicio de partida / Nueva bola** | Fanfarria corta de ignición + bola cayendo al carril del lanzador. | Marca el arranque del turno. |
| | **Combustible bajo (*Fuel Warning*)** | *Beep* de alerta rítmico discreto. | Urgencia sin obligar a leer texto. |
| | **Misión iniciada / completada** | Acorde ascendente o señal de radio sintética; fanfarria triunfal al completar. | Refuerza objetivos de mediano plazo. |
| | **Ascenso de rango (*Rank Up*)** | Fanfarria más larga y ceremonial (Cadet → Ensign → Lieutenant…). | Hito memorable de la partida. |
| | **Extra Ball / Replay** | Señal brillante y distintiva de premio mayor. | Pico de dopamina. |
| | **Drain / Game Over** | Barrido descendente de pérdida + cierre grave al perder la última bola. | Cierre emocional limpio del turno. |

### 2.3 Aciertos y Limitaciones de *Space Cadet*
- **Aciertos a conservar:**
  - Sonidos muy cortos y limpios: nunca tapan el siguiente rebote.
  - Contraste clarísimo entre sonidos "de premio" (brillantes/armónicos) y sonidos "de choque" (percusivos/secos).
  - Funciona incluso **sin música** (mucha gente en Windows lo jugó solo con SFX y aun así era adictivo).
- **Limitaciones a superar en PinReddit:**
  - *Efecto metralleta:* al rebotar 6 veces entre bumpers suena exactamente el mismo `.WAV` sin variación de tono ni timbre.
  - Sin variación continua de rodamiento en rampas/rieles (*wireforms*).
  - Sin paneo estéreo (todo suena al centro) ni escalada tonal en combos/rachas.

---

## 3. Investigación en Máquinas de Pinball Arcade Reales

La historia del pinball físico explica **por qué** ciertos sonidos se volvieron el lenguaje universal del género.

### 3.1 Era Electromecánica (EM, 1950–1977): La Máquina como Instrumento
Antes de tener altavoces electrónicos, todo el sonido era acústico y mecánico:
- **Solenoides (bobinas):** un émbolo de acero golpeando un tope metálico dentro de una caja de madera resonante. Produce el *thwack* característico de flippers, bumpers y slingshots.
- **Caja de *Chimes* (xilófono electromecánico):** 3 o 4 barras metálicas afinadas golpeadas por bobinas al sumar `10`, `100` o `1,000` puntos. Creaban cascadas melódicas orgánicas (ej. *Bally Captain Fantastic*, *Gottlieb Jacks Open*).
- **Campanas y relevadores:** clics de conteo de tambores de puntaje y campanas de premio.
- **El *Knocker*:** el sonido más icónico del pinball arcade. Es una bobina pesada que golpea una placa metálica atornillada al interior del gabinete produciendo un **¡CRACK!** seco parecido a un disparo. Sonaba al ganar un *Replay* (juego gratis) o al acertar el *Match* final, avisando a toda la sala arcade.
  - *Aplicación a PinReddit:* usar una versión controlada del *Knocker* al superar el **Récord Personal (`NEW RECORD!`)** o al lograr un premio mayor (`balcon` +10,000 / `Skill Shot`).

### 3.2 Era Solid-State Temprana (1978–1985): Nace el Audio Reactivo
- ***Gorgar* (Williams, 1979):** primera máquina comercial con voz sintetizada (apenas 7 palabras en 12 KB de ROM: *"Gorgar speaks"*, *"Me got ya"*, *"Beat me"*). Su mayor innovación fue un **latido cardíaco de fondo que aceleraba el pulso** conforme crecía la tensión del juego.
- ***Firepower* (1980) y *Black Knight* (1980):** introdujeron efectos sintetizados en capas (disparos, explosiones, risas metálicas) que sustituían a las campanas mecánicas y daban identidad de ciencia ficción/fantasía.

### 3.3 Era Alfanumérica y DMD / Williams System 11 y DCS (1986–1999): La Edad de Oro
En los 90, Williams/Bally perfeccionó la ingeniería de audio interactivo con la placa **DCS (Digital Compression System)** de 16 bits, logrando reproducir música, voces y efectos simultáneos con claridad de estudio.

| Máquina referente | Año / Diseñador de audio | Innovación sonora clave | Qué podemos tomar para PinReddit |
|---|---|---|---|
| ***FunHouse*** | 1990 (Chris Granner) | Voz de personaje (Rudy) que reacciona al estado del jugador y se burla o alerta en tiempo real. | Conectar eventos clave (récord, drain, racha) con micro-sonidos/reacciones de la mascota **Rubí**. |
| ***The Addams Family*** | 1992 (Chris Granner) | Música temática que cambia de arreglo por modo + ***ducking* agresivo** para que voces y golpes nunca se pierdan bajo la música. | Si añadimos música de fondo, aplicar *ducking* automático en premios grandes y lanzamientos. |
| ***Twilight Zone*** | 1993 (Chris Granner) | Diferenciación acústica por material (bola de cerámica *Powerball* más ligera y brillante que la de acero) + ambiente tenso en *multiball*. | Oportunidad directa para el **selector de bolas** de PinReddit (bola de acero, cráneo, campana, d20, bomba, etc. con matiz de impacto sutil). |
| ***Attack from Mars*** | 1995 (Dan Forden) | Ritmo cómico vertiginoso, fanfarrias de metales y capas sonoras que escalan al destruir platillos. | Escalada de intensidad en combos sostenidos (`heat`). |
| ***Medieval Madness*** | 1997 (Brian Schmidt) | Narrativa progresiva por impacto: cada golpe al castillo suena a madera quebrándose y piedra derrumbándose hasta la fanfarria de destrucción. | Hacer que golpes repetidos a un mismo objetivo o vallas (`VALLA_PASADAS`) suenen distintos en el 1.er golpe vs el último golpe antes de caer. |

### 3.4 Era Moderna (Stern SAM / Spike 2, Jersey Jack)
Las máquinas actuales combinan audio estéreo con subwoofer y *shaker motors* físicos, pero **jamás silencian las bobinas mecánicas**. Los diseñadores de sonido esculpen la ecualización (EQ) de la música y los SFX para dejar espacio físico al chasquido real de los flippers y bumpers.

---

## 4. Investigación en Juegos de Pinball Digital

| Juego | Plataforma / Año | Estilo sonoro | Técnicas destacables |
|---|---|---|---|
| ***Pinball Dreams* / *Pinball Fantasies*** | Amiga / PC (1992, Olof Gustafsson) | Música *tracker* (MOD) + SFX mecánicos muy limpios. | Separación extrema de frecuencias: la música llena el fondo melódico mientras clics, bumpers y rampas tienen transientes secos y brillantes que atraviesan la mezcla sin ensuciarla. |
| ***Devil's Crush*** (*Devil Crash*) | TurboGrafx-16 (1990, Compile) | Chiptune metal/ocultista (PSG). | Rompió la estética "alegre" del pinball; combinó golpes mecánicos con sonidos temáticos orgánicos/oscuros (gritos, estruendos, órganos). Referente directo para `CRYPT TABLE`. |
| ***Pokémon Pinball*** | Game Boy Color (1999) | Chiptune portátil con canales muy limitados. | Uso de **micro-jingles pavlovianos** de 0.3–1.2 s: cada captura, multiplicador o bono tiene una firma melódica inolvidable aun con 4 canales de audio. Ideal como referencia de claridad en celular. |
| ***Demon's Tilt* / *XenoTilt*** | PC / Consolas (2019 / 2023) | Neo-retro 16-bit + synth industrial / *bullet-hell*. | En pantallas saturadas de acción, usa jerarquía estricta de volúmenes y brillo espectral para que el jugador siempre identifique dónde rebotó la bola por puro oído. |
| ***Pinball FX* / *Zen Pinball*** | Multiplataforma (Zen Studios) | Mezcla cinematográfica moderna + *foley* multicapa. | Transiciones suaves de música por fase, *sidechain/ducking* en impactos fuertes y capas de material diferenciadas (plástico, madera, cristal, riel metálico). |
| ***Visual Pinball (VPX / VPE)*** | Comunidad PC / Gabinetes virtuales | Simulación física + **SSF (Surround Sound Feedback)**. | Demostró dos prácticas hoy estándar: (1) **audio de rodamiento continuo** modulado por la velocidad de la bola y tipo de superficie (*wood* vs *wireform*); (2) **pools *round-robin*** con variación aleatoria de pitch y volumen en cada impacto. |

---

## 5. Taxonomía Maestra y Anatomía Acústica de los SFX de Pinball

Esta tabla resume todos los sonidos esenciales de una mesa de pinball y cómo está construido cada uno acústicamente:

| Componente | Acción física | Anatomía acústica (Transiente + Cuerpo + Cola) | Modulación recomendada | Prioridad |
|---|---|---|---|---|
| **Flipper Up** | Bobina sube la paleta al tope. | Clic metálico seco (`1–4 kHz`, 8 ms) + golpe grave de madera/bobina (`90–180 Hz`, 35 ms). | Micro-variación de pitch `±3%` para evitar sonido robótico. | Alta (respuesta inmediata) |
| **Flipper Down** | Paleta cae al tope de reposo. | Golpe amortiguado más suave y grave (`70–140 Hz`, 25 ms), `-6 dB` respecto a la subida. | Sutil; no debe competir con impactos de bola. | Baja-Media |
| **Plunger Pull (carga)** | Resorte tensándose (`0→100%`). | Serie de clics/dientes metálicos o zumbido ascendente continuo conforme sube `charge`. | Frecuencia/paso ligado a `charge` (`0..1`); pulso rápido de tensión al `≥85%` y pulso alerta en `100%`. | Media |
| **Plunger Release** | Resorte libera y dispara la bola. | Latigazo metálico (*twang* breve) + golpe seco a la bola + breve deslizamiento en carril. | Volumen y brillo proporcionales a `power` (`0..1`). | Alta |
| **Pop Bumper** | Aro mecánico patea la bola radialmente. | Golpe de bobina (`120–220 Hz`) + *ping* metálico/chime o pulso temático (`600–2,200 Hz`, 80–140 ms). | **Escalada tonal en racha** (sube por notas de una escala) + jitter `±4%` + *cooldown* `35 ms`. | Alta |
| **Slingshot** | Goma tensada + bobina lateral patea rápido. | Chasquido de goma elástico (ruido filtrado `800–2,500 Hz`, 25 ms) + patada corta (`150 Hz`). | Más corto y seco que el bumper; jitter `±5%`. | Media-Alta |
| **Standup / Drop Target** | Impacto directo en placa rígida. | Golpe plástico/metálico seco + tono armónico claro (`250–1,500 Hz`, 120–200 ms). | Tono ascendente si el jugador golpea varios blancos seguidos. | Media-Alta |
| **Muro / Poste / Rebote** | Colisión pasiva sin patada activa. | Golpe breve amortiguado (`SoftHit` suave y apagado; `HardHit` más seco y brillante). | Volumen y filtro pasa-bajos mapeados a velocidad normal de impacto (umbral mínimo para ignorar micro-roces). | Baja |
| **Rampa / Wireform (`rail`)** | Bola sube y rueda por riel metálico elevado. | Entrada: *whoosh* ascendente / campana corta. Trayecto: siseo metálico resonante (*rail zing*) o vibración continua. | Frecuencia/volumen del rodamiento modulados por la velocidad real sobre el riel. | Media-Alta |
| **Lock / Portal / Kickout** | Bola queda retenida y luego es expulsada. | Captura: golpe hueco + sonido de succión/carga (`0.8–0.9 s`). Expulsión: disparo neumático/bobina fuerte + acorde de premio. | La pausa (`lockTime` / `kickoutTime`) crea un **arco de suspenso sonoro** perfecto. | Muy Alta |
| **Valla de Outlane (`valla`)** | Barrera detiene la bola antes de caer. | Choque metálico vibrante + escudo energético/salvavidas. Si es la última pasada (`quedan === 0`), añade sonido de compuerta bajando/desactivándose. | Diferenciar claramente golpe "aún resiste" vs "valla caída (peligro)". | Alta |
| **Rollover / Sensor** | Bola pasa sobre interruptor de alambre. | Micro-clic seco (`3–6 kHz`, 5 ms) + *blip* tonal limpio. | Subir nota en cada carril encendido. | Media |
| **Nudge (auto o manual)** | Empujón a la mesa/bola atascada. | Golpe sordo grave de gabinete (`60–110 Hz`, 60 ms). | Discreto para no confundir con fallo. | Media |
| **Drain (pérdida de bola)** | Bola cae por el centro inferior. | Descenso tonal breve + golpe hueco de canaleta/bandeja + breve pausa antes de servir nueva bola. | Sin castigo estridente; claro y resolutivo. | Muy Alta |
| **Game Over** | Fin de la última bola. | Arpegio descendente concluyente o acorde final temático (1.0–1.8 s). | Limpia/detiene loops activos. | Máxima |
| **Knocker / Nuevo Récord / Skill Shot** | Logro mayor o marca batida. | *Crack* mecánico seco (estilo *Knocker*) + fanfarria corta brillante (0.4–1.0 s). | Corta todo lo demás por unos milisegundos (*ducking*). | Máxima |

---

## 6. Principios de Ingeniería de Audio para Pinball Digital

Para que los sonidos se sientan profesionales en navegador y celular, hay 6 reglas técnicas igual de importantes que los timbres:

### 6.1 Evitar el "Efecto Metralleta" (Anti-Fatiga)
Cuando una bola queda atrapada rebotando entre 3 pop bumpers a 10 golpes por segundo, repetir un archivo idéntico produce un zumbido artificial molesto. Solución:
1. **Pitch jitter:** variar la afinación ligeramente en cada disparo (`0.96` a `1.04`, o `±4%`).
2. **Ganancia por velocidad:** impactos lentos suenan más suaves y con menos agudos (filtro *low-pass* dinámico).
3. **Cooldown por tipo de fuente:** limitar disparos idénticos a mínimo `30–45 ms` (y `60 ms` en muros/postes) para evitar cancelación de fase o saturación.

### 6.2 Escalada de Tono (*Pitch Escalation*) como HUD Invisible
El oído detecta cambios de altura tonal más rápido de lo que el ojo lee un marcador:
- **En rachas (`comboCount`):** subir la nota de la capa electrónica de bumpers/blancos siguiendo una **escala pentatónica mayor o menor** (ej. `C5 → D5 → E5 → G5 → A5 → C6 → D6 → E6`, tope en +1 octava). Al expirar la ventana de racha (`~2.4 s`), vuelve a la nota base.
- **En el lanzador (`0–100%`):** subir frecuencia suavemente con `charge` y dar un clic/brillo distinto al cruzar la banda de **Skill Shot (`72–84%`)** (si se desea pista auditiva sutil) y al tocar `100%`.

### 6.3 Jerarquía de Mezcla, Polifonía y *Limiter*
En una mesa rápida pueden dispararse 5 eventos en `100 ms`.
- **Polifonía controlada:** tope de `10–12` voces activas simultáneas (reciclando la voz más vieja de baja prioridad).
- **Cadena del Master Bus en Web Audio:**
  `[Capas SFX + Música] → DynamicsCompressorNode (limitador suave) → MasterGain → destination`
  Esto evita distorsión/clipping digital en bocinas de celular cuando coinciden un bumper, un slingshot y una fanfarria.
- **Ducking:** cuando entra un evento de prioridad Máxima (`balcon`, `hotel`, `metro`, `lock`, `skill`, `new_record`, `game_over`), bajar temporalmente la música/ambiente (`-8 dB` por `0.5–1.0 s`) con rampa suave (`exponentialRampToValueAtTime`).

### 6.4 Paneo Estéreo Sutil por Posición (`StereoPannerNode`)
Como las mesas de PinReddit conocen las coordenadas `x` de cada impacto (`0 .. mesa.ancho`), mapear `x` a un paneo suave entre **`-0.42` (izquierda)** y **`+0.42` (derecha)** (nunca paneo extremo `-1/+1`, que cansa en audífonos):
- Flipper izquierdo a `-0.35`, flipper derecho a `+0.35`.
- Lanzador y carril derecho a `+0.40`.
- Bumpers, blancos, slingshots y vallas según su posición horizontal real.

### 6.5 Audio Continuo Modulado (Rodamiento en Rieles y Carga)
Dos sonidos que elevan muchísimo la sensación de calidad sin costar CPU:
1. **Riel (`modo === "riel"`):** un generador de ruido filtrado por banda resonante (*bandpass* en `1,200–2,800 Hz`) cuyo volumen y frecuencia siguen la velocidad de `RailRide`. Al instante sientes que la bola despega de la madera y corre por un riel de metal.
2. **Carga del lanzador (`charging`):** ticks mecánicos espaciados conforme el porcentaje sube cada `5%` o `10%` (sincronizados exactamente con los 10 LEDs del carril y los bloques del DMD).

---

## 7. Mapeo Directo al Proyecto PinReddit (`pindungeon-daily`)

### 7.1 Mapa Completo de Eventos Reales de `fisicaGemini.js` + Interfaz

| Evento / Origen en código | Puntos actuales | Capa 1: Mecánica (común a las 5 mesas) | Capa 2: Electrónica / Temática (varía por mesa) | Regla especial |
|---|---|---|---|---|
| **Flipper Up** (`setFlipper(i, true)`) | — | *Clack* de solenoide + thump corto (`40 ms`) | Ninguna (mantener 100% táctil y seco) | Pan `±0.35`, pitch jitter `±3%` |
| **Flipper Down** (`setFlipper(i, false)`) | — | Tope amortiguado suave (`25 ms`, `-7 dB`) | Ninguna | Pan `±0.35` |
| **Plunger Charge** (`lanzador.ts`) | — | Clic de resorte/trinquete cada `10%` (10 pasos) | Tono ascendente muy suave ligado a `charge` | Pulso agudo sutil al entrar a `72–84%` (Skill) y vibrato en `100%` |
| **Plunger Release** (`launch(power)`) | — | Latigazo de resorte + golpe seco a bola | Breve barrido energético proporcional a `power` | Pan `+0.40` |
| **`skill`** (`fisicaGemini.js`) | `+1,500` | Micro-*knocker* seco | Arpegio rápido brillante de 3–4 notas (`C-E-G-C`) | Prioridad Alta; dispara al soltar en banda `72–84%` |
| **`bumper`** | `+100` | *Thwack* de bobina (`130 Hz` + transient) | Chime/pulso temático que **escala en pentatónica** con racha | Cooldown `35 ms`, pan por `x` |
| **`sling`** | `+10` | Rebote de goma elástico + bobina corta | Ping muy breve y discreto (`-4 dB` vs bumper) | Cooldown `40 ms`, pan por `x` |
| **`blanco`** | `+250` | Golpe seco de target rígido | Tono armónico medio-brillante (sube en serie) | Pan por `x` |
| **`rail_in`** | — | Golpe de boca metálica | *Whoosh* ascendente corto (`150 ms`) | Arranca loop sutil de rodamiento en riel |
| **Rodando en `riel`** (`modo === "riel"`) | — | Siseo metálico (*wireform* filtrado) | Ninguna o leve resonancia espacial | Volumen/frecuencia ligados a rapidez; se corta al salir |
| **`rail_back`** | — | Frenado breve de riel | Tono descendente corto ("no alcanzó a subir") | Corta loop de riel |
| **`rail_out`** (`rielBajada` / `domo` / `rampa` / `balcon`) | `+500` a `+10,000` | Salida metálica al playfield | Escalado por premio: `500` = acorde corto; `1,500–2,000` = arpegio medio; `10,000` (`balcon`) = fanfarria grande + *knocker* | Corta loop de riel; `balcon` aplica *ducking* |
| **`lock`** | `+2,500` | Captura mecánica hueca + rampa de carga (`0.8 s`) | Pulso creciente durante `lockTime` → estallido/arpegio al liberar | Aprovecha `TUNING.lockTime = 0.8s` |
| **`kickout`** | `+1,000` | Caída en hoyo → pausa (`0.9 s`) → patada fuerte al salir | Zumbido/carga corta + tono de premio al expulsar | Aprovecha `TUNING.kickoutTime = 0.9s` |
| **`portal`** (`hotel` / `metro`) | `+5,000` / `+3,000` | Captura en compuerta + arranque motorizado | Firma temática única (ej. campana/ascensor en `hotel`, turbina/túnel en `metro`) | Prioridad Muy Alta |
| **`valla`** (`quedan: 1` o `0`) | — | Choque metálico fuerte (`SAVED!`) | Escudo/rebote brillante; si `quedan === 0`, añade descenso mecánico ("valla abatida") | Alerta clara de pérdida de protección |
| **`nudge`** (auto-desatasco) | — | Golpe grave de gabinete (`70 Hz`) | Ninguna | Discreto |
| **Muro / Poste / Rebote** *(opcional, sin evento aún)* | — | `SoftHit` / `HardHit` según velocidad de colisión | Ninguna | Solo si `speed > 120 px/s`, cooldown `60 ms` |
| **`drain`** | — | Caída hueca + canaleta | Barrido descendente breve (`350 ms`) | Seguido de bola entrando al carril (`0.4 s` después) |
| **`game_over`** | — | Silencio de bobinas + cierre mecánico | Acorde/cadencia final (`1.2 s`) | Máxima prioridad |
| **`new_record`** (al superar `bestScore`) | — | **Knocker** clásico (golpe seco de gabinete) | Fanfarria breve triunfal (conecta con reacción de Rubí) | Máxima prioridad, 1 vez por partida |
| **UI / Menú** (`splash`, selector de mesas/bolas) | — | Clic de botón arcade micro-switch | Bip retro corto al navegar / confirmación al iniciar | Volumen moderado (`-4 dB`) |

### 7.2 Identidad Sonora Sugerida para las 5 Mesas Diarias

En lugar de construir 5 sistemas separados, la arquitectura más inteligente y económica para PinReddit es:
- **1 sola Capa Mecánica compartida** (flippers, plunger, muros, rieles, drain, knocker) que garantiza consistencia física en todo el juego.
- **5 Perfiles de Capa Electrónica ("Sound Themes")** seleccionados por `TableId` (cambiando forma de onda, escala musical, envolvente y pequeños timbres clave):

| `TableId` | Nombre visible | Referente sonoro | Escala musical (combos) | Carácter de la Capa Electrónica |
|---|---|---|---|---|
| `espacio` | **SPACE STATION** | *Space Cadet* (1995) | Pentatónica mayor brillante | Ondas senoidales/triangulares limpias, barridos láser/hyperspace, *chimes* espaciales cristalinos, portales tipo *wormhole*. |
| `gemini` | **CRYPT TABLE** | *Devil's Crush* / *Medieval Madness* | Menor armónica / frigia | Campanas FM oscuras, órganos sintéticos cortos, eco metálico sutil en `lock` y `balcon`, golpes pétreos pesados. |
| `ciberciudad` | **NEON CITY** | *Pinball Dreams* / Synthwave | Menor pentatónica / dórica | Sierras filtradas (*low-pass* resonante), arpegios FM rápidos de 16 bits, chispazos eléctricos en bumpers y vallas. |
| `templo` | **JUNGLE TEMPLE** | Arcade aventura / percusión ritual | Pentatónica exótica (Hirajoshi / mayor) | Marimba/madera resonante en bumpers, gong metálico en premios grandes, flauta/soplo sintético en rampas y portales. |
| `nocturna` | **NIGHT CITY** | Arcade 90s urbano / *Noir* | Blues / menor jazz | Vibráfono/rhodes eléctrico en bumpers, campana elegante en portal `hotel`, estruendo subterráneo resonante en `metro`, *brass* sintético en premios. |

### 7.3 Enfoque Técnico Recomendado para Devvit Web (Web Audio API)

Comparativa de opciones para `pindungeon-daily`:

| Enfoque | Peso en bundle | Copyright / IP | Latencia y dinamismo | Veredicto para PinReddit |
|---|---|---|---|---|
| **A) 100% Síntesis Procedural (Web Audio API)** | **~8–15 KB** de JS/TS (0 KB de MP3/WAV) | 100% propio, cero riesgo legal | Latencia mínima; control total de pitch, velocidad, combo y 5 temas de mesa | **Recomendado como base principal** (arranque inmediato, ideal para Devvit y móvil) |
| **B) Híbrido (micro-samples propios/CC0 para foley mecánico + Web Audio para capa electrónica)** | ~80–200 KB (`.ogg`/`.mp3` muy cortos de `<150 ms`) | Seguro si se graban o verifican CC0 sin atribución conflictiva | Excelente realismo en flippers/bumpers + flexibilidad total en premios | **Mejor opción de pulido final** si después de probar A queremos un *clack* de flipper o *wireform* hiperrealista |
| **C) Banco completo de samples `.WAV`/`.MP3`** | 2–10 MB+ | Alto riesgo si se buscan packs externos | Menos flexible para 5 mesas y escaladas suaves | Descartado para Devvit Web móvil |

### 7.4 Recetas Concretas de Síntesis Procedural (Web Audio API)

Cada sonido mecánico y electrónico clave puede sintetizarse en pocas líneas sin librerías externas:

1. **Flipper Up (*Clack* de solenoide):**
   - Capa transiente: `AudioBuffer` corto de ruido blanco (`12 ms`) → `BiquadFilter(bandpass, 2400 Hz, Q=1.5)` → caída exponencial rápida (`0.015 s`).
   - Capa cuerpo: oscilador `triangle` con barrido rápido de `210 Hz → 75 Hz` en `35 ms` → ganancia con caída exponencial (`0.045 s`).
2. **Pop Bumper (*Thwack* + Chime escalable):**
   - Mecánico: `sine` con pitch drop `260 Hz → 85 Hz` en `30 ms` + ruido *bandpass* `1800 Hz` (`10 ms`).
   - Electrónico: oscilador (onda según tema de mesa, ej. `triangle`/`square` filtrada) en la nota de la escala del combo actual (`freq = baseFreq * scaleRatio[comboIdx]`), ataque `2 ms`, decaimiento `110 ms`.
3. **Slingshot (Rebote de goma):**
   - Ruido filtrado *bandpass* con barrido rápido `900 Hz → 2200 Hz` en `25 ms` + `triangle` `170 Hz → 110 Hz` en `28 ms`.
4. **Plunger Release (Resorte + disparo):**
   - `sawtooth` filtrada (`lowpass 1600 Hz`) con pitch rápido `140 Hz → 420 Hz → 180 Hz` en `90 ms` + ruido filtrado para el impulso inicial. Ganancia escalada por `0.4 + 0.6 * power`.
5. **Wireform / Riel continuo:**
   - Buffer de ruido en loop → `BiquadFilter(bandpass, freq = 1400 + speed * 1.1, Q = 6)` + segundo pico resonante ligero → volumen proporcional a `speed`, con `fade-in/out` de `30 ms`.
6. **Knocker (Nuevo Récord / Replay):**
   - Ruido blanco de `20 ms` filtrado *highpass* `1200 Hz` + golpe `square` muy corto `320 Hz → 60 Hz` en `25 ms` con `WaveShaper` ligero para darle el *crack* seco contra madera/metal.
7. **Requisitos críticos de navegador móvil (Safari iOS / Reddit WebView):**
   - Crear el `AudioContext` de forma perezosa y llamar a `ctx.resume()` dentro del primer evento `pointerdown` / `keydown` del jugador.
   - Pre-generar 1 solo `AudioBuffer` de ruido blanco (1 segundo) al inicializar y reutilizarlo en todos los impactos (cero asignaciones pesadas por frame).
   - Incluir control de **Mute** visible (tecla `M` + ícono discreto en el shell) guardado en `localStorage`.

---

## 8. Plan de Trabajo Sugerido (Para Cuando Pasemos a Código)

Cuando decidamos implementarlo en `pindungeon-daily`, este es el orden más limpio y medible:

1. **Fase 1 — Módulo puro de reglas de audio (`sonidoReglas.ts` + tests):**
   - Lógica pura sin Web Audio (testeable con `node --test`): mapeo de eventos → notas de escala por combo, cálculo de paneo estéreo, reglas de *cooldown*/throttling y parámetros por `TableId`.
2. **Fase 2 — Motor Web Audio base (`sonido.ts`) + Capa Mecánica:**
   - Inicialización segura en Safari/iOS, Master Limiter, buffer de ruido compartido, y síntesis de flippers, lanzador (carga + disparo), bumpers, slingshots, blancos, vallas, rieles, lock/kickout/portal, drain y game over.
3. **Fase 3 — 5 Temas de Mesa + Escalada de Combos + Knocker:**
   - Diferenciar la capa electrónica para `gemini`, `ciberciudad`, `espacio`, `templo` y `nocturna`, conectar `comboCount` y `new_record`, más sonidos de menú/UI.
4. **Fase 4 — Pulido (opcional):**
   - Añadir `SoftHit`/`HardHit` en colisiones con muros/postes, matiz sutil por tipo de bola equipada y decidir si se añade música/ambiente por mesa con *ducking* o si el juego brilla mejor solo con SFX (estilo *Space Cadet* clásico).

---

## 9. Decisiones Abiertas para Trabajarlo con Aldo

1. **¿Solo SFX (estilo clásico *Space Cadet* limpio) o SFX + música de fondo por mesa con *ducking*?**
2. **Enfoque técnico:** ¿arrancamos **100% Web Audio procedural** (cero peso, cero riesgo de licencias, entrega rápida) o quieres combinarlo con **micro-samples mecánicos CC0** para flippers/bumpers?
3. **Identidad de las 5 mesas:** ¿te late la diferenciación de la sección 7.2 (misma capa mecánica + 5 perfiles temáticos electrónicos) o prefieres una sola identidad unificada "PinDungeon retro-arcade"?
4. **Bolas especiales:** ¿quieres que las bolas desbloqueables (acero, cráneo, campana, d20, etc.) cambien ligeramente el sonido de impacto (inspirado en la *Powerball* de *Twilight Zone*)?
