import { lstat, mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { validateExamPackageShape } from '../src/content/generated/validators.js';
import { figureSources, semanticProblems } from '../src/content/semantic.ts';
import { findDuplicateKey } from '../src/content/strict-json.ts';
import type { ExamPackage } from '../src/content/types.ts';
import { criterionId } from '../src/engine/criterion.ts';
import { releasedIds, runReleaseTool } from './released.ts';

// Inspect raw JSON and external files before splitting a package into classic scripts.
export async function readPackage(file: string, expectedId?: string) {
  const raw = await readFile(file, 'utf8');
  const duplicate = findDuplicateKey(raw);
  if (duplicate) throw new Error(`${file}: duplicate key ${duplicate.key} at ${duplicate.path}`);
  const pack: unknown = JSON.parse(raw);
  if (!validateExamPackageShape(pack)) {
    throw new Error(`${file}: invalid package ${JSON.stringify(validateExamPackageShape.errors?.[0])}`);
  }
  if (expectedId !== undefined && pack.exam !== expectedId) {
    throw new Error(`${file}: expected exam ${expectedId}, found ${pack.exam}`);
  }
  const [problem] = semanticProblems(pack);
  if (problem) throw new Error(`${file}: ${problem.path} ${problem.reason}`);
  for (const { src } of figureSources(pack)) {
    const path = resolve(dirname(file), src);
    if (!(await lstat(path)).isFile()) throw new Error(`${path}: expected a regular figure file`);
  }
  return pack;
}

export function importCriteria(pack: ExamPackage, release: boolean) {
  const keys = pack.answers.scoring.parts.flatMap(part => part.earn_rules
    .filter(rule => rule.points === 1)
    .map(rule => criterionId(part, rule.id)));
  if (release && pack.section1.questions.length !== 60)
    throw new Error(`${pack.exam}: expected 60 questions`);
  if (release && (keys.length !== 14 || new Set(keys).size !== 14))
    throw new Error(`${pack.exam}: expected 14 distinct one-point FRQ criteria`);
  return keys;
}

// Collect only the referenced SVGs and derive the import metadata from the
// very same packages that the build splits into question and answer scripts.
export async function installedExams(release = false, root = resolve(import.meta.dirname, '../..')) {
  if (!release) return collectExams(['fx-mini', 'fx-full'], resolve(root, 'exams/fixtures'), false);
  const ids = await releasedIds(root);
  if (!ids.length) return collectExams(ids, root, true);
  const staging = await mkdtemp(join(tmpdir(), 'apcy-release-'));
  try {
    await runReleaseTool(root, ids, ['--output', staging]);
    return await collectExams(ids, staging, true);
  } finally {
    await rm(staging, { recursive: true, force: true });
  }
}

export async function desktopExams(root: string, compiled: string) {
  return collectExams(await releasedIds(root), compiled, true);
}

async function collectExams(ids: string[], directory: string, release: boolean) {
  const packages: ExamPackage[] = [];
  const figures = new Map<string, Buffer>();
  const criteria: Record<string, string[]> = {};
  for (const id of ids) {
    const pack = await readPackage(resolve(directory, id, 'package.json'), id);
    criteria[id + ':' + pack.exam_hash] = importCriteria(pack, release);
    for (const { src } of figureSources(pack))
      figures.set(`${id}/${src}`, await readFile(resolve(directory, id, src)));
    packages.push(pack);
  }
  return { packages, figures, define: { __ATTEMPT_CRITERIA__: JSON.stringify(criteria) } };
}
