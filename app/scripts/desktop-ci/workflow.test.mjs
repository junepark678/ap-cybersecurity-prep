import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { parse } from 'yaml';

const workflow = parse(readFileSync(new URL('../../../.github/workflows/desktop.yml', import.meta.url), 'utf8'));
const appWorkflow = parse(readFileSync(new URL('../../../.github/workflows/app.yml', import.meta.url), 'utf8'));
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

test('the Linux matrix prepares the locked compiler and reviewed renders before packaging', () => {
  const { steps } = workflow.jobs['desktop-linux'];
  const appSteps = appWorkflow.jobs.app.steps;
  const installPython = steps.findIndex(step => step.run === 'uv sync --locked --python 3.12');
  const installApp = steps.findIndex(step => step.run === 'pnpm install --frozen-lockfile');
  const render = steps.findIndex(step => step.run === 'bash .github/render-release.sh');
  const build = steps.findIndex(step => step.run === 'tools/desktop-linux.sh');
  assert.ok(installPython >= 0 && installApp >= 0 && render > Math.max(installPython, installApp) && build > render);
  assert.equal(steps[installApp]['working-directory'], 'app');
  for (const action of ['pnpm/action-setup', 'actions/setup-node', 'astral-sh/setup-uv']) {
    const pinned = appSteps.find(step => step.uses?.startsWith(action + '@'));
    const setup = steps.findIndex(step => step.uses === pinned.uses);
    assert.ok(setup >= 0 && setup < Math.min(installPython, installApp), action);
  }
});
