# Menú de inicio de PinDungeon Daily

Fecha: 2026-11-26. Basado en la maqueta "opción A sin Rubi" (estilo Balatro) que Aldo aprobó.

## Lo que pidió Aldo

- Portada como la opción A, sin Rubi.
- La "O" de PINDUNGEON es una bola del juego al azar. Se queda fija mientras estás en el menú y cambia al abrir el juego, al recargar, al cambiar de menú o al volver de una partida.
- Al iniciar, la bola cae desde arriba, se acomoda y empieza a rodar.
- Transiciones para llegar al juego y para ir a los demás menús.

## Cómo quedó

- **Tarjeta del feed** (`splash.html`, `splash.ts`, `splash.css`): un solo canvas en pixel art, sin three.js. Mide como mínimo 400×320 px lógicos y crece hacia el lado que sobra (tarjeta alta en el celular, ancha en la computadora).
- **Portada:** muro del calabozo, antorchas, logo dorado que flota, "DAILY", la bola que tienes elegida ("YOUR BALL: ..."), "TAP PLAY" que parpadea y los botones BALLS, PLAY y RECORD. Arriba van tu nombre de Reddit y tu récord, si ya tienes uno.
- **BALLS:** carrusel con las 50 bolas. Tiene flechas, se puede deslizar con el dedo y en la computadora usar las flechas, Enter y Escape. SELECT guarda la bola en `pdd_bola`, la misma clave que ya leía el juego, y el botón cambia a CHOSEN.
- **RECORD:** récord, última partida y partidas jugadas. Sin partidas dice "NO GAMES YET".
- **Transición:** diamantes en pixel que cubren la pantalla desde el botón que tocaste, cambian de pantalla y se abren desde el mismo punto.
- **PLAY:** abre el juego (`requestExpandedMode`) en el mismo toque, porque Reddit solo lo acepta así, y la tarjeta se cubre. Al volver (evento `focus`), la tarjeta se abre con otra bola y la caída otra vez.
- **Entrada al juego** (`gameShell.ts`): mientras carga la mesa se ve el muro con tu bola cayendo y "LOADING". Cuando la mesa está lista, los diamantes la destapan desde la bola. La entrada dura al menos 1.3 s.
- **MENU dentro del juego:** solo dentro de Reddit. Aparece cuando la bola está en el lanzador o terminó la partida; cubre la mesa y regresa a la tarjeta (`exitExpandedMode`).
- **Récord:** al terminar la partida, el juego guarda `pdd_best`, `pdd_last` y `pdd_games` en el navegador.

## Decisiones que tomé yo (para revisar)

- Quité el botón "Old test table" de la tarjeta. La entrada `classic` sigue en `devvit.json`.
- Quité "DAY" y "STREAK" de la maqueta porque todavía no existen. En su lugar puse tu nombre y tu bola.
- El récord se guarda solo en el navegador. Si cambias de celular, no te sigue. Pasarlo a Redis (`best:<usuario>`) queda pendiente, como dice el diseño de Rubi 3D.
- Los nombres de las bolas salen en español, de `bolas.json`, como ya los mostraba el juego con la tecla B. Falta traducirlos al inglés.

## Pruebas

- `npm run test:unit`: 27 pruebas (`src/client/menu/*.test.ts`) de la caída, el sorteo de la bola, la transición, el récord y el sombreado de la bola.
- Parámetros para capturas: `?ball=<id>` fija la bola, `?screen=balls|record` abre esa pantalla y `?at=<s>` congela el tiempo.

## Siguiente: menú v2

Aldo pidió RANDOM, publicar la mejor puntuación, la fuente arcade de PinDungeon y las bolas con líquido. Diseño en `DISENO_MENU_V2.md` y plan en `PLAN_MENU_V2.md`; todavía sin empezar.
