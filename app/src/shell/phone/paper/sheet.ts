// The lines of the scratch paper with the one that is being written (#721), and what came before: a line is mended
// where it stands, and what was taken away can be brought back, one step after another.
import { ended, same, type Line } from './line';
import { backAt, change, led, type Place } from './mend';

/** All lines, which of them is written in, and where in it. Null is its end. */
export interface Sheet { readonly lines: readonly Line[]; readonly at: number; readonly caret: number | null }

export const opened = (lines: readonly Line[]): Sheet => lines.length ? { lines, at: lines.length - 1, caret: null } : { lines: [[]], at: 0, caret: null };
export const placeOf = ({ lines, at, caret }: Sheet): Place => ({ line: lines[at], caret });

/** The line being written, changed. */
export function written(sheet: Sheet, how: (place: Place) => Place): Sheet {
  const now = placeOf(sheet), next = how(now);
  if (next.line === now.line && next.caret === now.caret) return sheet;
  return { ...sheet, lines: next.line === now.line ? sheet.lines : sheet.lines.map((line, k) => k === sheet.at ? next.line : line), caret: next.caret };
}
/** Goes on writing at the end of the last line. */
const resume = (lines: readonly Line[]): Sheet => ({ lines, at: lines.length - 1, caret: null });
const without = (lines: readonly Line[], at: number): readonly Line[] => lines.length > 1 ? lines.filter((_, k) => k !== at) : lines;

/** An older line taken up again, with the caret where the finger was. The line that is left empty by that goes, but for the last. */
export function taken(sheet: Sheet, at: number, place: Place): Sheet {
  const { lines } = sheet, left = sheet.at;
  const next: Sheet = { lines: lines.map((line, k) => k === at ? place.line : line), at, caret: place.caret };
  if (left === at || left === lines.length - 1 || lines[left].length) return next;
  return { ...next, lines: without(next.lines, left), at: at > left ? at - 1 : at };
}

/** The key for a new line, from anywhere in the last one. From an older line it leads back to the last one, and in an integral's bounds from one to the next. */
export function entered(sheet: Sheet): Sheet {
  const { lines, at } = sheet, line = lines[at], next = led(placeOf(sheet));
  if (next) return written(sheet, () => next);
  if (at < lines.length - 1) return resume(line.length ? lines.map((old, k) => k === at ? ended(old) : old) : without(lines, at));
  return line.length ? resume([...lines.slice(0, -1), ended(line), []]) : sheet;
}

/** Delete. An empty line gives way to the one above it, and from an older one writing goes on at the end. */
export function deleted(sheet: Sheet): Sheet {
  const { lines, at } = sheet;
  if (lines[at].length) return written(sheet, place => backAt(place) ?? place);
  return lines.length > 1 ? resume(without(lines, at)) : sheet;
}

/** The rest of the line above. It goes to the end of the line. */
export function copied(sheet: Sheet, first: Line | null): Sheet {
  const above = sheet.at > 0 ? sheet.lines[sheet.at - 1] : first;
  return above ? written(sheet, ({ line }) => change({ line, caret: null }, now => same(above, now))) : sheet;
}

/** How many steps are kept. */
const STEPS = 100;
/** What the paper was before each change. */
export class Past {
  private steps: Sheet[] = [];
  keep(sheet: Sheet): void { this.steps.push(sheet); if (this.steps.length > STEPS) this.steps.shift(); }
  back(): Sheet | undefined { return this.steps.pop(); }
}
