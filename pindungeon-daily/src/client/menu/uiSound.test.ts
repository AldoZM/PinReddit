import { test } from 'node:test';
import assert from 'node:assert/strict';
import { UI_GAIN, UI_SOUNDS, isUiSound, uiSound } from './uiSound.ts';

void test('arrows and the ball carousel click softly', () => {
  for (const id of ['tprev', 'tnext', 'prev', 'next', 'random']) assert.equal(uiSound(id), 'ui_move', id);
});

void test('choosing a ball has its own sound', () => {
  assert.equal(uiSound('select'), 'ui_ball_select');
});

void test('going back sounds down, going forward sounds up', () => {
  for (const id of ['back', 'cancel', 'exit']) assert.equal(uiSound(id), 'ui_back', id);
  for (const id of ['play', 'daily', 'go', 'balls', 'record', 'post']) assert.equal(uiSound(id), 'ui_confirm', id);
});

void test('the music button follows the state after the click', () => {
  assert.equal(uiSound('music', { musicOn: true }), 'ui_confirm');
  assert.equal(uiSound('music', { musicOn: false }), 'ui_back');
});

void test('share is silent when there is nothing new to share', () => {
  assert.equal(uiSound('share', { canShare: true }), 'ui_confirm');
  assert.equal(uiSound('share', { canShare: false }), null);
});

void test('unknown buttons are silent', () => {
  assert.equal(uiSound('nope'), null);
});

void test('the menu loads only the ui sounds', () => {
  assert.deepEqual([...UI_SOUNDS].sort(), ['ui_back', 'ui_ball_select', 'ui_confirm', 'ui_move']);
  assert.equal(isUiSound('ui_move'), true);
  assert.equal(isUiSound('bumper_mech'), false);
});

void test('buttons play at 40 % of the rendered volume (Aldo: too loud at 100 %)', () => {
  assert.equal(UI_GAIN, 0.4);
});
