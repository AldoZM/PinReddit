// Which menu sound each button plays (sounds made in Audio/herramientas/build_menu_sfx.py, recipe 12 of the
// SFX guide). Pure rules; the menu and the game shell play them through pinball/audio.ts.

export const UI_SOUNDS = ['ui_move', 'ui_confirm', 'ui_back', 'ui_ball_select'] as const;
export type UiSound = (typeof UI_SOUNDS)[number];

// buttons play at 40 % of the rendered level: at full level they were too loud (Aldo, 2026-12-06)
export const UI_GAIN = 0.4;

export const isUiSound = (name: string): boolean => (UI_SOUNDS as readonly string[]).includes(name);

// musicOn: music state after the click; canShare: there is a new best to share
export type UiState = { musicOn?: boolean; canShare?: boolean };

const BY_ID: Record<string, UiSound> = {
  tprev: 'ui_move',
  tnext: 'ui_move',
  prev: 'ui_move',
  next: 'ui_move',
  random: 'ui_move',
  select: 'ui_ball_select',
  back: 'ui_back',
  cancel: 'ui_back',
  exit: 'ui_back',
  play: 'ui_confirm',
  daily: 'ui_confirm',
  go: 'ui_confirm',
  balls: 'ui_confirm',
  record: 'ui_confirm',
  post: 'ui_confirm',
};

export function uiSound(id: string, state: UiState = {}): UiSound | null {
  if (id === 'music') return state.musicOn ? 'ui_confirm' : 'ui_back';
  if (id === 'share') return state.canShare ? 'ui_confirm' : null;
  return BY_ID[id] ?? null;
}
