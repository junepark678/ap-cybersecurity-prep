import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import vm from 'node:vm';
import { distDir, repoRoot } from './paths.ts';

export type FixtureExpectation = { id: string; title: string; hash: string; questionCount: number; questionIds: string[] };
export type DistCatalogueEntry = { id: string; title: string; order: number; hash: string; question_count: number; questions: string; answers: string };

/** ADR 0002 section 7: the desktop smoke lists "8 and 60 questions". The ids and counts are written out so a fixture that changes shape fails here. */
export const FIXTURES: readonly { id: string; questionCount: number }[] = [{ id: 'fx-mini', questionCount: 8 }, { id: 'fx-full', questionCount: 60 }];

/** What a built exam must say, read from the committed synthetic fixture package, not from `dist/`. */
export function readFixture(id: string): FixtureExpectation {
  const source = JSON.parse(readFileSync(join(repoRoot, 'exams', 'fixtures', id, 'package.json'), 'utf8')) as {
    title: string; exam_hash: string; section1: { questions: { id: string }[] };
  };
  return { id, title: source.title, hash: source.exam_hash, questionCount: source.section1.questions.length, questionIds: source.section1.questions.map(question => question.id) };
}

/** Evaluates the built `exams/catalog.js` in an empty sandbox and returns what it registers. */
export function readDistCatalogue(dist = distDir()): DistCatalogueEntry[] {
  const sandbox: Record<string, unknown> = {};
  sandbox.self = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(readFileSync(join(dist, 'exams', 'catalog.js'), 'utf8'), sandbox);
  const catalogue = (sandbox.APCY_DATA as { catalog?: { schema_version: number; exams: DistCatalogueEntry[] } } | undefined)?.catalog;
  if (!catalogue || catalogue.schema_version !== 1) throw new Error('dist/exams/catalog.js did not register a schema_version 1 catalogue');
  return [...catalogue.exams].sort((a, b) => a.order - b.order);
}
