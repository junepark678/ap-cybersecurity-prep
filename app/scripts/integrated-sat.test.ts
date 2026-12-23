import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { expect, it } from 'vitest';
import { integratedSatCandidates } from '../e2e/support/sat-pilot-ledger.ts';
import { integratedCandidates } from '../e2e/support/integrated-candidates.ts';

it('binds BC forms and each SAT route to a distinct hash and rejects malformed candidate manifests', () => {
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
    const bc = [1, 2, 3, 4, 5].map(n => ({ id: `calculus-bc/may-2027/bc-${n}`, exam_hash: (n + 5).toString(16).repeat(64) }));
    writeFileSync(path, JSON.stringify({ plans: [...plans, ...bc] }));
    expect(integratedCandidates(path, 'calculus-bc/may-2027/', ['bc-1', 'bc-2', 'bc-3', 'bc-4', 'bc-5'], 'BC')['bc-3']).toBe('8'.repeat(64));
    expect(integratedCandidates(path, 'sat/1/', ['sat-1', 'sat-2', 'sat-3', 'sat-4', 'sat-5'], 'SAT')['sat-2']).toBe('2'.repeat(64));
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
