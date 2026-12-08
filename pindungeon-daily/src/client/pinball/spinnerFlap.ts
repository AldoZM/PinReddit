// Spinner flap animation (drawing only): the physics says how many turns, the flap spins down and
// stops hanging straight down.

const TURN = 2 * Math.PI;
const BRAKE = 2; // 1/s: speed decays as e^(-FRENO t), so a start speed of n * VUELTA * FRENO gives n turns

export type Flap = { spin: number; vel: number };

export const newFlap = (): Flap => ({ spin: 0, vel: 0 });

export function rotateFlap(a: Flap, turns: number): void {
  a.vel = Math.max(a.vel, turns * TURN * BRAKE);
}

export function advanceFlap(a: Flap, dt: number): void {
  if (a.vel > 1.5) {
    a.spin += a.vel * dt;
    a.vel *= Math.exp(-BRAKE * dt);
    return;
  }
  a.vel = 0;
  // finish the turn forward and settle hanging down
  const meta = Math.max(0, Math.ceil(a.spin / TURN - 1e-6)) * TURN;
  const rest = meta - a.spin;
  a.spin = rest < 1e-3 ? meta : a.spin + Math.min(rest, Math.max(rest * 6 * dt, 0.6 * dt));
}
