# Rubi, la mascota de PinDungeon Daily

Rubi es la mascota del juego (decisión de Aldo, 2026-11-23). Pelo rosa en picos, broche dorado con cerradura, aretes de aro, collar con llaves, top rojo con una llave, chamarra roja, short negro con llaves colgando, bolsita dorada en forma de cofre, medias de rayas azul con negro y botas negras con hebilla dorada.

## Carpetas

- `referencias/`: las imágenes de origen. No se editan.
- `pixel/`: los sprites de verdad (1 pixel = 1 pixel del dibujo, fondo transparente). De aquí se copian al juego.
- En el juego: `pindungeon-daily/public/assets/personajes/`.

## Referencias

- `rubi_riendo_preview_x8.png`: pixel art real ampliado 8 veces (896×1280). Origen de `pixel/rubi_riendo_112x160.png`.
- `rubi_top_rojo_preview_x8.png`: pixel art real ampliado 8 veces (720×1280), sin chamarra y con una bola en la mano. Origen de `pixel/rubi_top_rojo_90x160.png`.
- `rubi_busto.webp`: busto con sonrisa (1600×1600).
- `rubi_de_pie_bola_arriba.webp`: de cuerpo completo, mano en la cadera y la bola en alto (1600×1600).
- `rubi_de_pie_bola_abajo.webp`: de cuerpo completo, de frente, con la bola en la mano (1120×2240).
- `rubi_pose_t_y_a.webp`: hoja de modelo con pose en T y en A, chamarra roja (2240×1120).

Las 4 `.webp` tienen estilo de pixel pero **no tienen cuadrícula real** (miles de colores, bloques irregulares). Sirven para el diseño, no se pueden reducir sin perder detalle: si se quiere un sprite de ellas hay que redibujarlo en pixel.

## Sprites listos

- `pixel/rubi_riendo_112x160.png` (49 colores). Riendo y señalando. Es el que sale en el splash (`splash.html`).
  - La mano de enfrente era amarilla y su sombra roja; se pasó a la piel del personaje:
    - brillo `#FFF8F3`, base `#F9DED9`, sombra `#EABEAC` (tono nuevo), sombra fuerte `#D9A887`;
    - pliegues y contorno `#A98B61` y `#905C3A`.
- `pixel/rubi_top_rojo_90x160.png` (49 colores). De pie, sonriendo, con una bola en la mano derecha. Todavía no se usa.

## Pendiente

- Decidir qué poses faltan (por ejemplo: perder la bola, récord, pose de inicio) y redibujarlas en pixel con la misma paleta.
- Los ojos cambian de color entre referencias (verde agua en las `.webp`, gris verdoso en `rubi_top_rojo`); falta elegir uno.
