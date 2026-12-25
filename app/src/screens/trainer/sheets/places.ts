/**
 * Where the learner can be among the sheets: the list, one sheet, a sheet opened at a trap from a question, and the page
 * that begins a focus session. The host shows `Sheets` at all of them.
 */
export type SheetPlace = 'sheets' | 'focus' | `sheet/${string}` | `trap/${string}/${string}`;

export const isSheetPlace = (place: string): place is SheetPlace => /^(?:sheets|focus|(?:sheet|trap)\/.+)$/.test(place);
/** A sheet opened from a question belongs to its set: it has no navigation, and starts nothing in the set's place. */
export const isInSet = (place: string): boolean => place.startsWith('trap/');
