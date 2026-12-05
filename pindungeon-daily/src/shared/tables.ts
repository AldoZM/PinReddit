// The six tables in the order of the daily rotation. A post is created with the table of its day (UTC) in
// its postData, so an old post keeps its table and its scores compare on the same table.
export const TABLES = ['gemini', 'ciberciudad', 'espacio', 'templo', 'nocturna', 'piano'] as const;
export type TableId = (typeof TABLES)[number];

// names shown to the player (menu and score display)
export const TABLE_NAMES: Record<TableId, string> = {
  gemini: 'CRYPT TABLE',
  ciberciudad: 'NEON CITY',
  espacio: 'SPACE STATION',
  templo: 'JUNGLE TEMPLE',
  nocturna: 'NIGHT CITY',
  piano: 'GRAND PIANO',
};

const DAY_MS = 86_400_000;

export const isTable = (x: unknown): x is TableId => TABLES.some((t) => t === x);

export function tableOfDay(ms: number): TableId {
  const n = TABLES.length;
  const i = ((Math.floor(ms / DAY_MS) % n) + n) % n;
  return TABLES[i] ?? 'nocturna';
}
