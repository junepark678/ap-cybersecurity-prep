import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { desktopExams, installedExams } from '../../scripts/read-package.ts';
import { releasedIds } from '../../scripts/released.ts';
import globalSetup from '../global-setup.ts';
import { distDir, outDir, repoRoot, runId } from '../support/paths.ts';
import { SLOTS, candidates, formPlan, verifyBuild, verifyCandidates, type Plan } from './plan.ts';

// Run this check before spending CI time on rendering, packaging or downloading browsers.
async function releaseInputs() {
  const expected = candidates(process.env.APCY_SWEEP_CANDIDATES);
  assert.deepEqual((await releasedIds(repoRoot)).sort(), Object.keys(expected).sort(), 'released.yaml must list all five candidates');
  return expected;
}
if (import.meta.main) await releaseInputs();

export default async function setup() {
  const directory = join(outDir(), 'sweep');
  rmSync(directory, { recursive: true, force: true });
  const development = process.env.APCY_SWEEP_DEVELOPMENT === 'fx-full';
  assert(!development || !process.env.CI, 'fixture rehearsals are local only');
  const qualification = process.env.APCY_SWEEP_QUALIFICATION;
  assert(!qualification || !development, 'select one sweep input mode');
  const expected = qualification
    ? candidates(readFileSync(join(repoRoot, 'tests/fixtures/legacy-package-hashes.json'), 'utf8'))
    : development ? null : await releaseInputs();
  let qualificationRevision: string | undefined;
  if (qualification) {
    const manifest = JSON.parse(readFileSync(join(distDir(), 'QUALIFICATION-ONLY.json'), 'utf8'));
    assert.equal(manifest.purpose, 'qualification-only');
    assert.equal(manifest.release, false);
    assert.deepEqual(manifest.legacy, expected);
    assert.match(manifest.revision, /^[a-f0-9]{40}$/);
    qualificationRevision = manifest.revision;
  }
  // #96 compiles and checks clearance afresh. Never use an adjacent package.json as the oracle.
  const { packages, figures } = qualification
    ? await desktopExams(repoRoot, qualification)
    : await installedExams(!development);
  if (expected) verifyCandidates(expected, packages);
  const fixtures = qualification ? await installedExams(false) : null;
  verifyBuild([...packages, ...(fixtures?.packages ?? [])]);
  for (const [file, bytes] of [...figures, ...(fixtures?.figures ?? [])])
    assert(bytes.equals(readFileSync(join(distDir(), 'exams', file))), `wrong figure: ${file}`);

  const forms = SLOTS.map(slot => {
    const id = development ? 'fx-full' : `exam-${slot}`;
    return formPlan(slot, packages.find(p => p.exam === id)!);
  });
  const plan: Plan = {
    runId: runId(), development, candidates: expected, forms,
    commit: qualificationRevision ?? (development ? 'local fixture rehearsal' : execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim()),
    ...(qualification ? { qualification: true } : {}),
  };
  mkdirSync(directory, { recursive: true });
  writeFileSync(join(directory, 'plan.json'), JSON.stringify(plan, null, 2));
  const close = await globalSetup();
  // Share the independent references with parallel workers, outside both dist and the artifact.
  const inputs = mkdtempSync(join(tmpdir(), 'sweep-packages-'));
  process.env.APCY_SWEEP_PACKAGES = inputs;
  for (const pack of packages) writeFileSync(join(inputs, pack.exam + '.json'), JSON.stringify(pack));
  return async () => {
    rmSync(inputs, { recursive: true, force: true });
    await close();
  };
}
