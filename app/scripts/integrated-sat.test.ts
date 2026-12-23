import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { expect, it } from 'vitest';
import { integratedSatCandidates } from '../e2e/support/sat-pilot-ledger.ts';

it('binds each SAT route to a distinct hash and rejects malformed candidate manifests', () => {
  const root = mkdtempSync(join(tmpdir(), 'sat-candidates-'));
  const path = join(root, 'candidate.json');
  const read = (plans: unknown[]) => {
    writeFileSync(path, JSON.stringify({ plans }));
    return integratedSatCandidates(path);
  };
  try {
    const plans = [1, 2, 3, 4, 5].map(n => ({ id: 'sat/1/sat-' + n, exam_hash: String(n).repeat(64) }));
    expect(read(plans)['sat-5']).toBe('5'.repeat(64));
    expect(() => integratedSatCandidates(undefined)).toThrow(/APCY_CANDIDATE_MANIFEST/);
    expect(() => read(plans.slice(1))).toThrow(/exactly once/);
    expect(() => read([...plans, plans[0]])).toThrow(/exactly once/);
    expect(() => read([{ ...plans[0], exam_hash: plans[1].exam_hash }, ...plans.slice(1)])).toThrow(/distinct/);
    expect(() => read([{ ...plans[0], exam_hash: ['1'.repeat(64)] }, ...plans.slice(1)])).toThrow(/invalid SAT/);
    writeFileSync(path, '{"plans":[],"plans":[]}');
    expect(() => integratedSatCandidates(path)).toThrow(/duplicate JSON/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
