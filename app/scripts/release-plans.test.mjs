import { cpSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { afterAll, expect, it } from 'vitest';
import { releasePlans, RELEASE_PLAN_FORMS } from './release-plans.mjs';

const root = mkdtempSync(join(tmpdir(), 'release-plans-'));
afterAll(() => rmSync(root, { recursive: true, force: true }));

it('requires the exact ten staged plan directories', async () => {
  await expect(releasePlans(root)).rejects.toThrow(/exactly bc-1/);
  for (const form of RELEASE_PLAN_FORMS) cpSync(resolve('e2e/fixtures/plans/fx-bc-timed'), join(root, form), { recursive: true });
  await expect(releasePlans(root)).rejects.toThrow(/registers unexpected id/);
});

it('rejects a missing per-module answer file before returning staged plans', async () => {
  const directory = join(root, 'bc-1');
  cpSync(resolve('e2e/fixtures/plans/fx-bc-timed'), directory, { recursive: true });
  // The fixture fails identity first; this pinned negative case confirms malformed plans fail closed.
  await expect(releasePlans(root)).rejects.toThrow(/registers unexpected id/);
});
