// Marks as a rendering input (#84, ADR 0001 section 2): before a run is drawn, it is cut at the edges of the marks
// that cover any of it. Each piece is drawn as its own run (one element, one text node, its own offset), wrapped in
// one <mark> per mark that covers it. Nothing here touches the DOM; Preact draws the pieces like any other content.
import type { TextMark } from './dom-contract';
import type { Run } from './plan';

/** A piece of a run: its offset in the scope, its text and the marks over it, in the order they were given. */
export interface Piece { start: number; text: string; marks: TextMark[] }

/** Marks that can be drawn: integer offsets with start before end. Others are left out rather than guessed at. */
export const drawable = (mark: TextMark) =>
  Number.isInteger(mark.start) && Number.isInteger(mark.end) && mark.start >= 0 && mark.end > mark.start;

/**
 * The pieces of a run, or null when no mark covers any of it (the run is then drawn exactly as without marks). Cuts
 * fall on every mark edge inside the run, so each piece has one fixed set of marks over it. Offsets are UTF-16 code
 * units like every scope offset; a mark edge inside a surrogate pair is moved back to the pair's start so a piece
 * never holds half a character.
 */
export function piecesOf(run: Run, marks: readonly TextMark[]): Piece[] | null {
  const end = run.start + run.text.length;
  const over = marks.filter((mark) => drawable(mark) && mark.start < end && mark.end > run.start);
  if (!over.length) return null;
  const cuts = new Set<number>([0, run.text.length]);
  for (const mark of over) for (const edge of [mark.start, mark.end]) {
    let at = edge - run.start;
    if (at <= 0 || at >= run.text.length) continue;
    if (isLowSurrogate(run.text.charCodeAt(at)) && isHighSurrogate(run.text.charCodeAt(at - 1))) at -= 1;
    cuts.add(at);
  }
  const sorted = [...cuts].sort((a, b) => a - b);
  const pieces: Piece[] = [];
  for (let index = 0; index + 1 < sorted.length; index += 1) {
    const from = run.start + sorted[index];
    const to = run.start + sorted[index + 1];
    if (to <= from) continue;
    pieces.push({ start: from, text: run.text.slice(sorted[index], sorted[index + 1]), marks: over.filter((mark) => mark.start < to && mark.end > from) });
  }
  return pieces;
}

const isHighSurrogate = (code: number) => code >= 0xd800 && code <= 0xdbff;
const isLowSurrogate = (code: number) => code >= 0xdc00 && code <= 0xdfff;
