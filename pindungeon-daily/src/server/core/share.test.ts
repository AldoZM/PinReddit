import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MAX_SCORE, scoreComment, shouldShare, validScore } from './share.ts';

void test('validScore accepts whole scores in range', () => {
  assert.equal(validScore(48250), 48250);
  assert.equal(validScore(MAX_SCORE), MAX_SCORE);
});

void test('validScore rejects everything else', () => {
  for (const bad of [0, -5, 1.5, '100', NaN, MAX_SCORE + 1, null, undefined]) assert.equal(validScore(bad), null, String(bad));
});

void test('shouldShare only for a better score', () => {
  assert.equal(shouldShare(0, 10), true);
  assert.equal(shouldShare(10, 10), false);
  assert.equal(shouldShare(10, 9), false);
});

void test('scoreComment formats with commas', () => {
  assert.equal(scoreComment(48250), 'I scored 48,250 points in PinDungeon Daily!');
});
