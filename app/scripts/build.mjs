import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { buildApp } from './build-app.mjs';
import { installedExams } from './read-package.ts';

const release = process.argv.includes('--release');
const isolatedTestRunner = process.argv.includes('--isolated-test-runner');
if (process.argv.length !== (release ? (isolatedTestRunner ? 4 : 3) : 2)) throw new Error('usage: node scripts/build.mjs [--release [--isolated-test-runner]]');
let staged;
try {
  if (release && !isolatedTestRunner) {
    staged = await mkdtemp(join(tmpdir(), 'apcy-release-plans-'));
    execFileSync(process.env.UV_BIN ?? 'uv', ['run', '--locked', '--offline', 'python', '-m', 'apcy.stage_plans', '--output', staged], {
      cwd: resolve('..'), stdio: 'inherit',
    });
  }
  await buildApp({ release, isolatedTestRunner, ...(staged ? { releasePlansRoot: staged } : {}), loadExams: () => installedExams(release, resolve('..')) });
} finally {
  if (staged) await rm(staged, { recursive: true, force: true });
}
