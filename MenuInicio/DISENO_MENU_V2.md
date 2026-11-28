# Menú v2 de PinDungeon Daily

Fecha: 2026-11-27. Sigue a `DISENO_MENU.md` (menú v1, ya en el juego).

**Estado (2026-11-27):** implementado en `prueba-tecnica`, sin commit. Falta probar SHARE dentro de Reddit (`npm run dev`).

## Lo que pidió Aldo

- Las bolas del menú deben ser las mismas que en el juego.
- Botón RANDOM al escoger bola: opción A, elige una bola al azar y la deja como tu bola.
- En RECORD, un botón para publicar la mejor puntuación en el subreddit del juego.
- Fuente más arcade, como la de PinDungeon.
- Agregar las bolas que tienen física de líquido adentro.

## Por qué

El menú tiene que verse como parte del juego: misma letra que PinDungeon y las mismas bolas, que en el menú también se mueven, brillan y llevan líquido. Publicar la puntuación lleva gente al post del día, que es de lo que vive un juego de Reddit.

## Enfoques considerados (líquido en la mesa 3D)

- **A. Esfera interior cortada por un plano** (elegido por Aldo). Una esfera con el color del líquido dentro del vidrio, recortada por un plano de corte de three.js; un disco tapa la superficie. La física de PinDungeon (`liquid.lua`) mueve el plano. Recibe la luz toon y la sombra de la mesa. Pierde las ondas: la ola es un balanceo del plano.
- **B. Líquido calculado en el shader de la bola.** Más fiel (ondas de verdad), bastante más trabajo y difícil de depurar.
- **C. Sprite plano como en PinDungeon.** Idéntico a PinDungeon, pero plano junto a las otras 44 bolas en 3D.

## Diseño

- **Bolas iguales al juego (menú e intro).** El menú dibuja los cuadros de animación de las 9 bolas animadas, la luz propia de las 15 que brillan y el líquido de las 6 de vidrio (poción, gelatina, limo, fantasma, nigromante, santuario). El líquido del menú es el de PinDungeon en 2D: se agita con la caída.
- **Datos del líquido.** `convertir_bolas.py` agrega `liquido` (llenado, 4 colores, cosas que flotan) a `bolas.json` y deja el vidrio semitransparente en la textura (alfa 96). El resto de las texturas no cambia.
- **Física del líquido.** Un módulo puro `liquid.ts`, traducción de `liquid.lua`: resorte que inclina la superficie, olas, burbujas y cosas que flotan. Lo usan el menú y el juego.
- **Líquido en la mesa 3D.** Enfoque A. Burbujas como bolitas que suben y cosas flotando como sprites en pixel.
- **RANDOM.** Botón entre BACK y SELECT en BALLS: elige al azar una bola distinta de la tuya, el carrusel la muestra con la caída y queda guardada como tu bola.
- **Fuente arcade.** Las tiras de PinDungeon (`fuente_arcade.png`, `fuente_titulo.png`, `fuente_glifos.txt`, 102 glifos de 15 px de alto). Dorada para el logo y los títulos, gris (teñible) para el resto. Si no carga, se usa la letra 5×7 de antes. El marcador de puntos ámbar del juego no cambia.
- **Publicar la puntuación.** Reddit exige que una puntuación compartida sea un comentario con la cuenta del jugador, en respuesta a un comentario fijado, y solo con un botón explícito y una confirmación.
  - Al crear el post, la app deja un comentario fijado. En posts viejos sin él, se crea la primera vez que alguien publica.
  - RECORD muestra SHARE MY BEST si hay récord y estás dentro de Reddit. Lleva a una pantalla que enseña el comentario exacto, dice que sale con tu usuario y pide POST AS ME o CANCEL.
  - El servidor valida la puntuación, no deja publicar una igual o menor a la que ya publicaste en ese post y responde como el usuario (`runAs: 'USER'`).
  - Textos en inglés, como el resto del juego.

## Metas, no metas y antimetas

- Meta: que se vea y se sienta como PinDungeon, y que publicar sea claro y de un solo toque más la confirmación.
- No metas: tabla de posiciones en Redis, verificar la puntuación en el servidor (sigue saliendo del navegador), traducir los nombres de las bolas.
- Antimetas: publicar sin confirmación o con la cuenta de la app; que publicar sea condición para jugar; que el menú se quede sin letra o sin bola si algo no carga.

## Restricciones

- Devvit Web 0.15.4, three 0.187. Permisos nuevos en `devvit.json`: `reddit.asUser: ["SUBMIT_COMMENT"]` y Redis.
- Código en inglés con comentarios `//` breves; sin casts de tipos (AGENTS.md); `navigateTo` en vez de `window.location`.
- Sin commits hasta que Aldo los apruebe; nunca firma de IA.
- Publicar solo se puede probar dentro de Reddit (`npm run dev`, con la sesión de Aldo).

## Lo que queda a quien construye

Tamaños exactos de la letra por pantalla, la posición de las burbujas y de las cosas que flotan en 3D, y los colores de los estados de "publicando".

## Cambios al construir

- **Vidrio en 3D:** en la mesa, el vidrio casi blanco encima del líquido quedaba gris con la paleta de 32 colores. La textura descarta el vidrio y una capa delgada del color del líquido lo sustituye.
- **Burbujas y cosas que flotan en 3D:** van sobre la superficie del líquido. Dentro de la esfera no se veían desde la cámara.
- **Caída del menú:** el líquido siente la aceleración escalada al tamaño de la bola y con tope. Con la caída tal cual se volteaba de cabeza.
- **Permiso de Reddit:** `scope: "user"` (el esquema de Devvit 0.15.4 dice que `asUser` todavía no se usa) y se deja también `asUser: ["SUBMIT_COMMENT"]`.
- **Doble toque:** además del botón bloqueado, el servidor toma un candado en Redis por usuario mientras publica.
