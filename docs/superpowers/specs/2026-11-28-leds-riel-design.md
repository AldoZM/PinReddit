# Diseño: barra de potencia en LEDs sobre el riel del gabinete

Fecha: 2026-11-28
Proyecto: PinReddit / `pindungeon-daily`, rama `prueba-tecnica`
Estado: aprobado por Aldo en el chat ("me parece genial los LEDs", en las 5 mesas)
Cambia: la cajita 2D del diseño `2026-11-28-lanzador-0-100-design.md` (sección 4)

## Por qué

Aldo imaginaba la barra de potencia en una pared de la máquina, no flotando encima de la mesa: en el riel amarillo del gabinete, a la derecha, junto al carril del lanzador. Tiene que estar siempre ahí, sin llamar la atención ("que no sea visible a simple vista, pero que sea como un detalle de que está ahí"), y prenderse al cargar.

## Metas

- Una fila de LEDs dentro del riel derecho del gabinete (`Cabinet_SideRail_R`) en las 5 mesas.
- Apagados: un tono más oscuro que el riel, como ranuras. Siempre visibles.
- Al cargar se prenden de abajo hacia arriba con los colores de ahora; destellan al acertar el Skill Shot.
- Se quita la cajita flotante (`fx.js`, `<canvas id="fx">`). El DMD (`POWER 74%`) se queda igual.

## No metas

Feedback de puntos (proyecto 2), cambiar la física, la franja o la velocidad de carga, tocar los generadores de los mapas.

## Anti-metas

Que los LEDs apagados se vean como un letrero brillante, o que tapen el carril o la bola.

## Enfoques

- **LEDs 3D sobre el riel (elegido):** cajitas en la cara de arriba del riel, con su material toon. Siguen la perspectiva y la sala arcade igual que el resto de la máquina.
- **Barra continua 3D:** una sola franja que se llena. Descartada: se ve menos como pieza de la máquina.
- **Dibujo 2D sobre la pantalla:** descartado, no sigue la inclinación del riel en la vista 3D.

## Lo que decidió Aldo

- LEDs separados, en el riel derecho, junto al lanzador, en las 5 mesas.
- Apagados siempre visibles pero discretos; se quita la cajita.

## Medidas (de los `.glb`, unidades three)

En las 5 mesas `Cabinet_SideRail_R` va de x 204 a 221 y de z −398 a 392; arriba en y 50 (52 en `nocturna`). El émbolo empieza en z ≈ 323.

## Decisiones mías (para revisar)

- 20 LEDs (5% cada uno), del fondo del riel (z ≈ 330) hacia arriba unos 190 de largo; cada LED de 7 × 7 y 0.4 de alto, con su cara de arriba casi al ras del riel. La medida y la posición en x se ajustan viendo la vista angosta (celular), donde el riel queda en la orilla derecha.
- La altura y el color del riel se leen del modelo al cargar (caja y material de `Cabinet_SideRail_R`), así sirve en mesas con riel de otro color (cian, blanco, dorado).
- Apagado: el color del riel oscurecido; los LEDs de la franja del Skill Shot (los que cubren 72–84%) apagados en un tono cian oscuro, solo mientras la bola aún tiene su Skill Shot.
- Prendido: cada LED con el color de su propia altura (verde, amarillo, naranja, rojo; cian en la franja), como un medidor de audio. Prenden `floor(pct / 5)` LEDs.
- 100%: toda la fila parpadea (como `MAX POWER!`).
- Skill Shot acertado: destello cian/blanco 0.35 s.
- Se prenden mientras carga y hasta 0.15 s después de soltar (como la cajita).
- La lógica de qué LED va de qué color es un módulo puro con pruebas (`leds.ts`); el dibujo (`ledsRiel.js`) solo cambia materiales cuando algo cambia. Cero geometrías o materiales nuevos por cuadro.
