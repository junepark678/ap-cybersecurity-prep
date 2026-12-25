/** How the sheets were last left, for as long as the Trainer is open: what Back returns to. */
export interface SheetMemory {
  query: string;
  program: string | null;
  /** The skill whose row was opened, and how far the list was scrolled. */
  opened: string | null;
  scroll: number;
  sheets: Map<string, OpenSheet>;
  /** The clock of a focus session is shown. */
  clock: boolean;
}
export interface OpenSheet {
  /** How many steps of each worked example are shown. */
  steps: number[];
  scroll: number;
  /** Time on the page since the reading was last recorded, in milliseconds. */
  ms: number;
  /** When it was recorded, or null. */
  readAt: number | null;
}

export const createSheetMemory = (): SheetMemory => ({ query: '', program: null, opened: null, scroll: 0, sheets: new Map(), clock: true });

export function openSheet(memory: SheetMemory, skill: string): OpenSheet {
  let sheet = memory.sheets.get(skill);
  if (!sheet) memory.sheets.set(skill, sheet = { steps: [], scroll: 0, ms: 0, readAt: null });
  return sheet;
}
