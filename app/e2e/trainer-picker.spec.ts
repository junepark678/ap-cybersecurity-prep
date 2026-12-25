// TE1.3 (#530): the same state, plan, answers and time give the same pick in Node and in the browser engines.
import { runInNewContext } from 'node:vm';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import { syntheticIndex } from '../src/trainer/simulate/content.ts';
import type { cases, replay } from '../src/trainer/simulate/replay.ts';
import { expect, test } from './fixtures.ts';

type Bundle = { cases: typeof cases; replay: typeof replay };

test('the Trainer picks the same questions here as in Node', async ({ page }) => {
  const out = await build({
    entryPoints: [fileURLToPath(new URL('../src/trainer/simulate/replay.ts', import.meta.url))],
    bundle: true, format: 'iife', globalName: 'trainerReplay', write: false
  });
  const script = out.outputFiles[0].text;
  const node = runInNewContext(`${script};trainerReplay`) as Bundle;
  // A small pool, so that the random history often touches what is picked; template variants in every fourth skill.
  const index = syntheticIndex(skill => ({ hand: 4, templates: skill.order % 4 ? 0 : 1, levels: ['m'] }));
  const list = node.cases(index, 100, 530);
  const expected = JSON.parse(JSON.stringify(node.replay(index, list))) as ReturnType<typeof replay>;
  expect(expected.flat().length).toBeGreaterThan(1000);
  expect(new Set(expected.flat().map(pick => pick.why)).size).toBe(7);

  await page.addScriptTag({ content: script });
  const actual = await page.evaluate(([index, list]) =>
    (globalThis as unknown as { trainerReplay: Bundle }).trainerReplay.replay(index, list), [index, list] as const);
  expect(actual).toEqual(expected);
});
