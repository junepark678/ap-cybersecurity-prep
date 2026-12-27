import { expect, it } from 'vitest';
import type { TrainerItem } from '../../trainer/types';
import { minus, typeset } from './typeset';

const blocks = (list: unknown[]) => list as unknown as TrainerItem['stem'];

it.each([
  ['-1', '−1'], ['-1.999', '−1.999'], ['-7/2', '−7/2'], ['-.5', '−.5'], ['-8%', '−8%'], [' -1,000 ', ' −1,000 '],
])('sets the sign of the lone number %s', (written, shown) => {
  expect(minus(written)).toBe(shown);
});

it.each(['7', '3-4', 'rw-r--r--', '---rw-r-x', '-l', '-', 'x-1', '-1 to 1', String.raw`\(-1\)`, 'well-known', '10.0.0.0-10.0.0.9', ''])('leaves %s as it is written', written => {
  expect(minus(written)).toBe(written);
});

it('sets the lone negative numbers of a table and nothing else', () => {
  const stem = blocks([
    { type: 'paragraph', text: 'The value falls from -1 to -3.' },
    { type: 'table', columns: [String.raw`\(x\)`, '-1000', '10'], rows: [[String.raw`\(g(x)\)`, '-1.999', '3.2'], ['port', '991-998', '-l']] },
  ]);
  const shown = typeset(stem) as unknown as [unknown, { columns: string[]; rows: string[][] }];
  expect(shown[0]).toBe(stem[0]);
  expect(shown[1].columns).toEqual([String.raw`\(x\)`, '−1000', '10']);
  expect(shown[1].rows).toEqual([[String.raw`\(g(x)\)`, '−1.999', '3.2'], ['port', '991-998', '-l']]);
  // The bank's own blocks are not written to.
  expect((stem[1] as unknown as { columns: string[] }).columns[1]).toBe('-1000');
});

it('gives the same blocks for the same blocks, so that a part is drawn once', () => {
  const changed = blocks([{ type: 'table', columns: ['x', '-1'], rows: [['y', '2']] }]);
  expect(typeset(changed)).not.toBe(changed);
  expect(typeset(changed)).toBe(typeset(changed));
  const plain = blocks([{ type: 'paragraph', text: 'No table.' }, { type: 'table', columns: ['x', '1'], rows: [['y', '2']] }]);
  expect(typeset(plain)).toBe(plain);
});
