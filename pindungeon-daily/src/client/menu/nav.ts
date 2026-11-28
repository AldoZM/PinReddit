// Screen navigation with a covering wipe: the current screen is covered, swapped while hidden, and
// uncovered. closeAll covers everything and waits (used when the game opens); reveal uncovers again.

export type Screen = 'title' | 'balls' | 'record' | 'share' | 'play';
export type Phase = 'idle' | 'closing' | 'covered' | 'opening';
export type Nav = { screen: Screen; target: Screen | null; phase: Phase; p: number };

// seconds for one half of a wipe (cover or uncover)
export const WIPE_S = 0.28;

export const createNav = (screen: Screen = 'title'): Nav => ({ screen, target: null, phase: 'idle', p: 0 });

export function navigate(nav: Nav, to: Screen): Nav {
  if (nav.phase !== 'idle' || to === nav.screen) return nav;
  return { ...nav, target: to, phase: 'closing', p: 0 };
}

export const closeAll = (nav: Nav): Nav => ({ ...nav, target: null, phase: 'closing', p: nav.phase === 'idle' ? 0 : coverage(nav) });

// uncover onto a screen, starting from however covered it is now
export const reveal = (nav: Nav, screen: Screen): Nav => ({ screen, target: null, phase: 'opening', p: 1 - coverage(nav) });

export function stepNav(nav: Nav, dt: number): Nav {
  if (nav.phase === 'idle' || nav.phase === 'covered') return nav;
  const p = nav.p + dt / WIPE_S;
  if (p < 1) return { ...nav, p };
  if (nav.phase === 'opening') return { ...nav, phase: 'idle', p: 0 };
  if (nav.target === null) return { ...nav, phase: 'covered', p: 1 };
  return { screen: nav.target, target: null, phase: 'opening', p: 0 };
}

// 0 = screen fully visible, 1 = fully covered
export function coverage(nav: Nav): number {
  if (nav.phase === 'closing') return nav.p;
  if (nav.phase === 'opening') return 1 - nav.p;
  return nav.phase === 'covered' ? 1 : 0;
}

// Diamond wipe: size (0..1 of a tile) of the diamond drawn at normalized distance d from the origin
// when the screen is c covered. Covering, tiles near the origin fill first; opening, they clear first,
// so the screen always opens and closes around the same spot. At c = 1 every tile is full.
export const wipeSize = (c: number, d: number, opening = false) => Math.max(0, Math.min(1, c * 2 - (opening ? 1 - d : d)));
