# PinReddit

Juego diario de pinball para Reddit, hecho a partir de PinDungeon (repositorio aparte: AldoZM/PinDungeon).
Es la entrada para el hackathon **Reddit's Game of the Day 2026** (Devpost), que cierra el 8 de diciembre
de 2026 a las 6:00 pm, hora del Pacífico. La app se llama **`pindungeon-daily`** ("PinDungeon Daily").

## La idea: el cuarto del día

Cada día sale un solo cuarto de calabozo, el mismo para todos, armado con la semilla del día. El jugador
tiene 3 bolas para limpiarlo con la mejor puntuación, y el post del día lleva la tabla.

## Estado (2026-11-22)

La app corre en Reddit (subreddit de prueba r/pindungeon_daily_dev) con la mesa 3D de Gemini jugable en
pixel art con toon, marcador de matriz de puntos y 3 bolas; va a 120 fps en el celular. Desde la noche del
22, arriba del marcador hay un tablero ilustrado con animaciones por nivel, y **el mapa 05 "Metrópolis
Nocturna" de AGY** (`Mapa3D/mapas/`) es la mesa por defecto: física base, 3 rampas, desviador, portales del
hotel y del metro, vallas en los outlanes y luces; faltan 8 de sus 10 zonas interactivas. Hay un build para
itch.io (`npm run build:itch`) para que amigos prueben sin cuenta de Reddit. Falta el juego diario (semilla,
tabla, compartir, racha), el selector de bolas y una mesa propia libre de IP (la de Gemini y el mapa 05 copian
mesas comerciales). Todo el detalle, decisiones y pendientes están en **`BITACORA.md`**.

## Carpetas

- `pindungeon-daily/`: la app de Devvit Web (three.js + planck.js). Es lo que se entrega.
- `Mapa3D/`: las mesas en Blender (generadores en Python de Gemini y AGY, `.fbx`, `.blend`, `.glb`, `_fisica.json`),
  `exportar_fisica.py` y guías técnicas (`Mapa3D/BITACORA.md`, `Mapa3D/GUIA_PASOS_IMPLEMENTACION.md`,
  `Mapa3D/mapas/MAPA_05_NOCTURNA_MECANICAS.md`).
- `prueba/`: la prueba técnica de la Mac (mesa genérica); código que se tira, se queda como referencia.

## Lo que pide el hackathon

- Corre dentro de un post de Reddit con Devvit Web.
- Se entrega: el link de la app en developers.reddit.com, el README de la app con cómo se juega (en inglés),
  un post con el juego en un subreddit de prueba (público y de menos de 200 miembros) y una descripción.
  Opcionales: un video de menos de 1 minuto y el repositorio público.
- Se califica con el mismo peso: experiencia agradable, acabado casi listo para publicar (y dentro de las
  reglas de Devvit), qué tan de Reddit y de comunidad es, y que dé contenido nuevo cada día.
- Todo el material tiene que ser propio: nada de mesas, nombres ni arte de otros juegos.
