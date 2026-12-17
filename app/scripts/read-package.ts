import { lstat, readFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { validateExamPackageShape } from '../src/content/generated/validators.js';
import { figureSources, semanticProblems } from '../src/content/semantic.ts';
import { findDuplicateKey } from '../src/content/strict-json.ts';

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
