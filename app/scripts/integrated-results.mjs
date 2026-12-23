#!/usr/bin/env node
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { join, resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const LEGACY_PROJECTS = ['chromium-http', 'webkit-http'];
const BC_PROJECTS = ['chromium-bc-pilot', 'webkit-bc-pilot'];
const SAT_PROJECTS = ['chromium-sat-pilot', 'chromium-file-sat-pilot', 'webkit-sat-pilot'];
const routes = ['lower-lower', 'lower-upper', 'upper-lower', 'upper-upper'];

export const expectations = {
  legacy: [1, 2, 3, 4, 5].flatMap(form => [
    `form ${form} sweep 1920x1080`, `form ${form} sweep 1366x768`,
    `form ${form} timed sitting, ${form % 2 ? 'skip' : 'resume'}`,
  ]).map(title => [title, LEGACY_PROJECTS]),
  bc: [
    ['bc-1 exported attempt rejects a damaged file and recovers in a clean context', BC_PROJECTS],
    ...[1, 2, 3, 4, 5].flatMap(form => [
      [`bc-${form} full sitting: every item, frozen-key tally, FRQ marks, tools, save and score`, BC_PROJECTS],
      [`bc-${form} simulated timing: limits, sleep recovery, return after reload, and locked tools`, BC_PROJECTS],
    ]),
  ],
  sat: [1, 2, 3, 4, 5].flatMap(form => [
    ...routes.map(route => [
      `SAT-${form} pilot ${route}: timed adaptive sitting and complete results`, SAT_PROJECTS,
    ]),
    ...(form === 1 ? [['SAT-1 pilot Math tools: reference, regression, calculator modes and SPR', SAT_PROJECTS]] : []),
  ]),
};

function fail(label, message) { throw new Error(`${label}: ${message}`); }

export function verifyReport(report, label, expected, checkEvidence) {
  if (!report || typeof report !== 'object' || !Array.isArray(report.suites)) fail(label, 'invalid Playwright JSON report');
  if (!Array.isArray(report.errors) || report.errors.length !== 0) fail(label, 'global Playwright errors present');
  const wanted = new Map(expected.map(([title, projects]) => [title, new Set(projects)]));
  const seen = new Set();
  let durationMs = 0;
  function walk(suite) {
    if (!suite || typeof suite !== 'object') fail(label, 'malformed suite');
    for (const spec of suite.specs ?? []) {
      const projects = wanted.get(spec.title);
      if (!projects) fail(label, `unexpected title ${String(spec.title)}`);
      for (const test of spec.tests ?? []) {
        const project = test.projectName;
        const key = `${spec.title}\0${project}`;
        if (!projects.has(project)) fail(label, `unexpected project ${String(project)} for ${spec.title}`);
        if (seen.has(key)) fail(label, `duplicate case ${spec.title} / ${project}`);
        seen.add(key);
        if (test.expectedStatus !== 'passed' || test.status !== 'expected') fail(label, `non-pass status for ${spec.title} / ${project}`);
        if (!Array.isArray(test.results) || test.results.length !== 1) fail(label, `missing or repeated attempts for ${spec.title} / ${project}`);
        const attempt = test.results[0];
        if (attempt.status !== 'passed') fail(label, `non-pass attempt for ${spec.title} / ${project}`);
        if (attempt.retry !== 0) fail(label, `retried or flaky attempt for ${spec.title} / ${project}`);
        if (!Array.isArray(attempt.errors) || attempt.errors.length !== 0) fail(label, `attempt errors for ${spec.title} / ${project}`);
        if (!Number.isFinite(attempt.duration) || attempt.duration < 0) fail(label, `invalid timing for ${spec.title} / ${project}`);
        checkEvidence?.(spec.title, attempt.attachments ?? [], project);
        durationMs += attempt.duration;
      }
    }
    for (const child of suite.suites ?? []) walk(child);
  }
  for (const suite of report.suites) walk(suite);
  for (const [title, projects] of wanted) for (const project of projects) {
    if (!seen.has(`${title}\0${project}`)) fail(label, `missing case ${title} / ${project}`);
  }
  return { cases: seen.size, durationMs };
}

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const readJson = file => JSON.parse(readFileSync(file, 'utf8'));

export function verifyIdentity(report, run, identity) {
  assert.match(run.runId, /^[a-f0-9-]{36}$/);
  const expected = { integrated: true, runId: run.runId, ...identity };
  for (const [key, value] of Object.entries(expected)) {
    assert.equal(run[key], value, `wrong run ${key}`);
    assert.equal(report.config?.metadata?.[key], value, `wrong Playwright ${key}`);
  }
}

export function verifyLegacy(plan, run, legacy) {
  assert.equal(plan.development, false);
  assert(!plan.qualification, 'qualification-only sweep');
  assert.equal(plan.runId, run.runId);
  assert.equal(plan.commit, run.revision);
  const expected = readJson(join(import.meta.dirname, '../../tests/fixtures/legacy-package-hashes.json'));
  assert.deepEqual(legacy, Object.entries(expected).map(([id, exam_hash]) => ({ id, exam_hash })));
  assert.deepEqual(plan.candidates, expected);
  assert.deepEqual(plan.forms.map(f => [f.exam, f.hash]), Object.entries(expected));
}

function attachment(directory, attachments, name) {
  const matches = attachments.filter(a => a.name === name && a.contentType === 'application/json');
  assert.equal(matches.length, 1, `expected one ${name} attachment`);
  const [file] = matches;
  if (typeof file.body === 'string') return JSON.parse(Buffer.from(file.body, 'base64').toString('utf8'));
  // The test container writes under /proof, mounted at the suite directory.
  assert.match(file.path, /^\/proof\/test-results\/[\w.-]+\/attachments\/[\w.-]+\.json$/);
  assert(!file.path.split('/').includes('..'));
  return readJson(join(directory, file.path.slice('/proof/'.length)));
}

function items(form, modules) {
  return modules.flatMap(([id, count]) => Array.from({ length: count }, (_, i) =>
    `${form}-${id}-q${String(i + 1).padStart(2, '0')}`));
}

export function verifyPlanCase(directory, title, attachments, run, plans, project) {
  const form = title.split(' ')[0].toLowerCase();
  const sat = form.startsWith('sat-');
  const id = (sat ? 'sat/1/' : 'calculus-bc/may-2027/') + form;
  const matches = plans.filter(p => p.id === id);
  assert.equal(matches.length, 1);
  assert.match(matches[0].exam_hash, /^[0-9a-f]{64}$/);
  const route = title.split(' ')[2].replace(':', '');
  const mode = title.includes('simulated timing') ? 'timing' : title.includes('exported attempt') ? 'recovery' : 'integrated';
  const name = sat ? (route === 'Math' ? 'sat-1-tools' : `${form}-${route}-pilot-evidence`) : `${form}-${mode}-coverage-score`;
  const proof = attachment(directory, attachments, name);
  assert.equal(proof.form, form);
  assert.equal(proof.project, project);
  for (const field of ['revision', 'integrated', 'runId', 'manifestSha256'])
    assert.equal(proof[field], run[field], `wrong attachment ${field}`);
  assert.equal(sat ? proof.candidateId : proof.planId, id);
  assert.equal(proof.planHash, matches[0].exam_hash);
  if (sat) {
    if (route === 'Math') return assert.equal(proof.predicted, 25.5);
    const [reading, math] = route.split('-');
    const expected = items(form, [['r1', 27], [`r2-${reading}`, 27], ['m1', 22], [`m2-${math}`, 22]]);
    assert.equal(proof.route, route);
    assert.deepEqual(proof.presented, expected);
    assert.deepEqual(proof.reviewed, expected);
    assert.equal(proof.exported.examId, id);
    assert.equal(proof.exported.examHash, proof.planHash);
    return;
  }
  assert.equal(proof.mode, mode);
  if (mode === 'timing') {
    assert.deepEqual(proof.sectionMinutes, [62, 38, 30, 60]);
    assert.equal(proof.breakMinutes, 10);
    assert.equal(proof.reloadVerified, true);
    assert.equal(proof.toolAccessVerified, true);
  } else if (mode === 'recovery') {
    assert.equal(proof.rejectedMalformed, true);
    assert.equal(proof.restored, true);
  } else {
    assert.deepEqual(proof.itemIds, items(form, [['mcq-a', 29], ['mcq-b', 13], ['frq-a', 2], ['frq-b', 4]]));
    assert.equal(proof.itemCount, 48);
    assert.deepEqual(proof.frozenKeyCounts, { correct: 42, total: 42 });
    assert.equal(proof.frqCriteriaMarked, 54);
    assert.equal(proof.earlyAnswerRequests, 0);
    assert.equal(proof.composite, '100.0%');
  }
}

export function main(args) {
  if (args.length !== 1) throw new Error('usage: node scripts/integrated-results.mjs CANDIDATE_DIRECTORY');
  const root = resolve(args[0]);
  const bytes = readFileSync(join(root, 'candidate.json'));
  const manifest = JSON.parse(bytes.toString('utf8'));
  assert.equal(manifest.schema_version, 1);
  assert.equal(manifest.plans.length, 10);
  const revision = readFileSync(join(root, 'index'), 'utf8').trim();
  assert.match(revision, /^[0-9a-f]{40}$/);
  const identity = { revision, manifestSha256: digest(bytes) };
  const inputs = {};
  for (const [label, folder] of Object.entries({ legacy: 'sweep', bc: 'bc-pilot', sat: 'sat-pilot' })) {
    const directory = join(root, folder);
    const run = readJson(join(directory, 'run.json'));
    const data = readFileSync(join(directory, 'results.json'));
    const report = JSON.parse(data.toString('utf8'));
    verifyIdentity(report, run, identity);
    if (label === 'legacy') {
      const plan = readJson(join(directory, 'sweep/plan.json'));
      verifyLegacy(plan, run, manifest.legacy);
      // Reconcile actual screenshots, scores, break paths and assertion coverage with the plan.
      execFileSync(process.execPath, [join(import.meta.dirname, '../e2e/sweep/report.ts')], {
        env: { ...process.env, APCY_E2E_OUT: directory, APCY_SWEEP_CANDIDATES: JSON.stringify(plan.candidates) },
      });
    }
    const check = label === 'legacy' ? undefined :
      (title, files, project) => verifyPlanCase(directory, title, files, run, manifest.plans, project);
    inputs[label] = { sha256: digest(data), ...verifyReport(report, label, expectations[label], check) };
  }
  process.stdout.write(`${JSON.stringify({ ...identity, inputs })}\n`);
}

if (import.meta.main) {
  try { main(process.argv.slice(2)); }
  catch (error) { process.stderr.write(`integrated-results: ${error.message}\n`); process.exitCode = 1; }
}
