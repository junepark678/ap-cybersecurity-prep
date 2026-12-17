import assert from 'node:assert/strict';
import { appendFileSync, existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { stripVTControlCharacters } from 'node:util';
import type { CoverageEntry } from '../support/coverage.ts';
import { outDir } from '../support/paths.ts';
import { candidates, ENGINES, expectedRows, shotName, SLOTS, VIEWS, type Plan, type Row, type TargetRow } from './plan.ts';

const key = (slot: number, row: TargetRow) => [slot, row.engine, row.viewport, row.item].join('/');
const json = (file: string) => JSON.parse(readFileSync(file, 'utf8'));
function shards<T>(dir: string, pattern: RegExp): T[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter(file => pattern.test(file)).flatMap(file =>
    readFileSync(join(dir, file), 'utf8').split('\n').filter(Boolean).map(line => JSON.parse(line) as T));
}

export function checkPng(bytes: Buffer, viewport: string) {
  return bytes.length >= 45 && bytes.toString('hex', 0, 8) === '89504e470d0a1a0a' &&
    bytes.toString('ascii', 12, 16) === 'IHDR' && bytes.toString('ascii', bytes.length - 8, bytes.length - 4) === 'IEND' &&
    `${bytes.readUInt32BE(16)}x${bytes.readUInt32BE(20)}` === viewport;
}

// Total the expected matrix, not just the rows workers happened to emit. An interrupted run still
// gets a table, with every missing row identified. Diagnostics from failed rows travel with the JSON.
export function reconcile(plan: Plan, observed: Row[], screenshot: (file: string, viewport: string) => boolean) {
  assert.deepEqual(plan.forms.map(f => f.slot), SLOTS);
  const rows: Row[] = [];
  const problems: string[] = [];
  const index = new Map<string, Row[]>();
  for (const row of observed) {
    const id = key(row.slot, row);
    const entries = index.get(id) ?? [];
    entries.push(row);
    index.set(id, entries);
  }
  for (const form of plan.forms) {
    const { slot, exam, hash } = form;
    assert.equal(exam, plan.development ? 'fx-full' : `exam-${slot}`);
    if (!plan.development) assert.equal(hash, plan.candidates?.[exam], `${exam} hash differs from candidate`);
    for (const target of expectedRows(form)) {
      const id = key(slot, target);
      const matches = index.get(id) ?? [];
      index.delete(id);
      const row = matches[0];
      const errors = row ? [...row.errors] : ['missing row'];
      if (matches.length > 1) errors.push('duplicate row');
      if (row) {
        if (row.runId !== plan.runId || row.exam !== exam || row.hash !== hash) errors.push('wrong run, exam or hash');
        if (target.item === 'sitting' && (row.score !== form.expected || row.path !== form.path))
          errors.push('wrong score or break path');
        const file = `screenshots/${target.engine}/${shotName(slot, target)}.png`;
        if (row.screenshot !== file || !screenshot(file, target.viewport)) errors.push('missing or wrong screenshot');
      }
      rows.push(row ? { ...row, errors } : { ...target, slot, exam, hash, runId: plan.runId, screenshot: '', errors });
      if (errors.length) problems.push(id);
    }
  }
  for (const id of index.keys()) problems.push('unexpected row ' + id);
  return { rows, problems };
}

function report() {
  assert(process.env.APCY_E2E_OUT, 'set APCY_E2E_OUT to the Playwright run directory');
  const out = outDir();
  const dir = join(out, 'sweep');
  const plan: Plan = json(join(dir, 'plan.json'));
  assert.equal(plan.runId, json(join(out, 'run.json')).runId);
  if (plan.development) assert(!process.env.CI, 'development evidence cannot qualify a build');
  else assert.deepEqual(plan.candidates, candidates(process.env.APCY_SWEEP_CANDIDATES));
  const observed = shards<Row>(dir, /^rows-\d+\.jsonl$/);
  const { rows, problems } = reconcile(plan, observed, (file, viewport) => {
    try { return checkPng(readFileSync(join(out, file)), viewport); }
    catch { return false; }
  });
  // A test may have failed outside capture(), for example the automatic network guard at teardown.
  const resultFile = join(out, 'results.json');
  const results = existsSync(resultFile) ? json(resultFile) : null;
  const testCount = ENGINES.length * SLOTS.length * (VIEWS.length + 1);
  if (results?.stats?.expected !== testCount || results.stats.skipped || results.stats.unexpected || results.stats.flaky || results.errors.length)
    problems.push('Playwright run incomplete or failed');
  const coverage = shards<CoverageEntry>(join(out, 'coverage'), /^shard-\d+\.jsonl$/)
    .filter(entry => entry.runId === plan.runId && entry.scope === 'app');
  const assertions = [...new Set(coverage.map(entry => entry.id))].sort().map(id => ({
    id, counts: ENGINES.map(engine => coverage.filter(entry => entry.id === id && entry.project === engine).length),
  }));
  if (!assertions.length) problems.push('missing assertion coverage');
  const title = plan.development ? 'DEVELOPMENT ONLY · fx-full repeated in five slots' : 'Release candidate browser sweep';
  const summary = [`## ${title}`, '', plan.commit, '', 'Native launch and list evidence is separate (#132).', '',
    '| Slot | Exam | Hash | Passed / planned | Break | Expected MCQ |', '|---|---|---|---|---|---|'];
  for (const form of plan.forms) {
    const items = rows.filter(r => r.slot === form.slot);
    const count = items.filter(r => !r.errors.length).length;
    summary.push(`| ${form.slot} | ${form.exam} | ${form.hash} | ${count} / ${items.length} | ${form.path} | ${form.expected}/60 |`);
    const table = [`# ${title}`, '', `Form ${form.slot} · ${form.exam} · ${form.hash}`, '', plan.commit, '',
      '| Engine | Viewport | Item | Check | Screenshot | Break | MCQ / expected |', '|---|---|---|---|---|---|---|'];
    for (const row of items) {
      const details = stripVTControlCharacters(row.errors.join(', ')).replace(/[\r\n|]+/g, ' ').slice(0, 240);
      const link = row.screenshot ? `[PNG](../${row.screenshot})` : 'missing';
      const score = row.item === 'sitting' ? `${row.score ?? 'missing'} / ${form.expected}` : '';
      table.push(`| ${row.engine} | ${row.viewport} | ${row.item} | ${details ? 'FAIL ' + details : 'pass'} | ${link} | ${row.path ?? ''} | ${score} |`);
    }
    writeFileSync(join(dir, `form-${form.slot}.md`), table.join('\n') + '\n');
  }
  summary.push('', `| Assertions | ${ENGINES.join(' | ')} |`, '|---|---|---|',
    ...assertions.map(({ id, counts }) => `| ${id} | ${counts.join(' | ')} |`),
    '', `WebKit screenshot CSP diagnostics recorded separately: ${rows.filter(r => r.screenshotCsp).length}.`,
    '', `${problems.length} problems. See sweep/report.json and the five linked screenshot tables in the artifact.`, '');
  writeFileSync(join(dir, 'report.json'), JSON.stringify({ ...plan, rows, problems }, null, 2));
  writeFileSync(join(dir, 'summary.md'), summary.join('\n'));
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary.join('\n'));
  console.log(summary.join('\n'));
  if (problems.length) process.exitCode = 1;
}

if (import.meta.main) report();
