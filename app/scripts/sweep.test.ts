import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { deflateSync } from 'node:zlib';
import { pngFromScanlines } from '../desktop-smoke/png-writer.mjs';
import type { JSONReportSpec } from '@playwright/test/reporter';
import { describe, expect, it } from 'vitest';
import type { ExamPackage } from '../src/content/types.ts';
import type { CoverageEntry } from '../e2e/support/coverage.ts';
import { repoRoot } from '../e2e/support/paths.ts';
import {
  SLOTS, VIEWS, answer, candidates, correct, expectedRows, formPlan, integratedCandidates, screenshotErrors, screenshotSha256, shotName,
  size, verifyBuild, verifyCandidates, type Plan, type Row,
} from '../e2e/sweep/plan.ts';
import { checkPng, reconcile } from '../e2e/sweep/report.ts';
import { checkRun } from '../e2e/sweep/results.ts';

const pack: ExamPackage = JSON.parse(readFileSync(join(repoRoot, 'exams/fixtures/fx-full/package.json'), 'utf8'));
const hashes = Object.fromEntries(SLOTS.map(i => [`exam-${i}`, String(i).repeat(64)]));

describe('sweep inputs', () => {
  it('requires all five distinct hashes from outside the build, matched by id even in another catalogue order', () => {
    const expected = candidates(JSON.stringify(hashes));
    const packages = Object.entries(hashes).map(([exam, exam_hash]) => ({ ...pack, exam, exam_hash })).reverse();
    verifyCandidates(expected, packages);
    expect(() => verifyCandidates(expected, [])).toThrow(/all five/);
    expect(() => verifyCandidates(expected, [...packages, pack])).toThrow(/all five/);
    packages[0].exam_hash = packages[1].exam_hash;
    expect(() => verifyCandidates(expected, packages)).toThrow(/exam-5: tracker hash mismatch/);
  });

  it('rejects missing, partial, duplicate, extra and malformed tracker data', () => {
    const raw = JSON.stringify(hashes);
    for (const input of [undefined, '', 'null', '{', '{}', raw.replace('exam-1', 'exam-2'),
      raw.replace('exam-1', 'fx-full'), raw.replace(hashes['exam-3'], hashes['exam-1']),
      raw.replace(hashes['exam-1'], 'invalid'), JSON.stringify({ ...hashes, 'exam-6': 'a'.repeat(64) })])
      expect(() => candidates(input)).toThrow();
  });

  it('accepts a pinned production manifest and rejects malformed revisions or package declarations', () => {
    const legacy = readFileSync(join(repoRoot, 'tests/fixtures/legacy-package-hashes.json'), 'utf8');
    const expected = JSON.parse(legacy);
    const manifest = { schema_version: 1, legacy: Object.entries(expected).map(([id, exam_hash]) => ({ id, exam_hash })) };
    expect(integratedCandidates(JSON.stringify(manifest), legacy, 'a'.repeat(40))).toEqual({
      expected, revision: 'a'.repeat(40),
    });
    for (const revision of [undefined, 'A'.repeat(40), 'a'.repeat(39), 'a'.repeat(41), 'g'.repeat(40)])
      expect(() => integratedCandidates(JSON.stringify(manifest), legacy, revision)).toThrow(/REVISION/);
    expect(() => integratedCandidates('{', legacy, 'a'.repeat(40))).toThrow();
    expect(() => integratedCandidates(JSON.stringify({ legacy: manifest.legacy.slice(1) }), legacy, 'a'.repeat(40))).toThrow(/order/);
    const changed = structuredClone(manifest);
    changed.legacy[0].exam_hash = '0'.repeat(64);
    expect(() => integratedCandidates(JSON.stringify(changed), legacy, 'a'.repeat(40))).toThrow(/pinned legacy/);
  });

  it('rejects a changed built option or key even when the catalogue and envelopes still claim the compiled hash', () => {
    const dist = mkdtempSync(join(tmpdir(), 'sweep-test-'));
    try {
      const dir = join(dist, 'exams');
      mkdirSync(dir);
      const { exam: id, exam_hash: hash, title, answers, ...rest } = pack;
      const questions = { ...rest, exam: id, exam_hash: hash, title };
      const file = (kind: string) => `exams/${id}.${kind}.js`;
      const catalogue = { schema_version: 1, exams: [{ id, hash, title, question_count: 60, order: 0,
        questions: file('questions'), answers: file('answers') }] };
      writeFileSync(join(dir, 'catalog.js'), `self.APCY_DATA = {catalog:${JSON.stringify(catalogue)}}`);
      const emit = (kind: string, payload: unknown) => {
        const data = { format: 1, kind, schema_version: 1, exam_id: id, exam_hash: hash, payload };
        writeFileSync(join(dist, file(kind)), `self.APCY_DATA["${id}/${kind}"] = ${JSON.stringify(data)}`);
      };
      emit('questions', questions);
      emit('answers', answers);
      verifyBuild([pack], dist);
      const altered = structuredClone(questions);
      altered.section1.questions[0].options.A = altered.section1.questions[0].options.B;
      emit('questions', altered);
      expect(() => verifyBuild([pack], dist)).toThrow(/built questions differ/);
      emit('questions', questions);
      emit('answers', { ...answers, keys: [] });
      expect(() => verifyBuild([pack], dist)).toThrow(/built answers differ/);
    } finally { rmSync(dist, { recursive: true, force: true }); }
  });
});

function png(width: number, height: number, compressed = deflateSync(Buffer.alloc(height * (1 + 3 * width)))) {
  return pngFromScanlines(width, height, 3, compressed, { compressed: true });
}

const plan: Plan = { runId: 'test', development: true, commit: 'local', candidates: null, forms: SLOTS.map(n => formPlan(n, pack)) };
const captures = new Map(VIEWS.map(view => [size(view), png(view.width, view.height)]));
const matrix: Row[] = plan.forms.flatMap(({ slot, exam, hash, expected, path }) =>
  expectedRows(plan.forms[slot - 1]).map(row => ({
    ...row, slot, exam, hash, runId: plan.runId, errors: [], screenshot: `screenshots/${row.engine}/${shotName(slot, row)}.png`,
    screenshotSha256: screenshotSha256(captures.get(row.viewport)!),
    ...(row.item === 'sitting' && { score: expected, path }),
  })));
const files = new Map(matrix.map(row => [row.screenshot, captures.get(row.viewport)!]));

describe('sweep evidence', () => {
  it('plans each question, source and subpart twice per engine, and exactly one sitting per engine and form', () => {
    const { rows, problems } = reconcile(plan, matrix, file => files.get(file)!);
    expect(problems).toEqual([]);
    expect(new Set(rows.map(r => r.screenshot)).size).toEqual(1450);
    for (const engine of ['chromium-http', 'webkit-http']) {
      const project = rows.filter(r => r.engine === engine);
      for (const viewport of ['1920x1080', '1366x768']) {
        const items = project.filter(r => r.viewport === viewport).map(r => r.item);
        expect(items.filter(item => item.startsWith('question-'))).toHaveLength(300);
        expect(items.filter(item => item.startsWith('source-'))).toHaveLength(30);
        expect(items.filter(item => item.startsWith('part-'))).toHaveLength(30);
        expect(items).toContain('part-B-i');
        expect(items).toContain('part-B-ii');
      }
      expect(project.filter(r => r.item === 'sitting').map(r => r.path)).toEqual(['skip', 'resume', 'skip', 'resume', 'skip']);
    }
    expect(() => formPlan(1, { ...pack, section1: { ...pack.section1, questions: pack.section1.questions.slice(1) as typeof pack.section1.questions } })).toThrow();
  });

  it('scores by key number and the predetermined pattern, with no dependency on the Results scorer', () => {
    const changed = structuredClone(pack);
    for (const entry of changed.answers.keys) entry.key = answer(2, entry.number);
    changed.answers.keys.reverse();
    expect(correct(2, changed)).toBe(60);
    expect(correct(3, changed)).toBe(0);
    changed.answers.keys[9].key = answer(3, changed.answers.keys[9].number);
    expect(correct(2, changed)).toBe(59);
  });

  it('fails incomplete, stale, duplicate or misattributed evidence and a wrong sitting route or score', () => {
    const rows = structuredClone(matrix);
    rows.shift();
    rows.push(rows[0]);
    rows[1].runId = 'old';
    rows[2].hash = 'wrong';
    rows[3].screenshot = rows[4].screenshot;
    rows[5].errors.push('console error');
    rows[6].engine = 'chromium-file';
    const sittings = rows.filter(row => row.item === 'sitting');
    sittings[0].path = 'resume';
    sittings[1].score = -1;
    const result = reconcile(plan, rows, file => {
      if (file === rows[7].screenshot) throw new Error('missing file');
      return files.get(file)!;
    });
    expect(result.problems).toHaveLength(11);
    expect(result.rows.filter(row => row.errors.length)).toHaveLength(10);
    expect(result.problems.join(' ')).toMatch(/unexpected row .*chromium-file/);
  });

  it('requires valid chunk checksums, complete scanlines and legal filters at the planned dimensions', () => {
    const image = png(1, 1);
    expect(checkPng(image, '1x1')).toBe(true);
    expect(checkPng(image, '1366x768')).toBe(false);
    const corrupt = Buffer.from(image);
    corrupt[corrupt.length - 13] ^= 1;
    for (const invalid of [corrupt, image.subarray(0, -8), Buffer.concat([image, image]), png(1, 1, Buffer.from('bad')),
      ...[[0, 1, 2], [0, 1, 2, 3, 4], [5, 1, 2, 3]].map(row => png(1, 1, deflateSync(Buffer.from(row))))])
      expect(checkPng(invalid, '1x1')).toBe(false);
  });

  it('allows equal captures but rejects swapped bytes, missing digests and PNG shells even with a matching digest', () => {
    const observed = structuredClone(matrix);
    const stored = new Map(files);
    const [first, second, missing, empty, wrongSize] = observed;
    const original = stored.get(first.screenshot)!;
    const pixels = Buffer.alloc(1080 * (1 + 3 * 1920));
    pixels[1] = 255;
    const other = png(1920, 1080, deflateSync(pixels));
    second.screenshotSha256 = screenshotSha256(other);
    stored.set(first.screenshot, other);
    stored.set(second.screenshot, original);
    delete missing.screenshotSha256;
    const shell = Buffer.concat([original.subarray(0, 33), original.subarray(-12)]);
    expect(shell).toHaveLength(45);
    stored.set(empty.screenshot, shell);
    empty.screenshotSha256 = screenshotSha256(shell);
    const small = captures.get('1366x768')!;
    stored.set(wrongSize.screenshot, small);
    wrongSize.screenshotSha256 = screenshotSha256(small);
    const { rows, problems } = reconcile(plan, observed, file => stored.get(file)!);
    expect(problems).toHaveLength(5);
    expect(rows.slice(0, 5).map(row => row.errors)).toEqual([
      ['screenshot digest mismatch'], ['screenshot digest mismatch'], ['missing screenshot digest'],
      ['invalid or wrong-size PNG'], ['invalid or wrong-size PNG'],
    ]);
  });

  it('accounts for only one exact WebKit diagnostic during a screenshot, leaving app errors intact', () => {
    const diagnostic = "console: Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline' does not appear in the style-src directive of the Content Security Policy.";
    const row = { ...matrix[0], errors: [diagnostic] };
    screenshotErrors(row, [diagnostic]);
    expect(row.errors).toEqual([diagnostic, diagnostic]);
    row.engine = 'webkit-http';
    screenshotErrors(row, [diagnostic, 'page: error', diagnostic]);
    expect(row.errors).toEqual([diagnostic, diagnostic, 'page: error', diagnostic]);
  });
});

// Construct the fixture independently of the report's case and assertion planners.
function completeRun() {
  const entries: CoverageEntry[] = [];
  const file = 'sweep/sweep.pw.ts';
  const position = { file, line: 1, column: 1 };
  const spec = (title: string, counts: Record<string, number>): JSONReportSpec => ({
    ...position, title, id: title, tags: [], ok: true,
    tests: ['chromium-http', 'webkit-http'].map(project => {
      for (const [id, count] of Object.entries(counts)) {
        for (let i = 0; i < count; i++)
          entries.push({ runId: plan.runId, scope: 'app', project, test: `${file} > ${title}`, id });
      }
      return { projectName: project, projectId: project, status: 'expected', expectedStatus: 'passed', timeout: 300_000, annotations: [],
        results: [{ retry: 0, status: 'passed', error: undefined, errors: [], workerIndex: 0, parallelIndex: 0,
          duration: 1, startTime: '', stdout: [], stderr: [], attachments: [], annotations: [] }] };
    }),
  });
  const specs = SLOTS.flatMap(slot => [
    ...['1920x1080', '1366x768'].map(view => spec(`form ${slot} sweep ${view}`, {
      'UI-CHOICE-01': 60, 'DEC-55': 6, 'DEC-56': 6, 'UI-FLOW-05': 1, 'UI-BRK-07': 1, 'UI-BRK-08': 1,
    })),
    spec(`form ${slot} timed sitting, ${slot % 2 ? 'skip' : 'resume'}`, {
      'UI-FLOW-05': 1, [slot % 2 ? 'UI-BRK-07' : 'UI-BRK-05']: 1, 'UI-BRK-08': 1, 'UI-FRQ-03': 5, 'UI-FLOW-19': 1,
    }),
  ]);
  const results = { suites: [{ ...position, title: file, specs }], errors: [],
    stats: { expected: 30, skipped: 0, unexpected: 0, flaky: 0, duration: 30, startTime: '' } };
  return { results, entries };
}

describe('sweep run completeness', () => {
  it('requires the planned assertions for each engine, case and requirement', () => {
    const { results, entries } = completeRun();
    expect(checkRun(plan, results, entries).problems).toEqual([]);
    const chromium = entries.filter(entry => entry.project === 'chromium-http');
    const missing = checkRun(plan, results, chromium);
    expect(missing.problems).toContain('assertions webkit-http / sweep/sweep.pw.ts > form 1 sweep 1920x1080 / UI-CHOICE-01: expected 60, found 0');
    expect(missing.assertions).toContainEqual({ id: 'UI-CHOICE-01', counts: [600, 0] });
    const entry = entries.find(e => e.project === 'webkit-http' && e.id === 'DEC-55')!;
    entries.push({ ...entry, runId: 'old' }, { ...entry, scope: 'self-test' });
    entry.test = entry.test.replace('form 1', 'form 2');
    expect(checkRun(plan, results, entries).problems).toEqual([
      expect.stringMatching(/webkit-http .*form 1 .*DEC-55: expected 6, found 5/),
      expect.stringMatching(/webkit-http .*form 2 .*DEC-55: expected 6, found 7/),
    ]);
  });

  it('derives source and prompt counts from each form while counting five response editors', () => {
    const { results, entries } = completeRun();
    const changed = structuredClone(plan);
    changed.forms[0].items.push('source-extra', 'part-C-ii');
    const { problems } = checkRun(changed, results, entries);
    expect(problems).toHaveLength(8);
    for (const problem of problems) expect(problem).toMatch(/form 1 sweep .*DEC-5[56]: expected 7, found 6/);
  });

  it('rejects empty suites, missing projects and duplicate cases despite unchanged passing totals', () => {
    const { results, entries } = completeRun();
    expect(checkRun(plan, { ...results, suites: [] }, entries).problems).toHaveLength(30);
    const tests = results.suites[0].specs[0].tests;
    tests[1] = tests[0];
    expect(checkRun(plan, results, entries).problems).toEqual([
      expect.stringMatching(/duplicate Playwright case chromium-http .*form 1 sweep 1920x1080/),
      expect.stringMatching(/missing Playwright case webkit-http .*form 1 sweep 1920x1080/),
    ]);
  });

  it.each(['missing', 'failed', 'skipped', 'flaky', 'retry', 'error', 'expected failure'])(
    'rejects inconsistent case evidence (%s) even with 30 expected tests', fault => {
      const { results, entries } = completeRun();
      const test = results.suites[0].specs[2].tests[1];
      const attempt = test.results[0];
      if (fault === 'missing') test.results = [];
      if (fault === 'failed') attempt.status = 'failed';
      if (fault === 'skipped') attempt.status = 'skipped';
      if (fault === 'flaky') test.status = 'flaky';
      if (fault === 'retry') test.results.push({ ...attempt, retry: 1 });
      if (fault === 'error') attempt.errors.push({ message: 'teardown failed' });
      if (fault === 'expected failure') test.expectedStatus = 'failed';
      expect(checkRun(plan, results, entries).problems).toEqual([
        expect.stringMatching(/missing or failed Playwright result webkit-http .*form 1 timed sitting, skip/),
      ]);
    });
});
