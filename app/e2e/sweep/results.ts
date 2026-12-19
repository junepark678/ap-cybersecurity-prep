import type { JSONReport, JSONReportSpec, JSONReportSuite } from '@playwright/test/reporter';
import type { CoverageEntry } from '../support/coverage.ts';
import { ENGINES, expectedCases, type Plan } from './plan.ts';

const file = 'sweep/sweep.pw.ts';
const caseKey = (project: string, test: string) => `${project} / ${test.replace(/\\/g, '/')}`;

function specs(suites: JSONReportSuite[]): JSONReportSpec[] {
  return suites.flatMap(suite => [...(suite.specs ?? []), ...specs(suite.suites ?? [])]);
}

export function checkRun(plan: Plan, results: Omit<JSONReport, 'config'> | null, entries: CoverageEntry[]) {
  const cases = expectedCases(plan);
  const problems: string[] = [];
  const pending = new Set<string>();
  const expected = new Map<string, number>();
  const ids = new Set<string>();
  for (const { engine, title, assertions } of cases) {
    const key = caseKey(engine, `${file} > ${title}`);
    pending.add(key);
    for (const [id, count] of Object.entries(assertions)) {
      ids.add(id);
      expected.set(`${key} / ${id}`, count);
    }
  }

  // The JSON reporter merges tests from both projects under one spec. Verify each attempt
  // independently of the aggregate stats, including failures after the last screenshot.
  const stats = results?.stats;
  if (stats?.expected !== cases.length || stats.skipped !== 0 || stats.unexpected !== 0 || stats.flaky !== 0 ||
      results?.errors?.length !== 0) problems.push('Playwright run incomplete or failed');
  for (const spec of specs(results?.suites ?? [])) {
    if (!spec.ok) problems.push('failed Playwright spec ' + spec.title);
    for (const test of spec.tests ?? []) {
      const key = caseKey(test.projectName, `${spec.file} > ${spec.title}`);
      if (!pending.delete(key)) problems.push('unexpected or duplicate Playwright case ' + key);
      const result = test.results?.[0];
      if (test.projectId !== test.projectName || test.expectedStatus !== 'passed' || test.status !== 'expected' ||
          test.results?.length !== 1 || result?.retry !== 0 || result.status !== 'passed' || result.error || result.errors?.length !== 0)
        problems.push('missing or failed Playwright result ' + key);
    }
  }
  for (const key of pending) problems.push('missing Playwright case ' + key);

  // Keep counts by project, test and requirement so another visit cannot mask a missing check.
  const coverage = entries.filter(entry => entry.runId === plan.runId && entry.scope === 'app');
  const actual = new Map<string, number>();
  for (const { project, test, id } of coverage) {
    ids.add(id);
    const key = `${caseKey(project, test)} / ${id}`;
    actual.set(key, (actual.get(key) ?? 0) + 1);
  }
  for (const [key, count] of expected) {
    const seen = actual.get(key) ?? 0;
    if (seen !== count) problems.push(`assertions ${key}: expected ${count}, found ${seen}`);
    actual.delete(key);
  }
  for (const key of actual.keys()) problems.push('unexpected assertion ' + key);
  const assertions = [...ids].sort().map(id => ({
    id, counts: ENGINES.map(engine => coverage.filter(entry => entry.id === id && entry.project === engine).length),
  }));
  return { assertions, problems };
}
