import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import type { ExamPackage } from '../src/content/types.ts';
import { repoRoot } from '../e2e/support/paths.ts';
import {
  SLOTS, answer, candidates, correct, expectedRows, formPlan, screenshotErrors, shotName, verifyBuild, verifyCandidates,
  type Plan, type Row,
} from '../e2e/sweep/plan.ts';
import { checkPng, reconcile } from '../e2e/sweep/report.ts';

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

const plan: Plan = { runId: 'test', development: true, commit: 'local', candidates: null, forms: SLOTS.map(n => formPlan(n, pack)) };
const matrix: Row[] = plan.forms.flatMap(({ slot, exam, hash, expected, path }) =>
  expectedRows(plan.forms[slot - 1]).map(row => ({
    ...row, slot, exam, hash, runId: plan.runId, errors: [], screenshot: `screenshots/${row.engine}/${shotName(slot, row)}.png`,
    ...(row.item === 'sitting' && { score: expected, path }),
  })));

describe('sweep evidence', () => {
  it('plans each question, source and subpart twice per engine, and exactly one sitting per engine and form', () => {
    const { rows, problems } = reconcile(plan, matrix, () => true);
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
    const result = reconcile(plan, rows, file => file !== rows[7].screenshot);
    expect(result.problems).toHaveLength(11);
    expect(result.rows.filter(row => row.errors.length)).toHaveLength(10);
    expect(result.problems.join(' ')).toMatch(/unexpected row .*chromium-file/);
  });

  it('checks the screenshot format and dimensions', () => {
    const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=', 'base64');
    expect(checkPng(png, '1x1')).toBe(true);
    expect(checkPng(png, '1366x768')).toBe(false);
    expect(checkPng(png.subarray(0, -8), '1x1')).toBe(false);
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
