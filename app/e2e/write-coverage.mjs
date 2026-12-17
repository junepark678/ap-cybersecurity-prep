// Builds the requirement-coverage report for the run recorded in $APCY_E2E_OUT. Node runs the .ts support modules directly.
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { citableIds, loadRequirementRecords } from './support/requirements.ts';
import { requirementsDir as defaultRequirementsDir } from './support/paths.ts';

const out = process.env.APCY_E2E_OUT;
if (!out) throw new Error('APCY_E2E_OUT must name the directory of the run to report on.');
const outDirectory = resolve(out);
const run = JSON.parse(await readFile(resolve(outDirectory, 'run.json'), 'utf8').catch(() => { throw new Error(`${outDirectory}/run.json is missing: no browser run wrote to this directory.`); }));

const entries = [];
let staleEntries = 0;
const shardDirectory = resolve(outDirectory, 'coverage');
for (const name of (await readdir(shardDirectory).catch(() => [])).sort()) {
  for (const line of (await readFile(resolve(shardDirectory, name), 'utf8')).split('\n').filter(Boolean)) {
    const entry = JSON.parse(line);
    if (entry.runId === run.runId) entries.push(entry); else staleEntries += 1;
  }
}

const requirementsDir = defaultRequirementsDir();
const defined = loadRequirementRecords(requirementsDir);
const appEntries = entries.filter(entry => entry.scope === 'app');
const requirements = defined.map(record => {
  const hits = appEntries.filter(entry => entry.id === record.id);
  return { id: record.id, source: record.source, measurable: Boolean(record.requirement), assertions: hits.length, projects: [...new Set(hits.map(hit => hit.project))].sort() };
});
const definedIds = citableIds(requirementsDir);
const cited = [...new Set(appEntries.map(entry => entry.id).filter(id => /^(DEC-\d+|R\d+)$/.test(id)))].sort();
const report = {
  runId: run.runId,
  generatedAt: new Date().toISOString(),
  requirementsDir,
  note: 'Assertions are recorded by expectBox, expectStyle, expectPixel and checkRequirement against the requirements in requirementsDir; DEC and R ids are decisions and rulings of its decisions.md.',
  definedRequirements: requirements.length,
  assertedRequirements: requirements.filter(item => item.assertions > 0).length,
  unassertedIds: requirements.filter(item => item.assertions === 0).map(item => item.id),
  assertedIdsNotDefined: [...new Set(appEntries.map(entry => entry.id).filter(id => !definedIds.has(id)))].sort(),
  decisionsAndRulingsChecked: cited,
  requirements,
  selfTest: { assertions: entries.filter(entry => entry.scope === 'self-test').length, ids: [...new Set(entries.filter(entry => entry.scope === 'self-test').map(entry => entry.id))].sort() },
  ignoredEntriesFromOtherRuns: staleEntries,
};
await mkdir(outDirectory, { recursive: true });
await writeFile(resolve(outDirectory, 'requirement-coverage.json'), `${JSON.stringify(report, null, 2)}\n`);
console.log(`requirement coverage: ${report.assertedRequirements}/${report.definedRequirements} defined requirements asserted; ${report.selfTest.assertions} self-test assertions; ${staleEntries} entries from other runs ignored`);
