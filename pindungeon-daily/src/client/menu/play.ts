// What PLAY opens: the daily table or free play on a table the player picked. The menu saves the choice
// right before opening the game and the game reads it once (pure, tested with node --test).
import type { TableId } from '../../shared/tables';
import type { KeyStore } from './records';

export type PlayMode = 'daily' | 'free';
export type PlayChoice = { mode: 'daily' } | { mode: 'free'; table: TableId };
export type Pick = { table: TableId; mode: PlayMode };

const KEY = 'pdd_jugar';
const DAILY: PlayChoice = { mode: 'daily' };

const find = (available: readonly TableId[], x: unknown): TableId | null => available.find((t) => t === x) ?? null;

export function savePlayChoice(store: KeyStore | null, choice: PlayChoice): void {
  try {
    store?.setItem(KEY, choice.mode === 'free' ? `free:${choice.table}` : 'daily');
  } catch {
    // no storage: the game opens the daily table
  }
}

export function readPlayChoice(store: KeyStore | null, available: readonly TableId[]): PlayChoice {
  let v: string | null;
  try {
    v = store ? store.getItem(KEY) : null;
  } catch {
    return DAILY;
  }
  if (!v?.startsWith('free:')) return DAILY;
  const t = find(available, v.slice(5));
  return t ? { mode: 'free', table: t } : DAILY;
}

// ?mesa= (testing, free) > free choice > the post's table (daily) > the table of the day (daily)
export function pickTable(o: {
  query: string | null;
  choice: PlayChoice;
  postTable: string | null;
  dayTable: TableId;
  available: readonly TableId[];
}): Pick {
  const q = find(o.available, o.query);
  if (q) return { table: q, mode: 'free' };
  if (o.choice.mode === 'free') {
    const c = find(o.available, o.choice.table);
    if (c) return { table: c, mode: 'free' };
  }
  const p = find(o.available, o.postTable);
  if (p) return { table: p, mode: 'daily' };
  return { table: find(o.available, o.dayTable) ?? o.available[0] ?? o.dayTable, mode: 'daily' };
}
