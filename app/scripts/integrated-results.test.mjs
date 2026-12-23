import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { answer, formPlan } from '../e2e/sweep/plan.ts';
import { pilotRoutes } from '../e2e/support/sat-pilot-ledger.ts';
import { expectations, verifyReport, verifyIdentity, verifyPlanCase, verifyLegacy, verifySatSnapshot } from './integrated-results.mjs';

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

test('rejects a SAT-3/5 subset even with every route and engine on both forms', () => {
  const report = fixture(expectations.sat.filter(([title]) => /^SAT-[35] /.test(title)));
  assert.equal(report.suites[0].specs.length, 8);
  assert.throws(() => verifyReport(report, 'sat', expectations.sat), /missing case/);
});

test('rejects a missing SAT tools case from the integrated matrix', () => {
  const report = fixture(expectations.sat);
  report.suites[0].specs = report.suites[0].specs.filter(spec =>
    spec.title !== 'SAT-1 pilot Math tools: reference, regression, calculator modes and SPR');
  assert.throws(() => verifyReport(report, 'sat', expectations.sat), /missing case SAT-1 pilot Math tools/);
});

const identity = { revision: '1'.repeat(40), manifestSha256: '2'.repeat(64) };
const run = { ...identity, integrated: true, runId: '87aec366-ecbe-4d38-8c92-52d349218ea0' };

test('rejects the right titles from development, unrelated manifests or mixed revisions', () => {
  const report = { ...fixture(expectations.legacy), config: { metadata: run } };
  verifyIdentity(report, run, identity);
  assert.throws(() => verifyIdentity(fixture(expectations.legacy), run, identity));
  for (const patch of [{ integrated: false }, { revision: '3'.repeat(40) },
    { manifestSha256: '4'.repeat(64) }, { runId: 'f'.repeat(36) }]) {
    const other = { ...run, ...patch };
    assert.throws(() => verifyIdentity(report, other, identity));
    assert.throws(() => verifyIdentity({ config: { metadata: other } }, run, identity));
  }
  assert.throws(() => verifyLegacy({ ...run, development: true }, run, []));
  assert.throws(() => verifyLegacy({ ...run, development: false, qualification: true }, run, []));
});

test('requires evidence for the actual BC form, run and engine', () => {
  const plan = { id: 'calculus-bc/may-2027/bc-1', exam_hash: '4'.repeat(64) };
  const project = 'webkit-bc-pilot';
  const timing = { ...run, project, form: 'bc-1', mode: 'timing', planId: plan.id, planHash: plan.exam_hash,
    sectionMinutes: [62, 38, 30, 60], breakMinutes: 10, reloadVerified: true, toolAccessVerified: true };
  const attached = data => ({ name: 'bc-1-timing-coverage-score', contentType: 'application/json',
    body: Buffer.from(JSON.stringify(data)).toString('base64') });
  const verify = files => verifyPlanCase('.', expectations.bc[2][0], files, run, [plan], project);
  verify([attached(timing)]);
  assert.throws(() => verify([]));
  assert.throws(() => verify([attached(timing), attached(timing)]));
  for (const patch of [{ project: 'chromium-bc-pilot' }, { planHash: '5'.repeat(64) }, { revision: '6'.repeat(40) },
    { form: 'bc-2' }, { runId: '7'.repeat(36) }, { breakMinutes: 0 }, { reloadVerified: false }])
    assert.throws(() => verify([attached({ ...timing, ...patch })]));
});

test('a SAT result with the correct plan hash still needs the actual route inventory', () => {
  const plan = { id: 'sat/1/sat-1', exam_hash: 'a'.repeat(64) };
  const project = 'chromium-sat-pilot';
  const proof = { ...run, project, form: 'sat-1', candidateId: plan.id, planHash: plan.exam_hash,
    route: 'lower-lower', presented: Array(98).fill('sat-1-r1-q01') };
  const file = { name: 'sat-1-lower-lower-pilot-evidence', contentType: 'application/json',
    body: Buffer.from(JSON.stringify(proof)).toString('base64') };
  assert.throws(() => verifyPlanCase('.', expectations.sat[0][0], [file], run, [plan], project), /deep-equal/);
});

test('a legacy plan must reproduce each target and tally independently from the packages', () => {
  const candidates = JSON.parse(readFileSync(new URL('../../tests/fixtures/legacy-package-hashes.json', import.meta.url)));
  const legacy = Object.entries(candidates).map(([id, exam_hash]) => ({ id, exam_hash }));
  const packages = legacy.map(({ id, exam_hash }, index) => {
    const questions = Array.from({ length: 60 }, (_, i) => ({ id: `${id}-q${i + 1}` }));
    const keys = questions.map((_, i) => ({ number: i + 1,
      key: answer(index + 1, i + 1 + (i < [18, 18, 16, 14, 12][index] ? 0 : 1)) }));
    return { exam: id, exam_hash, break_minutes: 10, answers: { keys }, section1: { questions },
      section2: { sources: [{ id: 'example' }], parts: [...'ABCDE'].map(part => ({ part })) } };
  });
  const plan = { runId: run.runId, development: false, commit: run.revision, candidates,
    forms: packages.map((pack, i) => formPlan(i + 1, pack)) };
  verifyLegacy(plan, run, legacy, packages);
  for (const patch of [{ items: [] }, { expected: 999 }, { path: 'resume' }]) {
    const bad = structuredClone(plan);
    Object.assign(bad.forms[0], patch);
    assert.throws(() => verifyLegacy(bad, run, legacy, packages), /legacy form inventory/);
  }
});

test('the SAT export must prove completion, timed locks, routing and responses for the selected form', () => {
  const form = 'sat-1';
  const id = 'sat/1/sat-1';
  const planHash = '5'.repeat(64);
  const { name, correct, modules, domains } = pilotRoutes(form)[0];
  const moduleIds = modules.map(m => m.id);
  const state = {
    phase: { kind: 'finished' }, locked: [...moduleIds], visited: [...moduleIds],
    items: Object.fromEntries(modules.flatMap(m => m.items.map(item => [item.id, { response: item.entry }]))),
    times: Object.fromEntries(modules.map(m => [m.id, { used: m.minutes * 60_000, endedBy: 'timeUp' }])),
    routes: {
      r1: { branch: 'lower', rule: { kind: 'min-correct', threshold: 15, v: 1 }, counts: { correct: 14, scorable: 25 } },
      m1: { branch: 'lower', rule: { kind: 'min-correct', threshold: 12, v: 1 }, counts: { correct: 11, scorable: 20 } },
    },
  };
  const proof = { form, route: name, planHash, correct, modules, domains,
    exported: { format: 'apcy-attempt', version: 2, snapshot: { examId: id, examHash: planHash, state } } };
  verifySatSnapshot(proof, id);
  for (const mutate of [
    s => { s.examId = 'fx-full'; }, s => { s.examHash = '0'.repeat(64); },
    s => { s.state.visited = []; }, s => { s.state.locked.pop(); },
    s => { s.state.routes.r1.branch = 'upper'; }, s => { s.state.phase.kind = 'active'; },
    s => { s.state.times.m1.used = 1; }, s => { delete s.state.items['sat-1-r1-q01']; },
  ]) {
    const bad = structuredClone(proof);
    mutate(bad.exported.snapshot);
    assert.throws(() => verifySatSnapshot(bad, id));
  }
});
