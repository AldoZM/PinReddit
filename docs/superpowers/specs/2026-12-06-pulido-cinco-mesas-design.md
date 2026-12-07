# Pulido de las otras cinco mesas

Fecha: 2026-12-06. Rama: `feat/pulido-efectos`. Entrega del hackathon: 2026-12-08. Aprobado por Aldo ("Me parece bien").

## Intención

Después del piano, Aldo pidió pulir las demás mesas. El diagnóstico (capturas desde el juego, `sim_gemini.mjs 150` y `sonda_lanzador.mjs` por mesa) dejó primero problemas de juego y después de lectura.

- **Meta:** que ninguna mesa se juegue mal (lanzador, rampas que no se completan, atorones) y que la nocturna y el templo se lean sin maraña de alambres.
- **No meta:** piezas o mecánicas nuevas, cambiar reglas de puntos o música.
- **Anti-meta:** romper lo que hoy funciona en otra mesa (el motor es compartido).

## Enfoques

- **Juego primero, luego alambres (elegido):** se nota en cualquier partida; los alambres son de lectura.
- **Solo alambres:** se ve mejor en capturas, pero deja el lanzador de la nocturna fallando uno de cada tres tiros.
- **Música del piano antes:** Aldo prefirió el orden propuesto.

## Parte 1: juego (las cinco mesas)

Base del 6 de diciembre (150 bolas):
- **Nocturna:** lanzador 154/220; 120 empujones ((90,230) 78, (270,280) 34).
- **Templo:** 103 empujones en (350,370); 2 atorones en (127,665).
- **Gemini (cripta):** rampa `balcon` 0 completas de 36; 22 empujones ((360,100) 10, (320,400) 7).
- **Espacio:** 48 empujones ((350,440) 28, (30,440) 10).
- **Ciberciudad:** 84 golpes a bumpers; 1 atorón en (273,665).

Para aceptar, por mesa: lanzador ≥ 214/220; 0 atorones nuevos; empujones ≤ 20; toda rampa con al menos un tercio de completas sobre toques; las demás rampas con al menos la mitad de sus completas de la base. Se arregla la causa (geometría o curva), no el contador.

## Parte 2: alambres (nocturna y templo)

Como en el piano: un alambre visible por lado cuando sea posible (retornos que se unen y comparten el tramo final), nada cruzando el centro, bumpers y rampas visibles desde la cámara. Cada mesa con su revisión de cámara, como `revisar_vista_piano.py`.

## Lo que se deja a Claude

La causa y el arreglo de cada problema, dentro de las reglas de arriba. Si un arreglo exige mover una rampa de subida, se avisa a Aldo.

## Resultado de la parte 1 (6 de diciembre, noche)

Empujones en 150 bolas: nocturna 120 → 0, templo 103 → 1, espacio 48 → 0, Gemini 22 → 5, ciberciudad 19 → 0. Dos puntos no se arreglaron porque piden una decisión de Aldo: el lanzador de la nocturna (151/220, falta el spinner y el cañón) y la rampa del balcón de Gemini (0 completas, la boca está abajo junto al carril).

Decisiones de Aldo después: spinner implementado en las 6 mesas, elevador en la rampa del balcón de Gemini (26 completas de 85 toques en 400 bolas) y guarda larga en la nocturna que manda el tiro fuerte al carril de la paleta izquierda (152 s por bola en la simulación, antes 95 s). La sonda sin paletas de la nocturna sigue en 147/220; ya no aplica como criterio para esa mesa, porque el tiro fuerte termina en una paleta.

## Resultado de la parte 2 (alambres)

Nocturna: un alambre por lado (domo a la izquierda, pila derecha para todo lo que llega al colector), sin la diagonal ni el segundo alambre derecho. Templo: R1 baja por detrás del puente y el muro izquierdo, R2 por el muro derecho; bumpers Tiki y blancos del altar visibles al 100 %. Revisión de cámara en `Mapa3D/mapas/revisar_vista_mesa.py` (6/6 y 9/9) y prueba `prueba_alambres.mjs`.
