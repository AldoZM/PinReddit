# Rubi, la mascota de PinDungeon Daily

Rubi es la mascota del juego (decisión de Aldo, 2026-11-23). Pelo rosa en picos, broche dorado con cerradura, aretes de aro, collar con llaves, top rojo con una llave, chamarra roja, short negro con llaves colgando, bolsita dorada en forma de cofre, medias de rayas azul con negro y botas negras con hebilla dorada.

## Carpetas

- `Rubi/`: el personaje y todo lo que ya tenemos de ella.
  - `Rubi/ilustraciones/`: las imágenes de origen de Rubi. No se editan.
  - `Rubi/pixel/`: los sprites de verdad (1 pixel = 1 pixel del dibujo, fondo transparente). De aquí se copian al juego.
  - `Rubi/animacion/`: un `.aseprite` por cara con las capas `cara`, `ojos` y `boca` y las etiquetas `reposo`, `parpadeo` y `hablar`, más un GIF de vista previa. Cómo se hace: `GUIA_ANIMACION.md`.
- `Referencias/`: material de otros que sirve de guía, no es arte del juego.
  - `Referencias/caras_gatos/`: memes de gatos cuyas expresiones va a imitar Rubi (variaciones de cara).
- En el juego: `pindungeon-daily/public/assets/personajes/`.

## Rubi

### Ilustraciones (`Rubi/ilustraciones/`)

- `rubi_riendo_preview_x8.png`: pixel art real ampliado 8 veces (896×1280). Origen de `pixel/rubi_riendo_112x160.png`.
- `rubi_top_rojo_preview_x8.png`: pixel art real ampliado 8 veces (720×1280), sin chamarra y con una bola en la mano. Origen de `pixel/rubi_top_rojo_90x160.png`.
- `rubi_busto.webp`: busto con sonrisa (1600×1600).
- `rubi_de_pie_bola_arriba.webp`: de cuerpo completo, mano en la cadera y la bola en alto (1600×1600).
- `rubi_de_pie_bola_abajo.webp`: de cuerpo completo, de frente, con la bola en la mano (1120×2240).
- `rubi_pose_t_y_a.webp`: hoja de modelo con pose en T y en A, chamarra roja (2240×1120).
- `rubi_expresiones_hoja.png`: diseño de Aldo de las 16 expresiones de Rubi, cada una junto a su gato de referencia (720×6186, ilustración sin cuadrícula). Es la guía de las caras.

Las 4 `.webp` tienen estilo de pixel pero **no tienen cuadrícula real** (miles de colores, bloques irregulares). Sirven para el diseño, no se pueden reducir sin perder detalle: si se quiere un sprite de ellas hay que redibujarlo en pixel.

### Sprites listos (`Rubi/pixel/`)

- `rubi_riendo_112x160.png` (49 colores). Riendo y señalando. Es el que sale en el splash (`splash.html`).
  - La mano de enfrente era amarilla y su sombra roja; se pasó a la piel del personaje:
    - brillo `#FFF8F3`, base `#F9DED9`, sombra `#EABEAC` (tono nuevo), sombra fuerte `#D9A887`;
    - pliegues y contorno `#A98B61` y `#905C3A`.
- `rubi_top_rojo_90x160.png` (49 colores). De pie, sonriendo, con una bola en la mano derecha. Todavía no se usa.
- `rubi_caras_hoja_80x80.png`: las 16 expresiones en una sola hoja para editar en Aseprite. Es de 320×320, en cuadrícula de 4×4 con celdas de 80×80 sin separación. PNG indexado con 30 colores; el índice 0 es transparente. El orden es el de `rubi_expresiones_hoja.png`. **Es el archivo maestro de las caras:** se edita aquí y luego se vuelve a separar.
- `rubi_caras_paleta.gpl`: la paleta de las caras (30 colores) para cargarla en Aseprite o en GIMP.
- `caras/`: las 16 caras separadas de la hoja (80×80, indexadas):
  - 01 sorprendida, 02 boba, 03 burlona (antes de molestarte), 04 neutral;
  - 05 mirada fija, 06 sospechosa, 07 molesta, 08 desinteresada;
  - 09 presumida, 10 cool, 11 sospechosa de lado, 12 riendo;
  - 13 sorprendida 2, 14 boba 2, 15 curiosa, 16 dulce.
  - La 13 y la 14 son casi iguales a la 1 y la 2.

### Aseprite

- Está instalado por Steam en `E:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe` (v1.3.18).
- Se abre la hoja PNG directamente; al ser indexada, la paleta se carga sola. Con Ctrl+S se guarda sobre el mismo PNG.

## Referencias: caras de gatos (`Referencias/caras_gatos/`)

17 imágenes que bajó Aldo el 2026-11-25. Rubi va a imitar sus expresiones. El número sigue el orden de descarga; entre paréntesis, el nombre original en Descargas.

1. `01_curioso_asomado.png`: gato naranja pegado a la cámara, de perfil, asomándose (`cat-meme-cat.png`).
2. `02_sonrisa_educada.jpg`: sonrisa cerrada y forzada, ojos muy abiertos (`dataset-card.jpg`).
3. `03_pasmado_colmillo.jpg`: visto desde abajo, ojos grandes, boca entreabierta con un colmillo (`3f78d295d8fcaef7e2da2874529ab42f.jpg`).
4. `04_ojos_llorosos.jpg`: ojos grandes y brillosos, boca cerrada, a punto de llorar (`3003ee4fc9a10f8198152957ccfac5a0.jpg`).
5. `05_feliz_ojos_cerrados.jpg`: ojos cerrados, sonrisa con la lengua de fuera (`images.jpg`).
6. `06_desconfiado_un_ojo.jpg`: un ojo entrecerrado, cabeza ladeada, desconfiado (`funny-cat-memes-go-hard-cover_675.jpg`).
7. `07_lentes_de_sol.jpg`: con lentes oscuros, bajándolos con la pata, de "cool" (`images (1).jpg`).
8. `08_presumida.jpg`: párpados a la mitad y media sonrisa, "I'm beautiful" (`funny-memes-modern-culture-5-6a980eaaeb092__700.jpg`).
9. `09_serio_parpados_caidos.jpg`: serio, párpados caídos, nariz arriba, "You need only" (`images (2).jpg`).
10. `10_molesto_de_reojo.jpg`: molesto, mirando de reojo, "when someone tries to be funny while I'm hungry" (`someone-tries-be-funny-while-hungry.jpg`).
11. `11_juzgando_de_lado.jpg`: cabeza de lado, mirada de reojo juzgando (`images (3).jpg`).
12. `12_triste_ojos_grandes.jpg`: de frente, ojos enormes y orejas dobladas, triste (`cf133d7750155e0bbfb94d41b2ec5bf4.jpg`).
13. `13_neutral_sin_expresion.png`: cara plana, sin emoción, con el emoji 😐 (`descarga.png`).
14. `14_sonrisa_traviesa.webp`: ojos entrecerrados y sonrisa malvada, "Face I make before annoying you" (`14184250b2ae642f0b34d653eee0c91a.webp`).
15. `15_emocionado_lengua_fuera.jpg`: ojos grandes, boca abierta con la lengua de fuera, emocionado (`0a96174c130fe027998f427f8df0f799.jpg`).
16. `16_impactado.jpg`: impactado, ojos redondos y boca abierta (`a3782302b745e3a9096a3d84cf6d14d7.jpg`).
17. `17_rollo_stickers.jpg`: rollo de stickers con unas 17 caras de gatos más (con lágrima, sudor, lentes, cejas pintadas) (`61YrzR6VTdL.jpg`, bajada a las 20:26).

Son memes de internet: sirven solo de guía para dibujar la expresión. No se usan en el juego ni se entregan.

## Pendiente

- Decidir qué momento del juego usa cada cara (por ejemplo: perder la bola, récord, inicio de partida) y meterlas al juego.
- Decidir qué hacer con la 13 y la 14 (repetidas).
- Los ojos cambian de color entre referencias (verde agua en las `.webp`, gris verdoso en `rubi_top_rojo`); falta elegir uno.
