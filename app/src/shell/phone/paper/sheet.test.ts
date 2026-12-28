import { describe, expect, it } from 'vitest';
import { put, read, type Line } from './line';
import { bounded, change, type Place } from './mend';
import { copied, deleted, entered, opened, taken, written, type Sheet } from './sheet';

const line = (text: string): Line => text.split(' ').filter(Boolean);
const paper = (...texts: string[]): Sheet => opened(texts.map(line));
const at = (sheet: Sheet, n: number, caret: number | null): Sheet => taken(sheet, n, { line: sheet.lines[n], caret });
const told = ({ lines, at: here, caret }: Sheet): string[] => lines.map((held, k) => {
  const all = held.map(String);
  if (k === here) all.splice(caret ?? all.length, 0, '|');
  return all.join(' ');
});
const type = (sheet: Sheet, key: string): Sheet => written(sheet, (place: Place) => change(place, now => put(now, key)));

describe('the lines of the paper', () => {
  it('mends an older line where it stands, and writing goes on at the end', () => {
    let sheet = at(paper('2 x + 3 = 7', '2 x = 4', 'x ='), 0, 3);
    expect(told(sheet)).toEqual(['2 x + | 3 = 7', '2 x = 4', 'x =']);
    sheet = type(deleted(sheet), '−');
    expect(told(sheet)).toEqual(['2 x − | 3 = 7', '2 x = 4', 'x =']);
    expect(told(entered(sheet))).toEqual(['2 x − 3 = 7', '2 x = 4', 'x = |']);
  });

  it('begins the new line from the middle of the last one too', () => {
    const sheet = written(paper('x + 1'), ({ line: held }) => ({ line: held, caret: 1 }));
    expect(told(entered(sheet))).toEqual(['x + 1', '|']);
    expect(told(entered(paper('x ^ 2', '')))).toEqual(['x ^ 2', '|']);
  });

  it('leads through the bounds of an integral that is being written, and not through those of a finished one', () => {
    let sheet = written(paper(''), place => bounded(place, '∫'));
    expect(told(sheet)).toEqual(['∫ _ | › ^ ›']);
    sheet = entered(type(sheet, '0'));
    expect(told(sheet)).toEqual(['∫ _ 0 › ^ | ›']);
    sheet = entered(type(sheet, '4'));
    expect(told(sheet)).toEqual(['∫ _ 0 › ^ 4 › |']);
    expect(told(entered(type(sheet, 'x')))).toEqual(['∫ _ 0 › ^ 4 › x', '|']);
    const mended = written(paper('∫ _ 0 › ^ 4 › x'), ({ line: held }) => ({ line: held, caret: 3 }));
    expect(told(entered(mended))).toEqual(['∫ _ 0 › ^ 4 › x', '|']);
    // Nothing in either: it was an integral without bounds.
    expect(told(entered(entered(written(paper(''), place => bounded(place, '∫')))))).toEqual(['∫ |']);
    expect(told(deleted(written(paper('2'), place => bounded(place, '∫'))))).toEqual(['2 ∫ |']);
    // The bounds by the key for raising, and a power in one of them.
    expect(told(entered(paper('∫ _ 0')))).toEqual(['∫ _ 0 › ^ |']);
    expect(told(entered(paper('∫ _ x ^ 2')))).toEqual(['∫ _ x ^ 2 › › ^ |']);
    // A bar, a limit and an index end the line as they did.
    for (const held of ['x | _ 2', 'lim _ x → 0', 'a _ n', 'x ^ 2']) expect(told(entered(paper(held)))).toHaveLength(2);
  });

  it('takes an older line that was emptied away, and never joins two lines', () => {
    const emptied = deleted(at(paper('a', 'b', 'c'), 1, null));
    expect(told(emptied)).toEqual(['a', '|', 'c']);
    expect(told(deleted(emptied))).toEqual(['a', 'c |']);
    expect(told(entered(emptied))).toEqual(['a', 'c |']);
    expect(told(at(emptied, 0, null))).toEqual(['a |', 'c']);
    expect(told(at(emptied, 2, null))).toEqual(['a', 'c |']);
    const start = at(paper('a', 'b c'), 1, 0);
    expect(deleted(start)).toBe(start);
    expect(told(deleted(paper('a', '')))).toEqual(['a |']);
    expect(deleted(paper(''))).toEqual(paper(''));
  });

  it('copies the line above the one being written', () => {
    expect(told(copied(paper('x = 1 + 2', 'y ='), null))).toEqual(['x = 1 + 2', 'y = 1 + 2 |']);
    expect(told(copied(at(paper('x = 5', 'y =', 'z = 9'), 1, 0), null))).toEqual(['x = 5', 'y = 5 |', 'z = 9']);
    expect(told(copied(paper(''), line('x + 1')))).toEqual(['x + 1 |']);
    expect(read(copied(paper(''), null).lines[0]).pieces).toEqual([]);
  });
});
