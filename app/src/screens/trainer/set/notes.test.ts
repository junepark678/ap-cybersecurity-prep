import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { KEPT, notes, stored, type Note, type Scratch } from './notes';

const KEY = 'apcy:trainer-notes';
let device: Map<string, string>;
beforeEach(() => {
  device = new Map();
  vi.stubGlobal('localStorage', { getItem: (key: string) => device.get(key) ?? null, setItem: (key: string, value: string) => { device.set(key, value); }, removeItem: (key: string) => { device.delete(key); } });
  notes.forget();
});
afterEach(() => { notes.forget(); vi.unstubAllGlobals(); });

const line = (text: string): Scratch => [[...text]];
/** As after the app was closed and opened again. */
const again = () => { notes.flush(); notes.forget(); };

describe('what is noted on a question', () => {
  it('is its struck choices and its paper, side by side', () => {
    notes.keep('s 1 a', { struck: ['b'] });
    notes.keep('s 1 a', { paper: line('x=2') });
    expect(notes.of('s 1 a')).toEqual({ struck: ['b'], paper: line('x=2') });
    notes.keep('s 1 a', { struck: [] });
    expect(notes.of('s 1 a')).toEqual({ paper: line('x=2') });
    // A paper with nothing on it is none.
    notes.keep('s 1 a', { paper: [[], []] });
    expect(notes.of('s 1 a')).toEqual({});
    expect(notes.of('other')).toEqual({});
  });

  it('is there after the app was closed', () => {
    notes.keep('s 1 a', { struck: ['b'], paper: [['x', '^', '2', '›'], [{ ink: [[0, 0, 12, -8]] }]] });
    again();
    expect(notes.of('s 1 a')).toEqual({ struck: ['b'], paper: [['x', '^', '2', '›'], [{ ink: [[0, 0, 12, -8]] }]] });
    notes.keep('s 1 a', { struck: [], paper: [] });
    again();
    expect(device.has(KEY)).toBe(false);
  });

  it('is kept for the last eight questions', () => {
    for (let n = 1; n <= KEPT + 2; n += 1) notes.keep(`s ${n} q`, { paper: line(String(n)) });
    expect(notes.of('s 1 q')).toEqual({});
    expect(notes.of('s 2 q')).toEqual({});
    expect(notes.of('s 3 q').paper).toEqual(line('3'));
    // One that is written on again is the newest.
    notes.keep('s 3 q', { paper: line('33') });
    notes.keep('s 11 q', { paper: line('11') });
    expect(notes.of('s 3 q').paper).toEqual(line('33'));
    expect(notes.of('s 4 q')).toEqual({});
    again();
    expect(notes.of('s 3 q').paper).toEqual(line('33'));
  });

  it('goes with its set', () => {
    notes.keep('one 1 a', { paper: line('1') });
    notes.keep('one 2 b', { struck: ['c'] });
    notes.keep('other 1 a', { paper: line('2') });
    notes.drop('one');
    expect([notes.of('one 1 a'), notes.of('one 2 b')]).toEqual([{}, {}]);
    expect(notes.of('other 1 a').paper).toEqual(line('2'));
    again();
    expect(notes.of('one 1 a')).toEqual({});
  });

  it('begins anew where what was kept cannot be read', () => {
    for (const kept of ['{', '7', '[["q",{"paper":"x"}],["r",{"paper":[[7]]}],["s",{"paper":[[{"ink":[["a"]]}]]}]]']) {
      device.set(KEY, kept);
      notes.forget();
      expect([notes.of('q'), notes.of('r'), notes.of('s')], kept).toEqual([{}, {}, {}]);
    }
  });
});

describe('the room it takes', () => {
  const scribble = (strokes: number): Scratch => [[{ ink: Array.from({ length: strokes }, (_, k) => [k, k, k + 100, k + 100]) }]];
  const sizes = (text: string) => (JSON.parse(text) as [string, Note][]).map(([question, note]) => [question, note.paper?.length ?? 0, note.struck?.length ?? 0]);

  it('is all of it while it fits', () => {
    const all = new Map<string, Note>([['a', { paper: line('1') }], ['b', { struck: ['x'] }]]);
    expect(JSON.parse(stored(all, 'b'))).toEqual([...all]);
  });

  it('gives up the oldest paper first, and never the one being written', () => {
    const all = new Map<string, Note>([['old', { struck: ['x'], paper: scribble(40) }], ['mid', { paper: scribble(40) }], ['now', { paper: scribble(40) }]]);
    const one = JSON.stringify([...all]).length;
    // Room for two of the three.
    expect(sizes(stored(all, 'now', one * 0.7))).toEqual([['old', 0, 1], ['mid', 1, 0], ['now', 1, 0]]);
    // The one being written is the oldest: the others go.
    expect(sizes(stored(all, 'old', one * 0.4))).toEqual([['old', 1, 1], ['mid', 0, 0], ['now', 0, 0]]);
  });

  it('gives up the oldest lines of the one being written where it alone is too much', () => {
    const paper: Scratch = Array.from({ length: 40 }, (_, n) => [{ ink: [[n, n, n + 50, n + 50]] }]);
    const all = new Map<string, Note>([['now', { paper }]]);
    const kept = JSON.parse(stored(all, 'now', 600)) as [string, Note][];
    expect(kept[0][1].paper!.length).toBeLessThan(40);
    expect(kept[0][1].paper!.slice(-1)).toEqual(paper.slice(-1));
    expect(stored(all, 'now', 600).length).toBeLessThanOrEqual(600);
  });
});

it('is known to nothing that writes the record or the sync folder', () => {
  const root = join(import.meta.dirname, '../../..');
  const sources = (dir: string): string[] => readdirSync(dir, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? sources(join(dir, entry.name))
    : /\.tsx?$/.test(entry.name) && !/\.test\./.test(entry.name) ? [join(dir, entry.name)] : []);
  for (const part of ['trainer', 'sync', 'native']) for (const file of sources(join(root, part))) {
    const text = readFileSync(file, 'utf8');
    expect(/set\/notes|trainer-notes|phone\/paper/.test(text), file).toBe(false);
  }
});
