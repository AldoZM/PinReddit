# Sonidos de los botones (diseño corto)

Aprobado por Aldo el 2026-12-06 ("Me parece bien").

## Para qué
Hoy ningún botón suena: ni el menú del post ni los dos botones de dentro del juego. Con sonido, el menú se siente parte de la máquina.

## Qué se hace
- Cuatro sonidos de la receta 12 de `docs/GUIA_SFX_PINBALL_FL_STUDIO.md`, hechos en FL con plugins con licencia (3x Osc, Fruity DX10, Fruit Kick), sin Sytrus:
  - `ui_move`: clic corto (flechas de mesa, carrusel de bolas, RANDOM).
  - `ui_confirm`: clic + salto C5 → F5 (PLAY, DAILY, GO, BALLS, RECORD, SHARE, POST, prender la música).
  - `ui_back`: salto F5 → C5 más suave (BACK, CANCEL, salir del juego, apagar la música).
  - `ui_ball_select`: golpe metálico de bola (SELECT).
- Suaves: nivel 1 o 2 de la tabla 8.1 de la guía.
- Suenan con clic o teclado, nunca al pasar el mouse.

## Enfoques
- **Elegido: FL, reutilizando los canales ya afinados de `mecanica.flp`.** Un script copia el proyecto, deja solo las notas del sonido nuevo en un patrón, lo renderiza con FL por línea de comandos y pasa el resultado por `process_render.py`. Mismo timbre que los demás efectos y se puede retocar en FL.
- Descartado: sintetizarlos en Web Audio (sonarían distinto al resto y no se ajustan en FL).

## Decisiones mías (Claude)
- Proyecto `menu` en `sounds.py` (el proyecto `interfaz` tiene `combo_pop`, que no tiene canales afinados todavía).
- El menú del post carga solo los sonidos `ui_*`, no todos los efectos.
- Dentro del juego se reutiliza el reproductor de efectos del juego (se expone como `window.__sfx`).
