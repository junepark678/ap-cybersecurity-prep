// Turns $APCY_E2E_OUT/results.json (Playwright's JSON report) into a per-project table for the run summary.
import { appendFileSync } from 'node:fs';
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const out = process.env.APCY_E2E_OUT;
if (!out) throw new Error('APCY_E2E_OUT must name the directory of the run to summarise.');
const results = JSON.parse(await readFile(resolve(out, 'results.json'), 'utf8').catch(() => { throw new Error(`${out}/results.json is missing: the browser run did not finish writing its report.`); }));

const projects = new Map();
const skipped = [];
const engines = new Map();
const walk = suite => {
  for (const spec of suite.specs ?? []) for (const test of spec.tests) {
    const row = projects.get(test.projectName) ?? { passed: 0, failed: 0, skipped: 0, flaky: 0 };
    const status = test.status === 'expected' ? 'passed' : test.status === 'skipped' ? 'skipped' : test.status === 'flaky' ? 'flaky' : 'failed';
    row[status] += 1;
    projects.set(test.projectName, row);
    const engine = test.annotations?.find(item => item.type === 'engine');
    if (engine) engines.set(test.projectName, engine.description);
    const annotation = test.annotations?.find(item => item.type === 'fixme' || item.type === 'skip');
    if (status === 'skipped' && annotation?.description) skipped.push(`${test.projectName}: ${spec.title}: ${annotation.description}`);
  }
  for (const child of suite.suites ?? []) walk(child);
};
for (const suite of results.suites) walk(suite);

const lines = ['## App browser tests', '', '| Project | Passed | Failed | Flaky | Skipped |', '|---|---:|---:|---:|---:|'];
for (const required of ['chromium-http', 'chromium-file', 'webkit-http']) {
  const row = projects.get(required);
  lines.push(row ? `| ${required} | ${row.passed} | ${row.failed} | ${row.flaky} | ${row.skipped} |` : `| ${required} | not run | not run | not run | not run |`);
}
if (engines.size) lines.push('', 'Engines: ' + [...engines].sort().map(([name, engine]) => `${name} ran on ${engine}`).join('; '));
if (skipped.length) lines.push('', 'Skipped with a reason:', ...skipped.map(item => `- ${item}`));
lines.push('', 'Playwright\'s WebKit is never desktop evidence (ADR 0002 section 7).');
const text = `${lines.join('\n')}\n`;
await writeFile(resolve(out, 'summary.md'), text);
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, text);
console.log(text);
const missing = ['chromium-http', 'chromium-file', 'webkit-http'].filter(name => !projects.has(name));
if (missing.length) { console.error(`Required projects did not run: ${missing.join(', ')}`); process.exit(1); }
