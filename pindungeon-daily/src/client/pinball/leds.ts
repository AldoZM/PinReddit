// Power and combo LEDs on the cabinet rails: which LED is lit and in what color (pure, no three.js)
import { ZONE_COLOR, zone, type Band } from './launcher.ts';
import type { ComboLevel } from './effects.ts';

export const N_LEDS = 20; // 5% each
const STEP = 100 / N_LEDS;

export type Led = {
  modo: 'off' | 'stripe' | 'prendido';
  color: string | null;
};

// LED i covers i*5+1 .. (i+1)*5 percent; true if that span touches the skill shot band
export function inStripe(i: number, f: Band | null): boolean {
  if (!f) return false;
  const since = i * STEP + 1;
  const until = (i + 1) * STEP;
  return since <= Math.round(f.max * 100) && until >= Math.round(f.min * 100);
}

export function ledState(
  c: { visible: boolean; pct: number; band: Band | null },
  flash: boolean,
  blink: boolean
): Led[] {
  // lit count: none while hidden, none on the blink-off beat at full charge
  let n = c.visible ? Math.floor(c.pct / STEP) : 0;
  if (c.pct >= 100 && blink) n = 0;
  const leds: Led[] = [];
  for (let i = 0; i < N_LEDS; i++) {
    const stripe = inStripe(i, c.band);
    if (flash)
      leds.push({
        modo: 'prendido',
        color: blink ? '#ffffff' : ZONE_COLOR.skill,
      });
    else if (i < n)
      leds.push({
        modo: 'prendido',
        color: stripe
          ? ZONE_COLOR.skill
          : ZONE_COLOR[zone((i + 1) / N_LEDS, null)],
      });
    else leds.push({ modo: stripe ? 'stripe' : 'off', color: null });
  }
  return leds;
}

// Left cabinet rail: 20 LEDs drain in real time with the combo window and flash in fever
export function comboLedState(
  c: { hits: number; progressValue: number; level: ComboLevel },
  blink: boolean
): Led[] {
  const active = c.hits >= 2 && c.progressValue > 0;
  const n = active
    ? Math.min(N_LEDS, Math.max(1, Math.ceil(c.progressValue * N_LEDS)))
    : 0;
  const leds: Led[] = [];
  for (let i = 0; i < N_LEDS; i++) {
    if (i >= n) {
      leds.push({ modo: 'off', color: null });
      continue;
    }
    let color = '#fee761';
    if (c.level === 'hot') color = i < 10 ? '#f77622' : '#e43b44';
    else if (c.level === 'fever') {
      color = (i + (blink ? 1 : 0)) % 2 === 0 ? '#2ce8f5' : '#ffffff';
    }
    leds.push({ modo: 'prendido', color });
  }
  return leds;
}
