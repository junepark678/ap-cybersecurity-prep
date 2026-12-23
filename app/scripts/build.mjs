import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { buildApp } from './build-app.mjs';
import { installedExams } from './read-package.ts';

const release = process.argv[2] === '--release';
if (process.argv.length !== (release ? 3 : 2)) throw new Error('usage: node scripts/build.mjs [--release]');
const temporary = release ? await mkdtemp(join(tmpdir(), 'apcy-release-plans-')) : undefined;
try {
  const releasePlansRoot = release ? () => {
    const destination = join(temporary, 'plans');
    execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', '--offline', 'python', '-m', 'apcy.stage_plans', '--output', destination], {
      cwd: resolve('..'), stdio: 'inherit',
    });
    return destination;
  } : undefined;
  await buildApp({ release, releasePlansRoot, loadExams: () => installedExams(release, resolve('..')) });
} finally {
  if (temporary) await rm(temporary, { recursive: true, force: true });
}
