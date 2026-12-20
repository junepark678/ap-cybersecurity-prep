import { execFile } from 'node:child_process';
import { lstat, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { promisify } from 'node:util';
import { parse } from 'yaml';

const run = promisify(execFile);
const project = resolve(import.meta.dirname, '../..');

export async function releasedIds(root: string): Promise<string[]> {
  const path = resolve(root, 'exams/released.yaml');
  if (!(await lstat(path)).isFile()) throw new Error(`${path}: expected a regular file`);
  const manifest = parse(await readFile(path, 'utf8'), { maxAliasCount: 0, uniqueKeys: true });
  const ids = manifest?.exams;
  if (!Array.isArray(ids) || Object.keys(manifest).length !== 1 ||
      ids.some(id => typeof id !== 'string' || !/^exam-[1-5]$/.test(id)) ||
      new Set(ids).size !== ids.length) {
    throw new Error(`${path}: expected only "exams", an ordered list of distinct ids from exam-1 to exam-5`);
  }
  return ids;
}

// No compiler or council inputs are needed for an empty catalogue. The app runs
// entirely from the emitted scripts, even when the build needs the repository tools.
export async function runReleaseTool(root: string, ids: string[], action: ['--renders'] | ['--output', string]) {
  if (!ids.length) return '';
  const { stdout } = await run(process.env.UV_BIN ?? 'uv',
    ['run', '--locked', 'python', '-m', 'apcy.release', root, ...ids, ...action], { cwd: project });
  return stdout.trim();
}

if (import.meta.main) {
  const mode = process.argv[2];
  if (process.argv.length !== 3 || !['--ids', '--renders'].includes(mode)) {
    throw new Error('usage: node scripts/released.ts --ids|--renders');
  }
  const ids = await releasedIds(project);
  console.log(mode === '--ids' ? ids.join(' ') : await runReleaseTool(project, ids, ['--renders']));
}
