import { test } from 'node:test';
import assert from 'node:assert/strict';
import { canShare, readResponse, scoreComment, shareMessage, stateFrom } from './share.ts';
import { scoreComment as serverComment } from '../../server/core/share.ts';

void test('stateFrom maps the server answer', () => {
  assert.equal(stateFrom({ type: 'share', ok: true }), 'done');
  assert.equal(stateFrom({ type: 'share', ok: false, reason: 'invalid' }), 'error');
  assert.equal(stateFrom({ type: 'share', ok: false, reason: 'already' }), 'already');
  assert.equal(stateFrom({ type: 'share', ok: false, reason: 'anonymous' }), 'anonymous');
  assert.equal(stateFrom({ type: 'share', ok: false, reason: 'error' }), 'error');
  assert.equal(stateFrom(null), 'error');
});

void test('readResponse accepts only a well formed answer', () => {
  assert.deepEqual(readResponse({ type: 'share', ok: true }), { type: 'share', ok: true });
  assert.deepEqual(readResponse({ type: 'share', ok: false, reason: 'already' }), { type: 'share', ok: false, reason: 'already' });
  assert.equal(readResponse({ type: 'share', ok: false, reason: 'weird' }), null);
  assert.equal(readResponse('nope'), null);
  assert.equal(readResponse(null), null);
});

void test('shareMessage gives each state its text', () => {
  assert.equal(shareMessage('confirm'), '');
  assert.equal(shareMessage('sending'), 'POSTING...');
  assert.equal(shareMessage('done'), 'POSTED!');
  assert.equal(shareMessage('already'), 'ALREADY SHARED');
  assert.equal(shareMessage('anonymous'), 'LOG IN TO SHARE');
  assert.equal(shareMessage('error'), 'COULD NOT POST');
});

void test('canShare needs a best score, a user and a post', () => {
  assert.equal(canShare(100, 0, 'aldo', 't3_x'), true);
  assert.equal(canShare(100, 0, null, 't3_x'), false);
  assert.equal(canShare(100, 0, 'aldo', null), false);
  assert.equal(canShare(0, 0, 'aldo', 't3_x'), false);
  // shown as SHARED even though there is nothing new to post
  assert.equal(canShare(100, 100, 'aldo', 't3_x'), true);
});

void test('the comment shown is the one the server posts', () => {
  for (const n of [1, 999, 48250, 1234567]) assert.equal(scoreComment(n), serverComment(n));
});
