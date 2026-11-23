# Bitácora de la mascota (Rubi)

## 2026-11-23 (madrugada, Windows)

### 1. Rubi riendo: de imagen ampliada a pixel art real

- **Origen:** `Descargas/rubi-riendo-pixel-preview (1).png`, 896×1280, ahora en `referencias/rubi_riendo_preview_x8.png`.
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
- **Resultado:** `pixel/rubi_riendo_112x160.png`.

### 3. Rubi es la mascota y sale en la pantalla de inicio

- **Decisión de Aldo:** "ella es la mascota que vamos a usar".
- **Archivo en el juego:** `pindungeon-daily/public/assets/personajes/rubi_riendo.png` (copia de `pixel/rubi_riendo_112x160.png`).
- **`splash.html`:** imagen arriba del título PinDungeon Daily.
- **`splash.css`:** clase `.mascot` con `image-rendering: pixelated` (sin difuminar) y alto `clamp(80px, calc(100vh - 250px), 320px)`, para que el título y los botones siempre quepan.
- **Probado** con `npx vite build` y capturas en Edge sin ventana a 400×320 (tarjeta baja del feed), 400×512 y 800×700. Con alto fijo (`min(320px, 42vh)`) la tarjeta de 320 cortaba la imagen y el botón; con el `clamp` ya cabe todo.
- **Falta:** verlo dentro de Reddit en el celular.

### 4. Carpeta de la mascota

- **`referencias/`:** las imágenes que bajó Aldo, con nombres claros (los originales siguen en Descargas):
  - `media-generation-...-rubi-busto-...webp` → `rubi_busto.webp`;
  - `media-generation-...-rubi-pixela-...webp` → `rubi_de_pie_bola_arriba.webp`;
  - `media-generation-...-rubi-sola-p-...webp` → `rubi_de_pie_bola_abajo.webp`;
  - `786d2d8b-...webp` → `rubi_pose_t_y_a.webp`;
  - `0b067458-...png` → `rubi_top_rojo_preview_x8.png`;
  - `rubi-riendo-pixel-preview (1).png` → `rubi_riendo_preview_x8.png`.
- **Cuáles son pixel art de verdad:** se buscó la cuadrícula en las 5 nuevas. Solo `rubi_top_rojo` la tiene (8 pixeles, 49 colores). Las 4 `.webp` tienen de 41,000 a 82,000 colores y ninguna cuadrícula clara: son ilustraciones con estilo de pixel y sirven solo de guía para redibujar.
- **`pixel/rubi_top_rojo_90x160.png`:** reducida igual que la de riendo (sin pérdida, 90×160, 49 colores). Además del relleno desde el borde, se quitaron 101 pixeles de fondo blanco que quedaban encerrados entre el brazo izquierdo y la cintura (filas 97 a 118, columnas 25 a 33) y entre el brazo y la correa de la bolsa (filas 122 a 127, columnas 22 y 23). Los blancos del hombro y del cuello se dejaron porque parecen brillos de piel.
- **`README.md`:** quién es Rubi, qué hay en cada carpeta, la paleta de la piel y lo pendiente.

## Pendiente

1. Ver la pantalla de inicio en Reddit desde el celular.
2. Elegir el color de ojos (verde agua en las `.webp`, gris verdoso en `rubi_top_rojo`).
3. Decidir las poses que faltan (por ejemplo: perder la bola, récord, inicio de partida) y redibujarlas en pixel con la misma paleta, usando las `.webp` como guía.
4. Decidir si Rubi también sale al perder la bola o en el GAME OVER.
