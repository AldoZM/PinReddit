import { reddit } from '@devvit/web/server';
import { ensureSticky } from './sticky';
import { tableOfDay } from '../../shared/tables';

export const createPost = async () => {
  // each day's post plays the next table of the rotation, and keeps it
  const post = await reddit.submitCustomPost({
    title: 'PinDungeon Daily - tech test',
    postData: { table: tableOfDay(Date.now()) },
  });
  // the pinned comment for shared scores; if it fails, the first SHARE makes it
  try {
    await ensureSticky(post.id);
  } catch (err) {
    console.error('[createPost] pinned comment', err);
  }
  return post;
};
