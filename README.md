# PinReddit

Juego diario de pinball para Reddit, hecho a partir de PinDungeon (repositorio aparte: AldoZM/PinDungeon).
Es la entrada para el hackathon **Reddit's Game of the Day 2026** (Devpost), que cierra el 8 de diciembre
de 2026 a las 6:00 pm, hora del Pacífico. La app se llama **`pindungeon-daily`** ("PinDungeon Daily").

## La idea: el cuarto del día

Cada día sale un solo cuarto de calabozo, el mismo para todos, armado con la semilla del día. El jugador
tiene 3 bolas para limpiarlo con la mejor puntuación, y el post del día lleva la tabla.

## Estado (2026-11-22)

La app corre en Reddit (subreddit de prueba r/pindungeon_daily_dev) con la mesa 3D de Gemini jugable en
pixel art con toon, marcador de matriz de puntos y 3 bolas; va a 120 fps en el celular. Falta el juego
diario (semilla, tabla, compartir, racha), el selector de bolas y una mesa propia. Todo el detalle, las
decisiones y los pendientes están en **`BITACORA.md`**.

## Carpetas

- `pindungeon-daily/`: la app de Devvit Web (three.js + planck.js). Es lo que se entrega.
- `Mapa3D/`: las mesas en Blender (generadores en Python de Gemini y AGY, `.blend`, `.glb`, `.fbx`) y
  `exportar_fisica.py`, que saca la física de la mesa del mismo generador. Su bitácora: `Mapa3D/BITACORA.md`.
- `prueba/`: la prueba técnica de la Mac (mesa genérica); código que se tira, se queda como referencia.

## Lo que pide el hackathon

- Corre dentro de un post de Reddit con Devvit Web.
- Se entrega: el link de la app en developers.reddit.com, el README de la app con cómo se juega (en inglés),
  un post con el juego en un subreddit de prueba (público y de menos de 200 miembros) y una descripción.
  Opcionales: un video de menos de 1 minuto y el repositorio público.
- Se califica con el mismo peso: experiencia agradable, acabado casi listo para publicar (y dentro de las
  reglas de Devvit), qué tan de Reddit y de comunidad es, y que dé contenido nuevo cada día.
- Todo el material tiene que ser propio: nada de mesas, nombres ni arte de otros juegos.
