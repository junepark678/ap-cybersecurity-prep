import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { parse } from 'yaml';

const workflow = parse(readFileSync(new URL('../../../.github/workflows/desktop.yml', import.meta.url), 'utf8'));
const commands = job => job.steps.map(step => step.run).filter(Boolean).join('\n');

test('desktop keeps Node-only checks independent of the optional Linux matrix', () => {
  const { jobs } = workflow;
  assert.deepEqual(Object.keys(jobs), ['desktop-node', 'desktop-linux']);
  assert.ok(Object.values(jobs).every(job => job['runs-on'] === 'ubuntu-24.04' && !job.needs));
  assert.match(commands(jobs['desktop-node']), /pnpm test:desktop/);
  assert.match(commands(jobs['desktop-node']), /check-no-python/);
  assert.match(commands(jobs['desktop-linux']), /^tools\/desktop-linux\.sh$/m);
  assert.equal(jobs['desktop-linux'].env.APCY_SKIP_PLASMA_WITHOUT_DRM, '1');
  assert.match(jobs['desktop-linux'].if, /APCY_DESKTOP_INPUTS_SHA256/);
});
