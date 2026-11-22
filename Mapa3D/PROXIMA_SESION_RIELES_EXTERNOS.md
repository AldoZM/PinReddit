# Plan de Referencia: Rieles Exteriores y Despeje del Centro

**Proyecto:** PinReddit (`Mapa3D`)  
**Fecha de registro:** 21 de noviembre de 2026  
**Última actualización:** 22 de noviembre de 2026  
**Estado:** Parcialmente sustituido por los nuevos mapas originales en `Mapa3D/mapas/` (ya nacieron con centro despejado y rieles perimetrales); se conserva este plan para evolucionar `v3` o explorar voladizos exteriores en mapas futuros.

> **Nota de integración con `fondo_arcade.glb` (22 nov 2026):**
> En la Sesión 2 se construyó la sala arcade 3D alrededor del gabinete estándar (`X: -1.03..+1.12 m`) con máquinas vecinas en `X ≈ -1.60 m` (pinball izquierdo) y `X ≈ +1.80 m` (gabinete CRT derecho). Si en el futuro se agregan rieles en voladizo fuera del gabinete (`x < -10` o `x > 425`), conviene limitar el saliente a `~40 px` (`0.20 m`) o abrir un poco la separación de las máquinas vecinas en `generar_fondo_arcade.py`.

**Objetivo principal:** Evitar que el centro de la mesa se vea sobrecargado/amontonado sacando el recorrido de los rieles (*wireforms* / *habitrails*) y parte de los segundos niveles **por fuera del perímetro del tablero** (en voladizo / arquitectura externa), aprovechando que es un entorno 3D digital.

---

## 1. Diagnóstico de la versión actual (`PinReddit_Mapa3D_v3.fbx`)

- La propuesta actual ya cuenta con 2 segundos niveles (Balcón Norte y Cámara de la Cripta) y 5 rieles 3D.
- **Oportunidad de mejora detectada por Aldo:** Al concentrar la Cámara de la Cripta (`x: 238–318, y: 354–422`) y el *Habitrail* Cruzado (`R3`) por encima de la zona central, el centro del tablero (donde están los cofres, la brújula y las líneas de tiro limpias desde los flippers) se percibe visualmente denso/amontonado.

---

## 2. Propuesta Arquitectónica: Rieles y Balcones por Fuera del Mapa

En un pinball 3D de fantasía/mazmorra no estamos limitados por una caja rectangular cerrada de madera como en una máquina física. Podemos abrir **portales/arcos en las paredes laterales del gabinete** (`x = 20` a la izquierda y `x = 398` a la derecha) para que los rieles salgan al exterior, recorran los flancos en voladizo y reingresen suavemente a la mesa.

### Cambios concretos propuestos

1. **Riel Exterior Izquierdo (Voladizo Oeste, `x < 0`):**
   - La **Rampa Izquierda** o el **Retorno hacia el Inlane Izquierdo** puede salir por un arco gótico abierto en la pared oeste (`x ≈ 20`), curvarse **por fuera del gabinete** (`x = -25` a `-65`) rodeando el flanco izquierdo sostenido por ménsulas/columnas exteriores, y volver a entrar a la mesa a la altura del *inlane* izquierdo (`y ≈ 610–635`).
   - **Beneficio:** Despeja por completo la zona izquierda del tablero (banco de misión, hazards izquierdos y medallas) y crea una silueta 3D espectacular vista en perspectiva.

2. **Cámara Elevada de la Cripta / Multiball Lock en Torre Lateral Externa (Flanco Este, `x > 420`):**
   - Mover la **Cámara Elevada de la Cripta (Nivel 2B)** fuera del centro del tablero hacia una **torre/balcón lateral exterior** a la derecha del carril de lanzamiento (`x = 435..510, y = 260..390`), o bien elevada sobre el muro trasero-derecho.
   - El tiro entra por una rampa limpia en el interior, atraviesa un portal en la pared derecha por encima del carril de lanzamiento (`Z > 45`), llega a la torre exterior con la jaula de *Multiball Lock* y regresa mediante un *wireform* exterior largo por el costado derecho (`x ≈ 445`) que vuelve a entrar hacia el *inlane* derecho (`y ≈ 615`).

3. **Centro del Tablero 100% Respirable y Legible:**
   - Eliminar el cruce del *habitrail* `R3` sobre la brújula central y el *SkyBridge* `R5` sobre el bumper derecho (o reubicar el *SkyBridge* por detrás del arco superior / fuera del muro trasero `y < -20` rodeando las almenas del castillo!).
   - Resultado: desde la vista del jugador se ven limpiamente los **3 bumpers**, los **3 cofres verticales**, la **brújula central**, las **medallas**, los **hazards** y todas las líneas de tiro de los flippers sin obstáculos visuales encima.

4. **Puente Aéreo Trasero (Exterior Norte, `y < -25`):**
   - Opción adicional: sacar el recorrido del **Balcón Elevado** parcialmente en voladizo detrás de las almenas del castillo (`y = -35` a `+120`), formando una pasarela de castillo exterior iluminada con antorchas.

---

## 3. Reglas de Composición para la Siguiente Iteración

- **Regla de visibilidad del jugador:** Ningún riel ni plataforma debe tapar la vista directa desde los flippers hacia los bumpers, cofres o dianas principales.
- **Claridad de lectura 3D:** Usar portales iluminados en los muros laterales para marcar exactamente dónde la bola *sale* al exterior y dónde *reingresa* a la mesa.
- **Soporte arquitectónico coherente:** Los rieles exteriores deben apoyarse en ménsulas de hierro forjado, contrafuertes de piedra o torres laterales anexas al gabinete (nada "flotando" sin soporte).
- **Escala pensada para cámara de juego:** Verificar desde cámara de jugador (3/4 frontal) que el encuadre muestre ambos flancos exteriores sin alejar demasiado los flippers.

---

## 4. Checklist Rápido para Arrancar la Siguiente Sesión

- [ ] Definir si los rieles exteriores van en **ambos lados** (Oeste + Este) o también rodeando el **fondo Norte** (almenas).
- [ ] Reubicar `CryptMezz` (Nivel 2B) fuera del centro hacia una torre lateral o voladizo exterior.
- [ ] Abrir portales en `Wall_Left_Main`, `Wall_Right_Outer` y `Cabinet_LeftSide / RightSide` para el paso limpio de los rieles.
- [ ] Reemplazar el cruce central (`R3_CrossTable_ToLeftInlane`) por un recorrido perimetral exterior elegante.
- [ ] Regenerar `PinReddit_Mapa3D_v4.fbx` (o actualizar `v3`), verificar en renders multi-ángulo (sobre todo vista jugador y vista superior) y abrir en Blender.
