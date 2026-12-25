import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { buildApp } from './build-app.mjs';
import { installedExams } from './read-package.ts';

const options = process.argv.slice(2);
const release = options.includes('--release');
const trainerOnly = options.includes('--trainer-only');
if (options.length !== Number(release) + Number(trainerOnly)) throw new Error('usage: node scripts/build.mjs [--release] [--trainer-only]');
const temporary = release ? await mkdtemp(join(tmpdir(), 'apcy-release-plans-')) : undefined;
try {
  const releasePlansRoot = release ? () => {
    const destination = join(temporary, 'plans');
    execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', '--offline', 'python', '-m', 'apcy.stage_plans', '--output', destination], {
      cwd: resolve('..'), stdio: 'inherit',
    });
    return destination;
  } : undefined;
  const releaseTrainerRoot = release ? () => {
    const destination = join(temporary, 'trainer');
    try {
      execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', '--offline', 'apcy', 'trainer', 'compile', '-o', destination], {
        cwd: resolve('..'), stdio: 'inherit',
      });
    } catch {
      throw new Error('this release carries the Trainer and needs a complete question bank, but `apcy trainer compile` failed');
    }
    return destination;
  } : undefined;
  await buildApp({ release, trainerOnly, releasePlansRoot, releaseTrainerRoot, loadExams: () => installedExams(release, resolve('..')) });
} finally {
  if (temporary) await rm(temporary, { recursive: true, force: true });
}
