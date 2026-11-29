// Power LEDs on the cabinet rail: which LED is lit and in what color (pure, no three.js)
import { COLOR_ZONA, zona, type Franja } from './lanzador.ts';

export const N_LEDS = 20; // 5% each
const PASO = 100 / N_LEDS;

export type Led = {
  modo: 'apagado' | 'banda' | 'prendido';
  color: string | null;
};

// LED i covers i*5+1 .. (i+1)*5 percent; true if that span touches the skill shot band
export function enBanda(i: number, f: Franja | null): boolean {
  if (!f) return false;
  const desde = i * PASO + 1;
  const hasta = (i + 1) * PASO;
  return desde <= Math.round(f.max * 100) && hasta >= Math.round(f.min * 100);
}

export function estadoLeds(
  c: { visible: boolean; pct: number; franja: Franja | null },
  destello: boolean,
  parpadeo: boolean
): Led[] {
  // lit count: none while hidden, none on the blink-off beat at full charge
  let n = c.visible ? Math.floor(c.pct / PASO) : 0;
  if (c.pct >= 100 && parpadeo) n = 0;
  const leds: Led[] = [];
  for (let i = 0; i < N_LEDS; i++) {
    const banda = enBanda(i, c.franja);
    if (destello)
      leds.push({
        modo: 'prendido',
        color: parpadeo ? '#ffffff' : COLOR_ZONA.skill,
      });
    else if (i < n)
      leds.push({
        modo: 'prendido',
        color: banda
          ? COLOR_ZONA.skill
          : COLOR_ZONA[zona((i + 1) / N_LEDS, null)],
      });
    else leds.push({ modo: banda ? 'banda' : 'apagado', color: null });
  }
  return leds;
}
