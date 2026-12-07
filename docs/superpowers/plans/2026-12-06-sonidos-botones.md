# Sonidos de los botones Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** four menu sounds (`ui_move`, `ui_confirm`, `ui_back`, `ui_ball_select`) made in FL and played by every button.

**Architecture:** `Audio/herramientas/build_menu_sfx.py` clones `Audio/fl/mecanica.flp`, keeps one pattern with the new notes on already tuned channels, renders with `FL64.exe /R` and leaves `Audio/render/menu/menu_sfx_<name>.wav` for `process_render.py menu`. In the game a pure rule `uiSound(id, state)` picks the sound for each button.

**Tech Stack:** Python 3 + numpy + pytest; FL Studio 2026 CLI; TypeScript (node --test), Web Audio.

**Spec:** `docs/superpowers/specs/2026-12-06-sonidos-botones-design.md`

## Global Constraints
- Plugins with license only: 3x Osc, Fruity DX10, Fruit Kick (no Sytrus).
- Level 1 (−10 to −7 dBFS peak) for `ui_move`, level 2 (−6 to −4) for the rest.
- Code in English with brief comments; commits only with Aldo's approval, never with AI signature.

## Review Focus
- The menu must not decode the whole game sound pack: only `ui_*`.
- A sound file that fails to load must leave the button working (silent).
- BGM/MUTE: confirm when turning music on, back when turning it off.
- Keyboard actions (arrows, Enter, Escape) sound like their buttons.

---

### Task 1: the four sounds (FL)
**Files:** Modify `Audio/herramientas/sounds.py`; Create `Audio/herramientas/build_menu_sfx.py`, `Audio/herramientas/tests/test_build_menu_sfx.py`.
- [ ] Test `test_menu_flp_keeps_one_pattern`: `menu_events(events, notes)` leaves exactly one ev 224 with the given notes (24-byte records on the named channels) and one 88-byte playlist record for that pattern at tick 0.
- [ ] Test `test_menu_sounds_use_existing_channels`: every layer of the `menu` project maps to a channel of `mecanica.flp`.
- [ ] Implement, render (`python Audio/herramientas/build_menu_sfx.py`), then `python Audio/herramientas/process_render.py menu` with no level warnings.

### Task 2: which sound each button plays
**Files:** Create `pindungeon-daily/src/client/menu/uiSound.ts`, `uiSound.test.ts`; Modify `src/client/pinball/audio.ts` (`createSfx(only?: (name: string) => boolean)`).
- [ ] Tests: `uiSound('tnext')` → `ui_move`; `'select'` → `ui_ball_select`; `'back'`/`'cancel'`/`'exit'` → `ui_back`; `'play'`/`'go'`/`'post'` → `ui_confirm`; `'music'` with music muted after the click → `ui_back`, unmuted → `ui_confirm`; `'share'` when there is nothing new to share → null.

### Task 3: wire it
**Files:** Modify `src/client/splash.ts`, `src/client/gameShell.ts`, `src/client/pinball/juegoGemini.js` (`window.__sfx = sfx`).
- [ ] Menu: play `uiSound` in `act()` and on the keyboard paths; in game: exit and BGM buttons.
- [ ] `npm run test:unit`, `test:fisica`, `test:types`, `lint` green; playtest uploaded.
