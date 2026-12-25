import type { Program } from '../../../trainer/types';

/** How the sheets were last left, for as long as the Trainer is open: what Back returns to. */
export interface SheetMemory {
  query: string;
  program: Program | null;
  /** The skill whose row was opened, and how far the list was scrolled. */
  opened: string | null;
  scroll: number;
  sheets: Map<string, OpenSheet>;
  /** The focus session that last offered its further examples, and how far they were scrolled. */
  spare: { session: string | null; scroll: number };
}
export interface OpenSheet {
  /** How many steps of each worked example are shown. */
  steps: number[];
  /** Whether the further examples are open, and each of them that was touched. */
  more: { open: boolean; examples: ({ open: boolean; shown: number } | undefined)[] };
  scroll: number;
  /** The focus session it was last read in, which begins it at its top. */
  session: string | null;
  /** Time on the page since the reading was last recorded, in milliseconds. */
  ms: number;
  /** When it was recorded, or null. */
  readAt: number | null;
}

export const createSheetMemory = (): SheetMemory => ({ query: '', program: null, opened: null, scroll: 0, sheets: new Map(), spare: { session: null, scroll: 0 } });

/** Another destination was opened: the list then begins at its top again. The sheets keep their steps. */
export const leaveSheets = (memory: SheetMemory): void => { Object.assign(memory, { query: '', opened: null, scroll: 0 }); };

export function openSheet(memory: SheetMemory, skill: string): OpenSheet {
  let sheet = memory.sheets.get(skill);
  if (!sheet) memory.sheets.set(skill, sheet = { steps: [], more: { open: false, examples: [] }, scroll: 0, session: null, ms: 0, readAt: null });
  return sheet;
}
