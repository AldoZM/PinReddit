# Bitácora de la mascota (Rubi)

## 2026-11-23 (madrugada, Windows)

### 1. Rubi riendo: de imagen ampliada a pixel art real

- **Origen:** `Descargas/rubi-riendo-pixel-preview (1).png`, 896×1280, ahora en `Rubi/ilustraciones/rubi_riendo_preview_x8.png`.
- **Qué era:** pixel art ampliado 8 veces. Se midió la cuadrícula con los cambios de color entre columnas y filas: todos caen en múltiplos de 8, empezando en 0.
- **Cómo se pasó:** un pixel por cada bloque de 8×8. Los 17,920 bloques eran de un solo color, y al volver a ampliar el resultado 8 veces sale idéntico al original (diferencia máxima 0). Queda de **112×160 con 49 colores**.
- **Fondo transparente:** relleno desde los bordes sobre el blanco (mínimo del canal ≥ 245), así los blancos de adentro (ojos, dientes, brillos) se quedan.

### 2. La mano de enfrente: de amarillo a piel

- **Problema:** el puño que señala era amarillo y su sombra roja, no del color de piel del personaje.
- **Solo dentro de la mano** (filas 78 a 118, columnas 10 a 54 del sprite) para no tocar el broche, el arete, el collar, el cinturón ni la bolsa, que también son dorados.
- **Amarillos (907 pixeles):**
  - brillo `#FCD98C` → `#FFF8F3` (brillo de la cara);
  - base `#FBD045` → `#F9DED9` (piel de la cara);
  - sombra `#E0A60A` → `#EABEAC`, **tono nuevo**: primero se probó la sombra de la cara (`#D9A887`), pero como la mano tiene mucha sombra se veía anaranjada;
  - borde `#CC7D3C` → `#D9A887`.
- **Sombra roja (113 pixeles)**, en los pliegues entre los dedos (filas 94 a 108, columnas 35 a 45) y debajo del puño (filas 109 a 117, columnas 18 a 45):
  - rojos más oscuros (`#411016`, `#210C0E`) → `#905C3A`;
  - rojos medios (`#5E141E`, `#76151F`, `#771E2A`, `#712F2D`) → `#A98B61`;
  - rojos claros (`#9A162B`, `#9C1E30`, `#9D2A37`, `#B12043`, `#B23A3D`) → `#D9A887`.
  - Los cafés salen de la piel del propio personaje (la mano derecha y la cara usan esos tonos). La manga roja detrás del puño se quedó igual.
- **Resultado:** `Rubi/pixel/rubi_riendo_112x160.png`.

### 3. Rubi es la mascota y sale en la pantalla de inicio

- **Decisión de Aldo:** "ella es la mascota que vamos a usar".
- **Archivo en el juego:** `pindungeon-daily/public/assets/personajes/rubi_riendo.png` (copia de `Rubi/pixel/rubi_riendo_112x160.png`).
- **`splash.html`:** imagen arriba del título PinDungeon Daily.
- **`splash.css`:** clase `.mascot` con `image-rendering: pixelated` (sin difuminar) y alto `clamp(80px, calc(100vh - 250px), 320px)`, para que el título y los botones siempre quepan.
- **Probado** con `npx vite build` y capturas en Edge sin ventana a 400×320 (tarjeta baja del feed), 400×512 y 800×700. Con alto fijo (`min(320px, 42vh)`) la tarjeta de 320 cortaba la imagen y el botón; con el `clamp` ya cabe todo.
- **Falta:** verlo dentro de Reddit en el celular.

### 4. Carpeta de la mascota

- **`Rubi/ilustraciones/`:** las imágenes que bajó Aldo, con nombres claros (los originales siguen en Descargas):
  - `media-generation-...-rubi-busto-...webp` → `rubi_busto.webp`;
  - `media-generation-...-rubi-pixela-...webp` → `rubi_de_pie_bola_arriba.webp`;
  - `media-generation-...-rubi-sola-p-...webp` → `rubi_de_pie_bola_abajo.webp`;
  - `786d2d8b-...webp` → `rubi_pose_t_y_a.webp`;
  - `0b067458-...png` → `rubi_top_rojo_preview_x8.png`;
  - `rubi-riendo-pixel-preview (1).png` → `rubi_riendo_preview_x8.png`.
- **Cuáles son pixel art de verdad:** se buscó la cuadrícula en las 5 nuevas. Solo `rubi_top_rojo` la tiene (8 pixeles, 49 colores). Las 4 `.webp` tienen de 41,000 a 82,000 colores y ninguna cuadrícula clara: son ilustraciones con estilo de pixel y sirven solo de guía para redibujar.
- **`Rubi/pixel/rubi_top_rojo_90x160.png`:** reducida igual que la de riendo (sin pérdida, 90×160, 49 colores). Además del relleno desde el borde, se quitaron 101 pixeles de fondo blanco que quedaban encerrados entre el brazo izquierdo y la cintura (filas 97 a 118, columnas 25 a 33) y entre el brazo y la correa de la bolsa (filas 122 a 127, columnas 22 y 23). Los blancos del hombro y del cuello se dejaron porque parecen brillos de piel.
- **`README.md`:** quién es Rubi, qué hay en cada carpeta, la paleta de la piel y lo pendiente.

## 2026-11-25 (noche, Windows)

### 5. Carpeta en dos secciones y caras de gatos

- **Petición de Aldo:** pensar las variaciones de cara de Rubi; va a imitar las expresiones de unos memes de gatos. Separar la carpeta en una sección **Rubi** (el personaje y lo que tenemos) y otra de **Referencias** (los gatos), con todas las caras.
- **Acomodo nuevo:**
  - `referencias/` → `Rubi/ilustraciones/` y `pixel/` → `Rubi/pixel/` (con `git mv`; las rutas de arriba ya están corregidas);
  - `Referencias/caras_gatos/`: las 16 imágenes bajadas entre las 20:12 y las 20:16, numeradas en orden de descarga y con el nombre de la expresión. La lista y los nombres originales están en `README.md`. Los originales siguen en Descargas.
- **Cuidado en Windows:** `Referencias` y `referencias` son la misma carpeta para el sistema. Al crear `Referencias/` antes de mover las ilustraciones, la carpeta nueva se fue junto con ellas; se borró y se volvió a crear después de mover. No usar dos carpetas que solo cambien en mayúsculas.
- El juego no cambia: usa su copia en `pindungeon-daily/public/assets/personajes/`.

### 6. Personalidad de Rubi

- **Según Aldo:** es burlona. Se ríe del jugador cuando le va mal y se molesta cuando le va bien: frunce el ceño si la partida va bien. Quiere aparentar ser lista, pero es tonta.

### 7. Las 16 caras en pixel art

- **Primer intento descartado:** Claude dibujó caras propias tomando como guía los gatos. Aldo dijo que no le gustó el diseño. Las caras salen del diseño de Aldo, no se inventan.
- **Diseño de Aldo:** `Rubi/ilustraciones/rubi_expresiones_hoja.png`, con 16 paneles; cada cara va junto a su gato.
- **Conversión a pixel** (script en el área temporal, no en el repo):
  - **Recorte:** paneles de 320×320 cada 376 pixeles hacia abajo.
  - **Fondo:** se quita el crema y el punteado que tocan el borde, más el crema que queda encerrado.
  - **Paleta:** una sola para las 16 caras, sacada con k-means de 32 colores; quedan 30 en uso.
  - **Reducción a 1/4:** cada bloque de 4×4 queda como un pixel.
    - Es transparente si menos del 45% del bloque es figura.
    - Es contorno si el 30% o más del bloque es oscuro.
    - Si no, toma el color que más se repite en el bloque.
  - **Limpieza:** se quitan las orillas claras, los puntos sueltos y las manchas de menos de 25 pixeles.
  - **Resultado:** caras de 80×80.
- **Hoja para Aseprite:** `Rubi/pixel/rubi_caras_hoja_80x80.png` y `rubi_caras_paleta.gpl`.
- **Retoque a mano de Aldo en Aseprite:** 518 pixeles en total, sin colores nuevos.
  - **Cara 15 (curiosa):** ojo redondo y limpio (178 pixeles).
  - **Cara 16 (dulce):** estrellas doradas de 4 puntas en lugar de las chispas blancas, más ojos y sonrisa (109 pixeles).
  - **Caras 3 y 7:** contornos de boca, ojos y cejas sin escalones.
  - **Resto:** limpieza de manchas.
- **Separadas** en `Rubi/pixel/caras/rubi_cara_XX_nombre.png`. Al volver a unirlas sale la hoja idéntica.
- **Commit y push:** `edfa58e`.

### 8. Animación de la cara: parpadeo y boca

- **Petición de Aldo:** animar las expresiones cuadro por cuadro en pixel, como en PinDungeon, empezando por la boca. Pidió investigar en internet cómo se animan las bocas.
- **Investigación:** está en `GUIA_ANIMACION.md`, con las fuentes.
  - Lo más común en los juegos es la boca que aletea mientras sale el texto, con 3 bocas (cerrada, media, abierta).
  - Las 9 bocas de Preston Blair solo valen la pena con voz grabada.
  - El parpadeo dura 45, 90 y 45 ms, a intervalos al azar.
- **Primera muestra: cara 04 (neutral).** Está en `Rubi/animacion/rubi_04_neutral.aseprite`.
  - **Capas:** `cara` (el dibujo de Aldo, que no se toca), `ojos` y `boca`.
  - **Etiquetas:** `reposo`, `parpadeo` y `hablar`.
  - **Correcciones de Aldo:**
    - los ojos quedaron aprobados a la primera;
    - el labio de arriba no se mueve, solo baja la mandíbula;
    - en el sheet dejó la boca abierta en 3 filas, con la lengua pegada al labio de arriba (11 pixeles): "menos significa más".
  - Commit y push `6c16ffc`.
- **Las demás caras:**
  - primero se generaron también las bocas con esas reglas. Aldo decidió que **las bocas las anima él**, así que esos cuadros quedan con su cara y la capa `boca` vacía (salvo en la 04);
  - **parpadeo de 12 caras** hecho por script:
    - ojos normales (03, 05, 06, 07, 08, 09, 11 y 16): se borra el ojo y se dibuja el párpado encima;
    - ojos grandes (01, 02 y 15): párpado con curva suave y sin huecos, porque con el otro método quedaban puntos sueltos;
  - sin parpadeo: la 10 (lentes) y la 12 (ya ríe con los ojos cerrados). La 13 y la 14 no se animaron porque repiten la 01 y la 02.
- **Para editar:** `Rubi/animacion/rubi_caras_animacion_sheet.png`, de 640×1120. Hay una fila por cara y en cada fila van los 8 cuadros: reposo, parpadeo de 3 y hablar de 4. Además hay un `.aseprite` y un GIF de vista previa por cara.
- **Scripts:** `herramientas/animacion/` (`caras.py`, `ojos_grandes.py` y `export_all.py`). Se corre `python export_all.py` y se necesita Aseprite en `E:\SteamLibrary`. Los `.aseprite` y el sheet salen de ahí.
- **Sin commit todavía:** el parpadeo de las 13 caras, el sheet, los scripts y este registro.

## 2026-11-26 (Windows)

### 9. Parpadeo retocado por Aldo

- **La boca no se anima** (decisión de Aldo). Se quitaron la etiqueta `hablar` y los cuadros 5 a 8 de los 14 `.aseprite`. La boca de 3 filas de la 04 queda como referencia en `Rubi/animacion/rubi_04_neutral_sheet.png`.
- **Aldo retocó el parpadeo en Aseprite.** Se comparó capa por capa contra `herramientas/animacion/respaldo_antes_retoque/`; el detalle por cara y lo aprendido están en `GUIA_ANIMACION.md` (muestra 3).
- **Sin parpadeo:** la 02, la 10 y la 12 quedaron con un solo cuadro (`reposo`). A la 16 se le volvió a poner la etiqueta `reposo`, que se había perdido.
- **Sheet y GIF nuevos** con `herramientas/animacion/export_from_aseprite.py`, que solo lee los `.aseprite`:
  - el sheet mide 320×1120 (4 cuadros por fila);
  - cada cuadro se comprobó idéntico a las capas de Aldo.
- `export_all.py` quedó marcado como obsoleto.
- **Contorno del pelo limpio:** se quitaron 125 pixeles grises y crema sueltos en la línea negra del pelo de las 14 caras (detalle en `GUIA_ANIMACION.md`). Los PNG de `Rubi/pixel/caras/` todavía los tienen.
- **Para revisar con Aldo:**
  - en la 05, los cuadros 2 y 4 cambian 16 pixeles de una punta del pelo (arriba a la derecha, x 72 a 79, y 11 a 13) que no cambian en los cuadros 1 y 3, así que esa punta parpadea junto con los ojos;
  - las caras base de la 04, 06, 08, 09 y 16 (limpieza de pixeles sueltos) ya no son iguales a los PNG de `Rubi/pixel/caras/` ni a la hoja maestra.

## Pendiente

1. ~~**Revisar los retoques de Aldo al parpadeo.**~~ Hecho el 2026-11-26 (sección 9).
2. ~~**Bocas:** las anima Aldo.~~ Descartado el 2026-11-26.
3. Ver la pantalla de inicio en Reddit desde el celular.
4. Elegir el color de ojos (verde agua en las `.webp`, gris verdoso en `rubi_top_rojo`).
5. Decidir qué cara de `Rubi/pixel/caras/` va con cada momento del juego (por ejemplo: perder la bola, récord, inicio de partida) y meterlas al juego. Decidir qué hacer con la 13 y la 14 (repetidas).
6. Decidir si Rubi también sale al perder la bola o en el GAME OVER.
7. Revisar la punta del pelo de la 05 en los cuadros 2 y 4, y decidir si los PNG de `Rubi/pixel/caras/` se actualizan con la limpieza de las caras base (sección 9).
8. **Rubi en 3D:** leer `INVESTIGACION_LOW_POLY.md` y elegir la ruta; después se rehacen las tareas 2 a 5 de `PLAN_RUBI_3D.md`.
