import assert from 'node:assert/strict';
import test from 'node:test';
import { expectations, verifyReport } from './integrated-results.mjs';

function fixture(expected) {
  return { errors: [], suites: [{ specs: expected.map(([title, projects]) => ({ title,
    tests: projects.map(projectName => ({ projectName, expectedStatus: 'passed', status: 'expected', results: [
      { status: 'passed', retry: 0, duration: 12, errors: [] },
    ] })),
  })) }] };
}

test('accepts each complete integrated matrix and reports only case count and elapsed test time', () => {
  for (const [label, expected] of Object.entries(expectations))
    assert.deepEqual(verifyReport(fixture(expected), label, expected), {
      cases: expected.reduce((n, [, projects]) => n + projects.length, 0),
      durationMs: expected.reduce((n, [, projects]) => n + projects.length * 12, 0),
    });
});

test('rejects missing, duplicate, extra and skipped cases', () => {
  const expected = expectations.legacy;
  const missing = fixture(expected); missing.suites[0].specs.pop();
  assert.throws(() => verifyReport(missing, 'legacy', expected), /missing case/);
  const duplicate = fixture(expected); duplicate.suites[0].specs.push(duplicate.suites[0].specs[0]);
  assert.throws(() => verifyReport(duplicate, 'legacy', expected), /duplicate case/);
  const extra = fixture(expected); extra.suites[0].specs.push({ title: 'unexpected', tests: [] });
  assert.throws(() => verifyReport(extra, 'legacy', expected), /unexpected title/);
  const skipped = fixture(expected); skipped.suites[0].specs[0].tests[0].expectedStatus = 'skipped';
  assert.throws(() => verifyReport(skipped, 'legacy', expected), /non-pass status/);
});

test('rejects flaky attempts, failed attempts, and global errors', () => {
  const expected = expectations.bc;
  const flaky = fixture(expected); flaky.suites[0].specs[0].tests[0].results.push({ status: 'passed', retry: 1, errors: [], duration: 1 });
  assert.throws(() => verifyReport(flaky, 'bc', expected), /repeated attempts/);
  const failed = fixture(expected); failed.suites[0].specs[0].tests[0].results[0].status = 'failed';
  assert.throws(() => verifyReport(failed, 'bc', expected), /non-pass attempt/);
  const global = fixture(expected); global.errors.push({ message: 'failure' });
  assert.throws(() => verifyReport(global, 'bc', expected), /global Playwright errors/);
});

test('rejects the SAT-3/5-only trial report against the complete five-form matrix', async () => {
  const { readFileSync } = await import('node:fs');
  const report = JSON.parse(readFileSync('/home/june/.cache/sat-forms.RLX9QWBY/m2-try9/try9-sat-pilot/results.json', 'utf8'));
  assert.throws(() => verifyReport(report, 'sat', expectations.sat), /missing case/);
});
