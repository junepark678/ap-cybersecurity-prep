import { lstat, readFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { validateExamPackageShape } from '../src/content/generated/validators.js';
import { figureSources, semanticProblems } from '../src/content/semantic.ts';
import { findDuplicateKey } from '../src/content/strict-json.ts';
import { criterionId } from '../src/engine/criterion.ts';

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

// #96 supplies the release manifest. Derive import metadata from exactly
// the validated packages that the build splits into the two exam scripts.
export async function installedExams(release = false) {
  const ids = release ? [] : ['fx-mini', 'fx-full'];
  const packages = await Promise.all(ids.map(id => readPackage(
    resolve(import.meta.dirname, '../../exams/fixtures', id, 'package.json'), id)));
  const criteria = Object.fromEntries(packages.map(pack => [
    pack.exam + ':' + pack.exam_hash,
    pack.answers.scoring.parts.flatMap(part => part.earn_rules
      .filter(rule => rule.points === 1)
      .map(rule => criterionId(part, rule.id)))
  ]));
  return { packages, define: { __ATTEMPT_CRITERIA__: JSON.stringify(criteria) } };
}
