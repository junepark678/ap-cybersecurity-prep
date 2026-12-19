import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { findDuplicateKey } from '../../src/content/strict-json.ts';
import type { ExamPackage, ExamQuestions } from '../../src/content/types.ts';
import { readDistCatalogue } from '../support/dist.ts';
import { distDir } from '../support/paths.ts';
import { REQUIRED_VIEWPORTS } from '../viewports.ts';

export const SLOTS = [1, 2, 3, 4, 5] as const;
export const ENGINES = ['chromium-http', 'webkit-http'];
export const VIEWS = [REQUIRED_VIEWPORTS[0], REQUIRED_VIEWPORTS[1]];
export const size = ({ width, height }: typeof VIEWS[number]) => `${width}x${height}`;
export const LETTERS = ['A', 'B', 'C', 'D'] as const;
export const parts = (pack: ExamPackage) => [...new Set(pack.section2.parts.map(p => p.part))];
export const breakPath = (slot: number) => slot % 2 ? 'skip' : 'resume';
// Rotate by form number, independent of catalogue order and the answer key.
export const answer = (slot: number, number: number) => LETTERS[(number + slot - 2) % 4];
export const correct = (slot: number, pack: ExamPackage) =>
  pack.answers.keys.filter(({ number, key }) => answer(slot, number) === key).length;

export function candidates(raw: string | undefined): Record<string, string> {
  assert(raw && raw.trim(), 'APCY_SWEEP_CANDIDATES must supply the five tracker hashes');
  assert(!findDuplicateKey(raw), 'duplicate candidate id');
  const map = JSON.parse(raw);
  assert.deepEqual(Object.keys(map).sort(), SLOTS.map(n => `exam-${n}`), 'expected exam-1 through exam-5');
  const hashes = Object.values(map);
  assert(hashes.every(hash => typeof hash === 'string' && /^[a-f0-9]{64}$/.test(hash)), 'invalid candidate hash');
  assert.equal(new Set(hashes).size, 5, 'expected five distinct candidate hashes');
  return map;
}

export function verifyCandidates(expected: Record<string, string>, packages: ExamPackage[]) {
  assert.deepEqual(packages.map(p => p.exam).sort(), Object.keys(expected).sort(), 'release must contain all five candidates');
  for (const pack of packages) assert.equal(pack.exam_hash, expected[pack.exam], `${pack.exam}: tracker hash mismatch`);
}

// Check the complete data scripts against an independent compilation, including both envelopes.
// No answer key is injected into the page, even in a development rehearsal.
export function verifyBuild(packages: ExamPackage[], dist = distDir()) {
  const catalogue = structuredClone(readDistCatalogue(dist));
  assert.deepEqual(catalogue, packages.map(({ exam: id, title, exam_hash: hash, section1 }, order) => ({
    id, title, hash, order, question_count: section1.questions.length, questions: `exams/${id}.questions.js`, answers: `exams/${id}.answers.js`,
  })), 'catalogue differs from compilation');
  for (const pack of packages) {
    const { answers, ...questions } = pack;
    const id = pack.exam;
    for (const [kind, payload] of Object.entries({ questions, answers })) {
      const self = { APCY_DATA: {} };
      runInNewContext(readFileSync(join(dist, 'exams', `${id}.${kind}.js`), 'utf8'), { self });
      assert.deepEqual(structuredClone(self.APCY_DATA), {
        [`${id}/${kind}`]: { format: 1, kind, exam_id: id, exam_hash: pack.exam_hash, schema_version: pack.schema_version, payload },
      }, `${id}: built ${kind} differ from compilation`);
    }
  }
}

export function targets(pack: ExamQuestions) {
  return [
    ...pack.section1.questions.map(question => ({ kind: 'question' as const, id: question.id, question })),
    ...pack.section2.sources.map(source => ({ kind: 'source' as const, id: source.id, source })),
    ...pack.section2.parts.map(prompt => ({ kind: 'part' as const, id: [prompt.part, prompt.sub].filter(Boolean).join('-'), prompt })),
  ];
}
export type Target = ReturnType<typeof targets>[number];

export function formPlan(slot: number, pack: ExamPackage) {
  assert.equal(pack.section1.questions.length, 60);
  assert.equal(pack.answers.keys.length, 60);
  assert.equal(pack.break_minutes, 10);
  assert.deepEqual(parts(pack), ['A', 'B', 'C', 'D', 'E']);
  assert(pack.section2.sources.length > 0);
  const items = targets(pack).map(({ kind, id }) => `${kind}-${id}`);
  assert.equal(new Set(items).size, items.length);
  return { slot, exam: pack.exam, hash: pack.exam_hash, items, path: breakPath(slot), expected: correct(slot, pack) };
}
export type Form = ReturnType<typeof formPlan>;
export type Plan = {
  runId: string; commit: string; development: boolean; candidates: Record<string, string> | null; forms: Form[];
};
export function expectedRows(form: Form) {
  return ENGINES.flatMap(engine => [
    ...VIEWS.flatMap(view => form.items.map(item => ({ engine, viewport: size(view), item }))),
    { engine, viewport: size(VIEWS[1]), item: 'sitting' },
  ]);
}
export type TargetRow = ReturnType<typeof expectedRows>[number];
export type Row = TargetRow & {
  runId: string; slot: number; exam: string; hash: string; screenshot: string; errors: string[];
  path?: string; score?: number; screenshotCsp?: boolean;
};
export const shotName = (slot: number, row: TargetRow) => `form-${slot}-${row.viewport}-${row.item}`;

// Playwright 1.66 injects a "body {}" stylesheet to synchronize WebKit animations even with
// caret: 'initial'. Account for at most one such rejection during that specific screenshot.
export function screenshotErrors(row: Row, during: string[]) {
  const diagnostic = "console: Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline' does not appear in the style-src directive of the Content Security Policy.";
  const index = during.indexOf(diagnostic);
  if (row.engine === 'webkit-http' && index >= 0) {
    row.screenshotCsp = true;
    during.splice(index, 1);
  }
  row.errors.push(...during);
}
