#!/usr/bin/env node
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

export function verifyReport(report, label, expected) {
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

function readInput(path, label, expected) {
  let bytes;
  try { bytes = readFileSync(path); } catch { fail(label, 'could not read JSON input'); }
  let report;
  try { report = JSON.parse(bytes.toString('utf8')); } catch { fail(label, 'invalid JSON input'); }
  const verified = verifyReport(report, label, expected);
  return { sha256: createHash('sha256').update(bytes).digest('hex'), ...verified };
}

export function main(args) {
  if (args.length !== 3) throw new Error('usage: node scripts/integrated-results.mjs LEGACY_RESULTS_JSON BC_RESULTS_JSON SAT_RESULTS_JSON');
  const labels = ['legacy', 'bc', 'sat'];
  const inputs = Object.fromEntries(labels.map((label, index) => [label, readInput(args[index], label, expectations[label])]));
  process.stdout.write(`${JSON.stringify({ inputs })}\n`);
}

if (import.meta.main) {
  try { main(process.argv.slice(2)); }
  catch (error) { process.stderr.write(`integrated-results: ${error.message}\n`); process.exitCode = 1; }
}
