import assert from 'node:assert/strict';
import { appendFileSync, existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { stripVTControlCharacters } from 'node:util';
import { crc32, inflateSync } from 'node:zlib';
import type { CoverageEntry } from '../support/coverage.ts';
import { outDir } from '../support/paths.ts';
import { candidates, ENGINES, expectedRows, screenshotSha256, shotName, SLOTS, type Plan, type Row, type TargetRow } from './plan.ts';
import { checkRun } from './results.ts';

const key = (slot: number, row: TargetRow) => [slot, row.engine, row.viewport, row.item].join('/');
const json = (file: string) => JSON.parse(readFileSync(file, 'utf8'));
function shards<T>(dir: string, pattern: RegExp): T[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter(file => pattern.test(file)).flatMap(file =>
    readFileSync(join(dir, file), 'utf8').split('\n').filter(Boolean).map(line => JSON.parse(line) as T));
}

// Playwright emits non-interlaced 8-bit RGB or RGBA. Validate the full filtered image without
// allocating a second pixel buffer to undo the filters. Bound inflation by the planned viewport.
export function checkPng(bytes: Buffer, viewport: string) {
  if (bytes.length < 45 || bytes.toString('hex', 0, 8) !== '89504e470d0a1a0a') return false;
  const width = bytes.readUInt32BE(16), height = bytes.readUInt32BE(20);
  if (!width || !height || `${width}x${height}` !== viewport || bytes[24] !== 8 ||
      ![2, 6].includes(bytes[25]) || bytes[26] || bytes[27] || bytes[28]) return false;
  const data: Buffer[] = [];
  let previous = '';
  for (let offset = 8; offset + 12 <= bytes.length;) {
    const length = bytes.readUInt32BE(offset);
    const end = offset + 8 + length;
    const type = bytes.toString('latin1', offset + 4, offset + 8);
    if (end + 4 > bytes.length || crc32(bytes.subarray(offset + 4, end)) !== bytes.readUInt32BE(end)) return false;
    if (offset === 8) {
      if (type !== 'IHDR' || length !== 13) return false;
    } else if (type === 'IDAT') {
      if (data.length && previous !== 'IDAT') return false;
      data.push(bytes.subarray(offset + 8, end));
    } else if (type === 'IEND') {
      if (!data.length || length !== 0 || end + 4 !== bytes.length) return false;
      const stride = 1 + width * (bytes[25] === 2 ? 3 : 4);
      try {
        const raw = inflateSync(Buffer.concat(data), { maxOutputLength: stride * height, rejectGarbageAfterEnd: true });
        if (raw.length !== stride * height) return false;
        for (let i = 0; i < raw.length; i += stride) if (raw[i] > 4) return false;
        return true;
      } catch { return false; }
    } else if (!/^[a-z][A-Za-z]{3}$/.test(type)) return false;
    previous = type;
    offset = end + 4;
  }
  return false;
}

function screenshotChecker(read: (file: string) => Buffer) {
  const validated = new Set<string>();
  return (slot: number, target: TargetRow, row: Row) => {
    const file = `screenshots/${target.engine}/${shotName(slot, target)}.png`;
    if (row.screenshot !== file) return 'wrong screenshot path';
    if (!row.screenshotSha256) return 'missing screenshot digest';
    let bytes: Buffer;
    try { bytes = read(file); }
    catch { return 'missing or unreadable screenshot'; }
    // Equal captures can share a successful decode, but every file must match its own row.
    const digest = screenshotSha256(bytes);
    if (digest !== row.screenshotSha256) return 'screenshot digest mismatch';
    const image = target.viewport + '/' + digest;
    if (!validated.has(image) && !checkPng(bytes, target.viewport)) return 'invalid or wrong-size PNG';
    validated.add(image);
  };
}

// Total the expected matrix, not just the rows workers happened to emit. An interrupted run still
// gets a table, with every missing row identified. Diagnostics from failed rows travel with the JSON.
export function reconcile(plan: Plan, observed: Row[], readScreenshot: (file: string) => Buffer) {
  assert.deepEqual(plan.forms.map(f => f.slot), SLOTS);
  const rows: Row[] = [];
  const problems: string[] = [];
  const screenshot = screenshotChecker(readScreenshot);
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
        const problem = screenshot(slot, target, row);
        if (problem) errors.push(problem);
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
  if (plan.qualification) assert(!process.env.CI, 'qualification-only evidence cannot qualify a release');
  if (plan.development) assert(!process.env.CI, 'development evidence cannot qualify a build');
  else assert.deepEqual(plan.candidates, candidates(process.env.APCY_SWEEP_CANDIDATES));
  const observed = shards<Row>(dir, /^rows-\d+\.jsonl$/);
  const { rows, problems } = reconcile(plan, observed, file => readFileSync(join(out, file)));
  // A test may have failed outside capture(), for example the automatic network guard at teardown.
  const resultFile = join(out, 'results.json');
  const results = existsSync(resultFile) ? json(resultFile) : null;
  const coverage = shards<CoverageEntry>(join(out, 'coverage'), /^shard-\d+\.jsonl$/);
  const { assertions, problems: runProblems } = checkRun(plan, results, coverage);
  problems.push(...runProblems);
  const title = plan.qualification ? 'QUALIFICATION ONLY · legacy parity sweep'
    : plan.development ? 'DEVELOPMENT ONLY · fx-full repeated in five slots' : 'Release candidate browser sweep';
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
