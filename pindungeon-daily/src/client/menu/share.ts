// Sharing the best score from RECORD: screen states and their texts (pure, tested with node --test).
import type { ShareScoreResponse } from '../../shared/api';

export type ShareState = 'confirm' | 'sending' | 'done' | 'already' | 'anonymous' | 'error';

const MESSAGES: Record<ShareState, string> = {
  confirm: '',
  sending: 'POSTING...',
  done: 'POSTED!',
  already: 'ALREADY SHARED',
  anonymous: 'LOG IN TO SHARE',
  error: 'COULD NOT POST',
};

export const shareMessage = (s: ShareState): string => MESSAGES[s];

const REASONS = ['invalid', 'already', 'anonymous', 'error'] as const;

// the JSON body of /api/share-score, checked field by field (anything else reads as null)
export function readResponse(x: unknown): ShareScoreResponse | null {
  if (typeof x !== 'object' || x === null || Reflect.get(x, 'type') !== 'share') return null;
  if (Reflect.get(x, 'ok') === true) return { type: 'share', ok: true };
  const reason: unknown = Reflect.get(x, 'reason');
  const known = REASONS.find((r) => r === reason);
  return known ? { type: 'share', ok: false, reason: known } : null;
}

// null = the request never got an answer
export function stateFrom(res: ShareScoreResponse | null): ShareState {
  if (!res) return 'error';
  if (res.ok) return 'done';
  return res.reason === 'invalid' ? 'error' : res.reason;
}

// SHARE MY BEST shows inside Reddit once there is a best score (as SHARED when it is already posted)
export const canShare = (best: number, _shared: number, user: string | null, postId: string | null): boolean =>
  best > 0 && !!user && !!postId;

// same text the server posts (a test compares them)
export const scoreComment = (score: number): string => `I scored ${score.toLocaleString('en-US')} points in PinDungeon Daily!`;
