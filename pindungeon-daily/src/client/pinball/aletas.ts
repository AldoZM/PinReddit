// Spinner flap animation (drawing only): the physics says how many turns, the flap spins down and
// stops hanging straight down.

const VUELTA = 2 * Math.PI;
const FRENO = 2; // 1/s: speed decays as e^(-FRENO t), so a start speed of n * VUELTA * FRENO gives n turns

export type Aleta = { giro: number; vel: number };

export const nuevaAleta = (): Aleta => ({ giro: 0, vel: 0 });

export function girarAleta(a: Aleta, vueltas: number): void {
  a.vel = Math.max(a.vel, vueltas * VUELTA * FRENO);
}

export function avanzarAleta(a: Aleta, dt: number): void {
  if (a.vel > 1.5) {
    a.giro += a.vel * dt;
    a.vel *= Math.exp(-FRENO * dt);
    return;
  }
  a.vel = 0;
  // finish the turn forward and settle hanging down
  const meta = Math.max(0, Math.ceil(a.giro / VUELTA - 1e-6)) * VUELTA;
  const resto = meta - a.giro;
  a.giro = resto < 1e-3 ? meta : a.giro + Math.min(resto, Math.max(resto * 6 * dt, 0.6 * dt));
}
