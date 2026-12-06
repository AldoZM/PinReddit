# Diseño: combo en globo de cómic con contorno-medidor y pop al cerrar

Fecha: 2026-12-05. Rama: `feat/pulido-efectos` (sale de `feat/musica-fl-studio` con los sonidos locales mezclados).
Maqueta aprobada por Aldo: `maqueta_globo2.py` (GIF `globo_v2.gif`, scratchpad de la sesión).

## Intención

El combo es lo que más llama la atención de Aldo en los efectos. Hoy es una etiqueta chica en la esquina
(`6 HIT`, barra de tiempo abajo, `FEVER!`) que se pierde sobre la mesa. Se quiere algo vivo, con la energía
de los contadores de combo tipo Pizza Tower, pero con arte propio: un **globo con forma de cómic** cuyo
**contorno es el medidor** que se vacía con el tiempo, y un **pop** (imagen y sonido) cuando el combo
termina y muestra el total.

## Metas

- El contador de combo vive dentro de un globo con forma de cómic, en la esquina superior izquierda del área
  de juego (donde está la etiqueta de hoy).
- El contorno del globo es la barra de tiempo: se vacía en sentido del reloj desde las 12 en los `2.4 s` de
  `COMBO_VENTANA`; lo gastado queda oscuro y el último cuarto parpadea en rojo. Cada golpe lo rellena.
- La forma cambia con el nivel que ya existe en `nivelCombo()`:
  - `2` golpes: redondo, contorno oro (`#feae34`).
  - `warm` (3+): un poco ondulado, oro, texto `NICE`.
  - `hot` (6+): con más picos, contorno naranja (`#f77622`), número rojo (`#e43b44`), `HOT!`, tiembla 1 px.
  - `fever` (10+): de picos, contorno cian (`#2ce8f5`) que parpadea en blanco, `FEVER!`, tiembla 2 px.
- En cada golpe el número rebota (se ve a zoom 4 un instante y vuelve a zoom 3) y el globo da un tirón de 1 px.
- Al terminar un combo de 3+ (cuando hoy aparece `resumen`): el globo de picos **revienta** en esquirlas
  blancas, suena el **pop**, y sale un globo redondo con `N HIT` (oro, zoom 2) y `+PUNTOS` (zoom 1).
  A los ~1.5 s el resumen se va sin sonido.

## No metas

- Rubi no entra (ni cara, ni frases, ni cola de diálogo): no alcanza el tiempo antes de la entrega del 8-dic.
- No es un globo de diálogo literal: sin cola, nadie habla.
- No cambia la lógica del combo (`efectos.ts`): ventana, niveles, `sling` que solo refresca, puntos visuales.
- No cambian los LEDs de combo del riel izquierdo ni el calor del tablero.

## Anti-metas

- Que tape el juego: el globo no debe pasar de ~120×60 px lógicos en `fever` (el de la maqueta mide 104×52
  más los picos), ni salirse del borde izquierdo de `#fx`.
- Que se lea mal en celular: contorno-medidor de 3 px con 1 px oscuro (`#181425`) por fuera y sombra de 2 px.
- Que se vea genérico: solo la fuente arcade del juego (`fuente_arcade.png`) y colores Endesga 32.
- Que cueste cuadros: nada de alocaciones por cuadro (regla del plan de efectos).

## Restricciones

- Capa `#fx` 2D de `288×512` (`overlay2d.js`), pixeles enteros, sin suavizado.
- Textos en inglés. Código en inglés con comentarios breves `//`.
- Commits en español, sin firma de IA. Sin push hasta que Aldo lo pida.

## Enfoques considerados

- **A) Globo solo (elegido).** El globo con forma de cómic, sin personaje. Es lo que pidió Aldo y cabe en el tiempo.
- **B) Rubi al lado del globo, burlándose.** Descartado por fechas; queda para después de la entrega.
- **Sonido del pop:** usar el audio del video de YouTube ("Cute Pop Sound Effects") se descartó: no tiene
  licencia visible y bajar audio de YouTube va contra sus reglas. Se produce un pop propio en FL Studio
  con el video solo como referencia de oído.

## Cómo, lo que ya se decidió

- **Dibujo:** se reemplaza el bloque 4 de `overlay2d.js` (insignia y resumen). La forma sale de un contorno
  polar `r(θ)` con onda triangular (cantidad y altura de picos por nivel, girando despacio); el anillo del
  contorno se ordena por ángulo una vez por forma y se pinta encendido/apagado según `comboTimer / COMBO_VENTANA`.
  Para no alocar por cuadro, las formas de cada nivel se precalculan (máscara y anillo ordenado) al iniciar,
  con unos pocos cuadros de giro por nivel.
- **Momento del pop:** cuando `efectos.ts` crea `resumen` (combo de 3+ que expira). El juego necesita
  enterarse de ese instante (por ejemplo, que `avanzarEfectos` regrese `comboCerrado`).
- **Sonido:** `combo_pop` nuevo en `sfx_manifest.json` y en `sfx.ts`, con 2 o 3 variaciones de tono.
  Receta: seno corto que cae de ~1,200 a ~300 Hz en ~40 ms, cola muy corta, y un clic de ruido al
  ataque. Se produce en FL (`Audio/fl/`, mismo flujo de `.mid` y `process_render.py`) y Aldo lo aprueba de oído.

## Queda al constructor

- Los números exactos de picos, amplitud y velocidad de giro por nivel (partir de la maqueta: 0/9/11/14 picos,
  amplitud 0/0.05/0.10/0.20).
- Dónde precalcular las formas y cómo guardarlas (canvas por forma o lista de pixeles).
- Las esquirlas del pop (la maqueta usa 12 cuadros blancos de 3 px que salen en 0.25 s).
- Si `combo` de 2 que expira hace algo (hoy no hay resumen para menos de 3; se queda así).

## Siguiente, fuera de este diseño

Pulidos que se vieron en el GIF de antes y quedan en la lista: pop-ups `+100` difíciles de leer
(sin contorno), chispas y ondas casi invisibles en celular, el `+100` del DMD encima de `HOLD TO LAUNCH`,
y el barrido de paleta que casi nunca sale (hallazgo de la revisión de código).

## Ampliación aprobada (2026-12-05): rangos con palabras y frenesí

Maqueta aprobada: `maqueta_globo6.py` / `globo_v6.gif` (scratchpad de la sesión; copia en `.superpowers/sdd/2026-12-05-globo-combo/`).
Sustituye la tabla de 4 niveles de arriba **solo para el globo**; LEDs, calor del tablero, estela y pulso de pantalla siguen con `nivelCombo()` (fever desde 10).

**Tono:** al principio se burlan de ti, luego se pone "cool" y al final se vuelve "freak" (como Pizza Tower, con palabras propias).
Abajo de 9 golpes las palabras van en **minúsculas**; desde 9, en MAYÚSCULAS.

| Desde | Palabra | Familia de color | Picos | Amplitud | Temblor |
|---|---|---|---|---|---|
| 2 | (ninguna) | oro | 0 | 0 | 0 |
| 3 | `meh...` | oro | 9 | 0.03 | 0 |
| 5 | `okay i guess` | oro | 9 | 0.05 | 0 |
| 7 | `lucky shot?` | oro | 9 | 0.07 | 0 |
| 9 | `NOT BAD` | naranja | 11 | 0.09 | 1 |
| 11 | `SMOOTH` | naranja | 11 | 0.11 | 1 |
| 13 | `SLICK!` | cian | 14 | 0.14 | 2 |
| 15 | `STYLISH!` | cian | 14 | 0.17 | 2 |
| 18 | `UNHINGED` | magenta | 17 | 0.20 | 2 |
| 21 | `FERAL!!` | magenta | 17 | 0.20 | 3 |
| 24 | `DERANGED` | arcoíris | 20 | 0.20 | 3 |
| 27 | `MONSTROUS` | arcoíris | 22 | 0.20 | 3 |
| 30+ | `FREAK!!!` | arcoíris | 24 | 0.20 | 3 |

Familias (contorno encendido / número): oro `#feae34`/`#feae34`; naranja `#f77622`/`#e43b44`; cian: contorno alterna `#ffffff` y `#2ce8f5`, número `#2ce8f5`;
magenta: contorno alterna `#ff0044` y `#feae34`, número `#ff0044`; arcoíris: contorno y número recorren `#feae34`, `#f77622`, `#e43b44`, `#2ce8f5`, `#63c74d`.
El parpadeo rojo del último cuarto del tiempo sigue ganando sobre todo.

**Frenesí** `f = clamp((combo − 12) / 18, 0, 1)` (empieza en 13, máximo en 30), todo visual, sin cambiar `COMBO_VENTANA`:
- los picos giran más rápido (velocidad × `1 + 4f`);
- franjas que corren sobre el contorno encendido (1 de cada 3 pixeles en blanco, o amarillo `#fee761` si el contorno ya es blanco), más rápidas con `f`;
- chispas de pixeles (blanco y `#fee761`, `2 + 6f`) que salen del punto del contorno que se está vaciando;
- cada letra de la palabra tiembla por separado (hasta ±2 px con `f`);
- el globo "respira" (radio ±5 % con `f`, rápido).

Después de 30 se queda en `FREAK!!!` (decisión de Claude: con el prefijo `VERY` las palabras no caben). Las palabras deben caber dentro del globo a zoom 1.

## Segunda ampliación aprobada (2026-12-05): rango hasta 60 y muchos colores

Maqueta aprobada: `maqueta_globo8.py` / `globo_v8.gif` (copia en `.superpowers/sdd/2026-12-05-globo-combo/`).
Sustituye la tabla de rangos de la ampliación anterior. Aldo pidió más frases para un rango grande y "muchos más colores"
cuando el combo está alto, para que se sienta frenético.

Rangos (desde, palabra, familia, picos, amplitud, temblor). Minúsculas abajo de 9, mayúsculas desde 9; después de 60 se queda en `FREAK!!!`:
- burla (oro): 2 `` 0 0 0 · 3 `meh...` 9 0.03 0 · 4 `cute.` 10 0.038 0 · 5 `okay i guess` 10 0.047 0 · 6 `yawn...` 10 0.056 0 · 7 `lucky shot?` 11 0.064 0 · 8 `kinda ok?` 11 0.073 0
- cool (naranja): 9 `NOT BAD` 11 0.081 1 · 10 `DECENT` 12 0.089 1 · 11 `SMOOTH` 12 0.098 1 · 12 `NEAT!` 12 0.107 1
- cool (cian): 13 `SLICK!` 13 0.115 2 · 14 `SHARP!` 13 0.124 2 · 15 `STYLISH!` 14 0.132 2 · 17 `SLAYING!` 14 0.149 2 · 19 `ON FIRE!` 15 0.166 2 · 21 `UNSTOPPABLE` 16 0.183 2
- freak (magenta): 23 `UNHINGED` 16 0.2 2 · 25 `FERAL!!` 17 0.2 3 · 27 `DERANGED` 18 0.2 3 · 29 `MONSTROUS` 18 0.2 3
- freak (arcoíris): 32 `CURSED` 19 · 35 `FORBIDDEN` 21 · 38 `UNHOLY!!` 22 · 41 `ABYSSAL` 23 · 44 `GROTESQUE` 24 · 48 `ELDRITCH` 24 · 52 `WHAT ARE YOU` 24 · 56 `???!!!` 24 · 60 `FREAK!!!` 24 (todos amplitud 0.2, temblor 3)

Frenesí: `f = clamp((combo − 12) / 33, 0, 1)` (empieza en 13, máximo en 45). Las demás reglas del frenesí no cambian.

**Muchos colores** (desde 23), paleta `PAL` de 10 colores Endesga 32 en este orden:
`#ff0044`, `#f77622`, `#fee761`, `#63c74d`, `#2ce8f5`, `#0099db`, `#b55088`, `#f6757a`, `#feae34`, `#e43b44`.
Cantidad de colores en uso `nc = min(10, 4 + round(6 · (combo − 23) / 22))` (4 en 23, 10 en 45); `pal(k) = PAL[k mod nc]`.
- contorno encendido: bandas de color que corren, `pal(floor(ang · (8 + 2·nc) − t · 4 · (1 + 3f)))`, y un destello blanco
  donde `floor(ang · 60 − t · 9 · (1 + 3f)) mod 7 = 0` (reemplaza a las franjas de 1 de cada 3 en estos rangos); `ang` es la fracción de vuelta desde las 12, `t` en segundos;
- cada dígito del número con su color, `pal(i + floor(t · 10))`; cada letra de la palabra con su color, `pal(i + floor(t · 16))`;
- chispas: `2 + floor(6f) + nc`, cada una de un color de la paleta;
- con `nc ≥ 6` la sombra de 2 px del globo cambia de color, `pal(floor(t · 12))`.
El relleno del globo sigue blanco (que el número se lea). El parpadeo rojo del último cuarto sigue ganando en el contorno.
Abajo de 23 todo queda como en la ampliación anterior (familias oro, naranja, cian).
