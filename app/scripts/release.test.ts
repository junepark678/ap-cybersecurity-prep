import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, expect, it } from 'vitest';
import { readCatalogue } from '../src/content/exam-catalogue';
import { createExamDataLoader, scriptSource } from '../src/content/loader';
import { entryFor } from '../src/content/test-support';
import { importCriteria, installedExams } from './read-package.ts';
import { releasedIds, runReleaseTool } from './released.ts';

const app = resolve(import.meta.dirname, '..');
const root = mkdtempSync(join(tmpdir(), 'synthetic release ü-'));
const ids = ['exam-3', 'exam-1', 'exam-4', 'exam-2', 'exam-5'];
const manifest = 'exams/released.yaml';
const put = (file: string, data: string) => {
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, data);
};
const json = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
const list = (dir: string) => readdirSync(dir, { recursive: true, withFileTypes: true })
  .filter(file => file.isFile()).map(file => relative(dir, join(file.parentPath, file.name))).sort();
const hashes = (dir: string) => Object.fromEntries(list(dir).map(file =>
  [file, createHash('sha256').update(readFileSync(join(dir, file))).digest('hex')]));

afterAll(() => rmSync(root, { recursive: true, force: true }));

// No alternate production manifest flag. Run the real build from a temporary
// app directory. Only code and dependencies are shared with the checkout.
function runBuild(repo: string, out: string, env: NodeJS.ProcessEnv = {}) {
  const cwd = join(repo, 'app');
  mkdirSync(cwd, { recursive: true });
  for (const name of ['src', 'node_modules']) symlinkSync(join(app, name), join(cwd, name), 'junction');
  for (const file of ['index.html', 'package.json']) copyFileSync(join(app, file), join(cwd, file));
  return spawnSync(process.execPath, [join(app, 'scripts/build-legacy-fixture.mjs')], {
    cwd, encoding: 'utf8', env: { ...process.env, ...env, APCY_BUILD_OUT: out, APCY_RUST_NOTICES: join(root, 'notices.txt') }
  });
}

it('does not expose the fixture runner as a release switch', () => {
  const run = spawnSync(process.execPath, [join(app, 'scripts/build.mjs'), '--release', '--isolated-test-runner'], { encoding: 'utf8' });
  expect(run.status).not.toBe(0);
  expect(run.stderr).toContain('usage: node scripts/build.mjs [--release]');
});

function build(repo: string, out: string) {
  const result = runBuild(repo, out);
  expect(result.status, result.stderr).toBe(0);
  expect(result.stdout).toMatch(/dist\/ \d+ bytes/);
  execFileSync(process.execPath, [join(app, 'scripts/check-no-python.mjs'), out]);
  expect(readFileSync(join(out, 'THIRD-PARTY-LICENSES.txt'), 'utf8')).toMatch(/Synthetic native licence\n$/);
  const code = readFileSync(join(out, 'app.js'), 'utf8');
  expect(code).toContain('Synthetic native licence');
  expect(code).not.toMatch(/fx-(mini|full)|FakeClock|advanceExamClock|seedSitting|sessionFixtures|__APCY_(?:CLOCK|TEST|DEBUG|E2E)|debugShortcut|__playwright/i);
}

function repository(name: string) {
  const repo = join(root, name);
  cpSync(join(root, 'base'), repo, { recursive: true });
  return repo;
}

// The sole source of records is the synthetic development fixture. Rename ids,
// paths and labels in the private copy and give every form a different hash.
function records(repo: string, id: string) {
  const source = join(app, '../exams/fixtures/fx-full');
  const rename = (value: string) => value.replace(/fx-full/g, id).replace(/fx-flow/g, 'flow')
    .replace(/fixture/gi, 'synthetic').replace('synthetic exam, full', 'Synthetic ' + id);
  for (const file of list(source)) {
    if (file === 'package.json') continue;
    put(join(repo, 'exams', id, rename(file)), rename(readFileSync(join(source, file), 'utf8')));
  }
  put(join(repo, 'exams', id, 'package.json'), 'stale copy, must never be read');
  put(join(repo, 'exams', id, 'figures/unused.py'), '#!/usr/bin/python');
}

beforeAll(() => {
  const repo = join(root, 'base');
  put(join(root, 'notices.txt'), 'Synthetic native licence\n');
  put(join(repo, manifest), JSON.stringify({ exams: ids }));
  put(join(repo, 'report.md'), 'Synthetic data for build tests only.');
  const rounds = ['astra', 'opus', 'fable'].map(stage => ({
    stage, date: '2026-12-17', reviewer_model: 'synthetic', findings: [], report: 'report.md'
  }));
  const scores = Object.fromEntries([...'123456789', 'overall'].map(key => [key, 100]));
  const exams = ids.map(exam => {
    records(repo, exam);
    const dir = join(root, 'expected', exam);
    execFileSync(process.env.UV_BIN ?? 'uv', ['run', '--locked', 'apcy', 'compile', join(repo, 'exams', exam), '-o', dir],
      { cwd: resolve(app, '..') });
    const { exam_hash, items, frq_hash } = json(join(dir, 'hashes.json'));
    const covered_items = [...items, { id: 'frq', hash: frq_hash }].map(({ id, hash }) => ({ id, hash, full_solve: true }));
    const pages = exam === ids[0] ? [{ document: 'section-i.pdf', page: 1, sha256: 'a'.repeat(64) }] : undefined;
    if (pages) {
      const pdf = join(repo, 'build', exam, 'pdf');
      put(join(pdf, 'pages.json'), JSON.stringify({ pages }));
      copyFileSync(join(dir, 'key.csv'), join(pdf, 'key.csv'));
    }
    put(join(repo, 'reviews', exam, 'ledger.yaml'), JSON.stringify({
      exam, rounds: rounds.map(row => ({ ...row, exam_hash, scores, covered_items, pages }))
    }));
    return { exam, exam_hash };
  });
  put(join(repo, 'reviews/batch/ledger.yaml'), JSON.stringify({
    rounds: rounds.map(row => ({ ...row, exams, scores: { diversity: 100, overall: 100 } }))
  }));
}, 60_000);

it('registers an empty catalogue without records, ledgers or a compiler invocation', () => {
  const repo = join(root, 'empty');
  put(join(repo, manifest), 'exams: []\n');
  const out = join(repo, 'dist');
  put(join(out, 'exams/stale.questions.js'), 'stale');
  build(repo, out);
  expect(list(join(out, 'exams'))).toEqual(['catalog.js']);
  const self = { APCY_DATA: {} };
  runInNewContext(readFileSync(join(out, 'exams/catalog.js'), 'utf8'), { self });
  expect(self.APCY_DATA).toEqual({ catalog: { schema_version: 1, exams: [] } });
}, 30_000);

it('fails closed on a missing, malformed, duplicate, fixture or non-canonical manifest', async () => {
  const repo = join(root, 'malformed');
  await expect(releasedIds(repo)).rejects.toThrow(/ENOENT/);
  for (const source of ['', '[]', 'exams: null', 'exams: [', 'exams: []\nextra: true', 'exams: []\nexams: []',
    'exams: [exam-3, exam-3]', 'exams: [fx-full]', 'exams: [../exam-1]', 'exams: [exam-6]', 'exams: [1]']) {
    put(join(repo, manifest), source);
    await expect(releasedIds(repo), source).rejects.toThrow();
  }
});

it('builds exactly the selected scripts and referenced figures, byte-identically, in manifest order', async () => {
  const first = repository('first');
  const out = join(first, 'dist');
  const second = repository('second');
  expect(await runReleaseTool(first, ids, ['--renders'])).toBe(ids[0]);
  build(first, out);
  build(second, join(second, 'dist'));
  expect(hashes(out)).toEqual(hashes(join(second, 'dist')));
  const expected = ['catalog.js', ...ids.flatMap(id => [id + '.questions.js', id + '.answers.js', join(id, 'figures/flow.svg')])];
  expect(list(join(out, 'exams'))).toEqual(expected.sort());

  const registry: Record<string, unknown> = {};
  const inject = async (file: string) => {
    runInNewContext(readFileSync(join(out, file), 'utf8'), { self: { APCY_DATA: registry } });
  };
  await inject('exams/catalog.js');
  const catalogue = readCatalogue(registry.catalog);
  if (!catalogue.ok) throw new Error(JSON.stringify(catalogue.problems));
  expect(catalogue.exams.map(entry => entry.id)).toEqual(ids);
  const loader = createExamDataLoader(scriptSource({ registry, inject }));
  for (const [order, entry] of catalogue.exams.entries()) {
    const compiled = join(root, 'expected', entry.id);
    const pack = json(join(compiled, 'package.json'));
    expect(entry).toEqual({ ...entryFor(pack), order });
    expect(entry.question_count).toBe(60);
    const questions = await loader.questions(entry);
    expect(questions).not.toHaveProperty('answers');
    expect(registry).not.toHaveProperty(entry.id + '/answers');
    const answers = await loader.answers(entry);
    expect({ ...questions, answers }).toEqual(pack);
    expect(answers.scoring.parts.flatMap(part => part.earn_rules.filter(rule => rule.points === 1))).toHaveLength(14);
    expect(readFileSync(join(out, 'exams', entry.id, 'figures/flow.svg'))).toEqual(readFileSync(join(compiled, 'figures/flow.svg')));
  }
}, 120_000);

it('derives import criteria only for selected forms and hashes', async () => {
  const repo = repository('selection');
  put(join(repo, manifest), 'exams: [exam-3]\n');
  const { packages, define } = await installedExams(true, repo);
  expect(packages.map(pack => pack.exam)).toEqual(['exam-3']);
  const criteria = JSON.parse(define.__ATTEMPT_CRITERIA__);
  expect(Object.keys(criteria)).toEqual(['exam-3:' + packages[0].exam_hash]);
  expect(Object.values(criteria)[0]).toHaveLength(14);
}, 60_000);

it('requires exactly 60 questions and 14 distinct one-point criteria in a release', () => {
  const pack = json(join(root, 'expected', ids[0], 'package.json'));
  const question = pack.section1.questions.pop();
  expect(() => importCriteria(pack, true)).toThrow(/60 questions/);
  pack.section1.questions.push(question);
  const rules = pack.answers.scoring.parts[0].earn_rules;
  rules[0].points = 0;
  expect(() => importCriteria(pack, true)).toThrow(/14 distinct/);
  rules[0] = rules[1];
  expect(() => importCriteria(pack, true)).toThrow(/14 distinct/);
});

it('recompiles changed records and rejects the old ledger hash even with an earlier build present', () => {
  const repo = repository('stale-hash');
  cpSync(join(root, 'expected', ids[0]), join(repo, 'build', ids[0]), { recursive: true });
  const item = join(repo, 'exams', ids[0], 'items/q01.yaml');
  put(item, readFileSync(item, 'utf8').replace('Placeholder stem', 'Different stem'));
  const out = join(repo, 'dist');
  const result = runBuild(repo, out);
  expect(result.status).not.toBe(0);
  expect(result.stderr).toMatch(/ledger hash mismatch/);
  expect(existsSync(out)).toBe(false);
}, 30_000);

it.each([
  ['missing-stage', ids[0], (rounds: any[]) => rounds.pop(), /missing fable approval/],
  ['open-finding', ids[0], (rounds: any[]) => rounds[2].findings.push({ id: 'x', status: 'open' }), /council clearance required/],
  ['missing-solve', ids[0], (rounds: any[]) => rounds[0].covered_items.pop(), /no full solve/],
  ['reopened', ids[0], (rounds: any[]) => rounds.push({ ...rounds[2], scores: { ...rounds[2].scores, '9': 99, overall: 99 } }), /council clearance required/],
  ['stale-batch', 'batch', (rounds: any[]) => { for (const row of rounds) row.exams[0].exam_hash = '0'.repeat(64); }, /needs astra approval/],
  ['reopened-batch', 'batch', (rounds: any[]) => rounds.push({ ...rounds[2], scores: { diversity: 99, overall: 99 } }), /missing fable clearance/],
  ['incomplete-batch', 'batch', (rounds: any[]) => rounds.pop(), /missing fable clearance/]
] as const)('refuses %s', async (name, exam, edit, error) => {
  const repo = repository(name);
  const path = join(repo, 'reviews', exam, 'ledger.yaml');
  const ledger = json(path);
  edit(ledger.rounds);
  put(path, JSON.stringify(ledger));
  await expect(installedExams(true, repo)).rejects.toThrow(error);
}, 60_000);

it('rejects an approved historical batch after one form is revised and approved again', async () => {
  const repo = repository('historical');
  const oldHash = '0'.repeat(64);
  const examFile = join(repo, 'reviews', ids[0], 'ledger.yaml');
  const ledger = json(examFile);
  ledger.rounds.unshift(...ledger.rounds.map((row: object) => ({ ...row, exam_hash: oldHash })));
  put(examFile, JSON.stringify(ledger));
  const batchFile = join(repo, 'reviews/batch/ledger.yaml');
  const batch = json(batchFile);
  for (const round of batch.rounds) round.exams[0].exam_hash = oldHash;
  put(batchFile, JSON.stringify(batch));
  await expect(installedExams(true, repo)).rejects.toThrow(/batch: astra exam hashes differ/);
}, 60_000);

it('preserves the current render requirement when the compiler uses a temporary directory', async () => {
  const repo = repository('stale-render');
  put(join(repo, 'build', ids[0], 'pdf/key.csv'), 'stale rendered key');
  await expect(installedExams(true, repo)).rejects.toThrow(/council clearance required/);
}, 30_000);

it('rejects a linked figure directory before compile can follow it', async () => {
  const repo = repository('link');
  const figures = join(repo, 'exams', ids[0], 'figures');
  rmSync(figures, { recursive: true });
  symlinkSync(join(root, 'expected', ids[0], 'figures'), figures, 'junction');
  await expect(installedExams(true, repo)).rejects.toThrow(/symlink in canonical exam/);
}, 30_000);

it('runs the council check even when the old desktop handoff variable points to valid packages', () => {
  const repo = repository('stale-desktop-packages');
  rmSync(join(repo, 'reviews', ids[0], 'ledger.yaml'));
  const out = join(repo, 'dist');
  const result = runBuild(repo, out, { APCY_RELEASE_PACKAGES: join(root, 'expected') });
  expect(result.status).not.toBe(0);
  expect(result.stderr).toMatch(/missing astra approval or ledger hash mismatch/);
  expect(existsSync(out)).toBe(false);
}, 60_000);
