import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { repoRoot } from '../content/test-support';
import type { OpenVersionedExam } from '../engine/plan';
import { validSnapshotAnnotations } from '../engine/plan-snapshot';

/**
 * #373 with #452 (ADR 0007): a passage highlight survives restore and import. Those check each item's surfaces against
 * the manifest before any question loads, so they read the compiled manifest's passage mark, not the question asset.
 * The compiled copy is the one the browser tests sit, and a test keeps it equal to the compiler's output.
 */

const FORM = 'fx-sat-routing';
function compiledManifest(): OpenVersionedExam['manifest'] {
  const registry: Record<string, { payload: OpenVersionedExam['manifest'] }> = {};
  runInNewContext(readFileSync(join(repoRoot, `app/e2e/fixtures/plans/${FORM}/plan.js`), 'utf8'), { self: { APCY_DATA: registry } });
  return registry[`sat/1/${FORM}/plan`].payload;
}

const exam = { manifest: compiledManifest() } as OpenVersionedExam;
// A choice is one block, "0"; a passage's second paragraph is block "1".
const record = (order: number, block: string) => ({
  anchor: { startBlock: block, endBlock: block, start: 2, end: 14 }, style: { colour: 'yellow' as const, underline: false }, note: 'Why here?', order,
});
const on = (surface: string, order = 1) => ({
  response: null, marked: false, eliminated: [],
  annotations: { v: 1, scopes: { [surface]: [record(order, surface.startsWith('choice:') ? '0' : '1')] } },
});

describe('a passage highlight against the compiled manifest', () => {
  it('is kept for a Reading and Writing question, which has a passage', () => {
    expect(validSnapshotAnnotations(exam, { [`${FORM}-r1-q01`]: on('passage') })).toBe(true);
    expect(validSnapshotAnnotations(exam, {
      [`${FORM}-r1-q01`]: on('passage', 1), [`${FORM}-r2-upper-q27`]: on('passage', 2), [`${FORM}-r1-q02`]: on('choice:B', 3),
    })).toBe(true);
  });

  it('is refused for a Math question, which has none, so the attempt\'s highlights reset', () => {
    expect(validSnapshotAnnotations(exam, { [`${FORM}-m1-q02`]: on('stem') })).toBe(true);
    expect(validSnapshotAnnotations(exam, { [`${FORM}-m1-q02`]: on('passage') })).toBe(false);
  });
});
