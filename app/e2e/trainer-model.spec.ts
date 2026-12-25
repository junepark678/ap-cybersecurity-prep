// The learner model (ADR 0010 sections 2.4 and 3.8) gives the same state, byte for byte, in Node and in each browser
// engine, whatever order the lines arrive in. The learner is made up.
import { build } from 'esbuild';
import { expect, test } from './fixtures.ts';
import { appRoot } from './support/paths.ts';
import { foldLearner } from '../src/trainer/model.ts';
import type { Line, TrainerIndex } from '../src/trainer/types.ts';

const serialize = (lines: Line[], index: TrainerIndex): string => JSON.stringify(foldLearner(lines, index), (_key, value: unknown) =>
  value instanceof Map ? [...value] : value instanceof Set ? [...value] : value);

const skills = Array.from({ length: 12 }, (_, i) => ({
  id: `cy-${1 + (i >> 2)}-${1 + (i % 4)}`, program: 'cy' as const, group: `cy-u${1 + (i >> 2)}`, group_title: 'Unit', title: 'Topic', order: i + 1, source: '1.1'
}));
const index: TrainerIndex = { format: 1, content_version: '0', packs: [], pools: {}, sheets: [], voids: [], skills };

/** Four thousand records over eighty days, so that the decayed sums pass through many roundings. */
function history(): Line[] {
  const hex = (n: number) => n.toString(16).padStart(32, '0');
  return Array.from({ length: 4000 }, (_, i): Line => {
    const dev = i % 3 ? 'a1a1a1a1a1a1a1a1' : 'b2b2b2b2b2b2b2b2';
    const envelope = { v: 1, id: hex(i + 1), dev, seq: i + 1, t: Date.UTC(2026, 11, 1) + (i >> 1) * 3_456_789 };
    const skill = skills[(i * 5 + (i >> 4)) % skills.length].id, d = (['e', 'm', 'h'] as const)[(i * 7) % 3], ok = (i * 11) % 8 > 2;
    const record = i % 17
      ? { ...envelope, type: 'answer', set: hex(i >> 3), n: 1 + (i % 8), item: `${skill}-s${10 + (i % 30)}`, rev: 1, skill, d, kind: 'choice', given: 'a', ok, ms: 1, why: 'weak' }
      : { ...envelope, type: 'evidence', attempt: 'mock', form: 'mock', question: `q${i}`, skill, d: i % 2 ? d : null, ok, taken: null };
    return { v: 1, id: record.id, dev, seq: record.seq, t: record.t, type: record.type, raw: JSON.stringify(record) };
  });
}

test('the learner model agrees with Node, in any arrival order', async ({ page }) => {
  const lines = history();
  const orders = [lines, [...lines].reverse(), lines.map((_, i) => lines[(i * 1009) % lines.length])];
  const expected = serialize(lines, index);
  const bundle = await build({
    stdin: { contents: "export { foldLearner } from './src/trainer/model';", resolveDir: appRoot, loader: 'ts' },
    bundle: true, format: 'iife', globalName: 'Model', target: ['es2020', 'safari16.4', 'chrome111'], write: false, logLevel: 'silent'
  });
  await page.addScriptTag({ content: bundle.outputFiles[0].text });
  const found = await page.evaluate(({ orders, index }) => orders.map(lines => {
    const { foldLearner } = (window as unknown as { Model: typeof import('../src/trainer/model.ts') }).Model;
    return JSON.stringify(foldLearner(lines, index), (_key, value: unknown) =>
      value instanceof Map ? [...value] : value instanceof Set ? [...value] : value);
  }), { orders, index });
  expect(orders.map(order => serialize(order, index))).toEqual([expected, expected, expected]);
  expect(found).toEqual([expected, expected, expected]);
});
