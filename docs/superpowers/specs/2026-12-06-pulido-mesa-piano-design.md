# Pulido de la mesa GRAND PIANO (v1 sinfónico)

Fecha: 2026-12-06. Rama: `feat/pulido-efectos`. Entrega del hackathon: 2026-12-08.

## Intención

La mesa del piano es la más cargada de las seis: a 288×512 los alambres se ven como una maraña, el Gran Piano no se reconoce y dos de los tres bumpers quedan tapados. Aldo quiere pulirla antes de hacerle la música. El objetivo es que se **lea** tan bien como NEON CITY o SPACE STATION sin cambiar el acomodo ni cómo se juega.

- **Meta:** que en la vista del juego (celular y computadora) cada riel, rampa y bumper se distinga y se entienda por dónde va la bola.
- **No meta:** piezas nuevas (toboganes, palco, Casa Violín de la v4), mecánicas nuevas o cambios en las reglas de puntos y sonido.
- **Anti-meta:** que el pulido empeore el juego: atorones, rampas que dejan de entrar o un lanzador que falla más.

## Enfoques considerados

- **Pulir la v1 (elegido por Aldo):** se conserva el acomodo y la física de las 4 rampas; solo se mueven los alambres, los bumpers y la decoración. Cabe en el tiempo que queda.
- **Llevar la v4 al juego:** separa los rieles, pero agrega 3 toboganes, el palco y la Casa Violín, con mecánicas nuevas que programar y probar. No alcanza antes del 8 de diciembre.
- **Solo cambiar colores:** barato, pero no resuelve la maraña ni los bumpers tapados.

## Qué cambia (puntos 1 a 8 de la revisión)

Todo se hace en `Mapa3D/mapas/generar_mapa_06_piano.py`. Lo implementa AGY; Claude lo integra y lo verifica.

1. **Riel cruzado (`R2_CrossSymphonyWireform`).** Deja de cruzar el tablero en diagonal. Sale de la tapa del piano (282, 104) por arriba, siguiendo el arco superior a una altura de Z ≥ 74 (por encima del puente del órgano, de la rampa R3 y del domo del balcón), y baja por la pared izquierda **uniéndose al alambre de R1** (`R1_LeftStaffWireform`) en (36, 184) o más abajo. Desde la unión, los dos rieles comparten el mismo trazo hasta el carril izquierdo: la curva de R2 se registra completa en el JSON, pero el tramo compartido se dibuja **una sola vez**.
2. **Gran Piano.** La tapa (`GrandPiano_Lid_Panel` y `GrandPiano_Lid_GoldTrim`) cubre solo la parte trasera curva (como mucho el 40 % del cuerpo, del lado de `y` pequeño), en un color claro que se lea sobre el fondo oscuro (caoba o latón, con el borde dorado). Desde la cámara del juego tienen que verse el arpa dorada, las 8 cuerdas y las teclas blancas del frente. La tapa sigue por encima de la rampa R2 donde se cruzan (Z ≥ 62) y conserva sus nombres, porque `interaccionPiano.js` la anima.
3. **Bumpers.** Los tres (`Bumper_Treble`, `Bumper_Alto` y `Bumper_Bass`) se mueven a la zona abierta de arriba al centro e izquierda, que queda libre al quitar el riel cruzado. Las reglas son las siguientes:
   - mantienen un triángulo con **≥ 68 px** entre centros;
   - en la vista del juego **ninguna rampa ni alambre** tapa sus tapas;
   - siguen recibiendo la bola desde los carriles DO-MI-SOL.
4. **Costado derecho.** Hoy corren tres alambres juntos (R3, R4 y el adorno de R5). R3 y el retorno del VUK (R5) se **unen al alambre de R4** en el colector derecho (`RightSymphony_Manifold`, en 336, 152) y desde ahí comparten su trazo hasta el carril derecho. Queda un solo alambre visible por ese lado. Se quita el adorno `R5_RightSubStackVisual`. Las curvas `R3_OrganLoftToRightWire` y `R5_ResonanceVUK_ToRightInlane` siguen en el JSON con sus nombres.
5. **Costado izquierdo.** Con el punto 1 queda un solo alambre visible (R1 con R2 unidos).
6. **Luces de abajo.** Se quitan las dos columnas `SideBonus_L` y `SideBonus_R`. Se quedan el arco de 8 notas (`OctaveArc_Note_*`, que el juego anima) y los rombos 2X–5X del centro.
7. **Triángulo beige.** Es `ShotArrow_RightBank`, la flecha que apunta al banco de pedales. Queda como espejo exacto de `ShotArrow_LeftBank` (mismo tamaño y forma) y en `glow_pink`, el color de las luces de ese banco.
8. **Rampas.** Cada rampa tiene un color propio y sus flechas (`Trail_R1..R4`) van del mismo color:
   - R1: cian, sobre la rampa azul;
   - R2: rojo, sobre la rampa carmesí;
   - R3: rosa, sobre la rampa morada, que hoy se ve gris (aclararla si hace falta);
   - R4: dorado.

   R4, la rampa-teclado, es la rampa principal **por contraste, no por tamaño**: las teclas en marfil brillante, las paredes doradas y un arco de entrada con focos. No se ensancha, porque en el juego las paredes de las rampas son fijas (`MEDIO_ANCHO = 13` en `mesaPiano.js`) y no siguen el ancho del modelo.

## Lo que no se toca

- Las curvas de las 4 rampas de subida (`R1_TrebleSpiralRamp`, `R2_GrandHarpCenterRamp`, `R3_OrganLoftArchRamp` y `R4_KeyboardFlankRamp`), las paredes, la parte de abajo, el órgano, el arpa central y el delantal.
- Los nombres de las mallas que anima `interaccionPiano.js`: `R4_KeyboardFlankRamp_WhiteKey_0..12`, `CenterArt_InlaidKeys_W*`/`B*`, `GrandPiano_Lid_*`, `OrganLoft_Lamp_*_Dome`, `OctaveArc_Note_*_Glow`, `TrebleDome_BaseRing` y `ResonanceScoop_GlowRing`.
- Los nombres de curvas y zonas que lee `mesaPiano.js`, y las zonas interactivas de `main()`.

## Cómo se verifica

**Base de hoy:**
- `sim_gemini.mjs 150 piano`: 148 de 148 llegadas, 0 atorones; r1 149, r2 75, r3 99, r4 197 y vuk 67.
- `sonda_lanzador.mjs piano`: 217 de 220.

**Para aceptar:**
- 0 atorones.
- Lanzador ≥ 215 de 220.
- Cada rampa y el VUK con al menos la mitad de sus entradas de la base.
- Los bumpers con golpes.
- `npm test`, `npm run test:fisica` y `npm run build` en verde.
- Capturas de celular y de computadora sin errores de página, revisadas contra los puntos 1 a 8.
- Miniatura `public/assets/mesas/piano.png` regenerada.
- Aldo aprueba las capturas antes del commit.

## Decisiones de Claude (para revisar)

- La ruta de R2 por arriba y su unión con R1, y la unión de R3 y R5 con R4 en el colector: en los pinballs reales los retornos se juntan así.
- La rampa principal se distingue por contraste y no por tamaño.
- La flecha del punto 7 se conserva como espejo de la izquierda en lugar de quitarla.
