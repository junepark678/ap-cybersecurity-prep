import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmdirSync, rmSync } from 'node:fs';
import { join, resolve } from 'node:path';
import type { Page } from '@playwright/test';
import { RELEASE_PROGRAMS } from '../../scripts/trainer-packs.mjs';
import type { TrainerItem, TrainerPack } from '../../src/trainer/types';
import { outDir, repoRoot, runId } from './paths.ts';

/** The longest that a worker waits for another's bank in a run with on-demand compilation. */
const COMPILE_MS = 600_000;

export const BEFORE_BC = ['cy', 'sat-rw', 'sat-math'] as const;
export const READING_ONLY = ['sat-rw'] as const;

/** Two cold compiles can together exceed the beforeAll timeout. Run them serially outside the workers in full CI. */
export function prepareTrainerBanks() {
  for (const programs of [RELEASE_PROGRAMS, BEFORE_BC, READING_ONLY]) {
    console.log('Preparing Trainer bank for', programs.join(', '));
    releaseBank(programs);
  }
}

/**
 * The question bank that a release holds, or its part for `programs`, compiled from `trainer/content` once for a run of
 * the tests: a compile keeps every core busy for minutes, so one worker does it and the others wait.
 * `APCY_E2E_BANKS=<dir>` hands in finished banks: a directory in it named `trainer-bank-<programs joined with ->` is
 * used as it is, so it must have been compiled from these sources.
 */
export function releaseBank(programs: readonly string[] = RELEASE_PROGRAMS): string {
  const name = `trainer-bank-${programs.join('-')}`;
  const handed = process.env.APCY_E2E_BANKS && resolve(process.env.APCY_E2E_BANKS, name);
  if (handed && existsSync(handed)) return handed;
  const bank = join(outDir(), `${name}-${runId()}`), lock = `${bank}.lock`;
  for (const until = Date.now() + COMPILE_MS; !existsSync(bank); ) {
    try {
      mkdirSync(lock);
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== 'EEXIST') throw error;
      if (Date.now() > until) throw new Error(`${lock} is still there. If no other run compiles this bank, a stopped one left it: remove it.`);
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 500);
      continue;
    }
    try {
      // Whoever had the lock before may have been done since the look above.
      if (existsSync(bank)) break;
      const part = `${bank}.part`;
      rmSync(part, { recursive: true, force: true });
      execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', 'apcy', 'trainer', 'compile', ...programs.flatMap(program => ['--program', program]), '-o', part], { cwd: repoRoot, stdio: 'pipe' });
      renameSync(part, bank);
    } finally {
      rmdirSync(lock);
    }
  }
  return bank;
}

/** Puts that bank in the place of the development build's. */
export const serveBank = (page: Page, bank: string) =>
  page.route('**/trainer/**', route => route.fulfill({ path: join(bank, new URL(route.request().url()).pathname.replace(/^.*\/trainer\//, '')) }));

export function bankItems(bank: string): Map<string, TrainerItem> {
  const registry: Record<string, unknown> = {};
  for (const name of readdirSync(join(bank, 'packs'))) new Function('self', readFileSync(join(bank, 'packs', name), 'utf8'))({ APCY_DATA: registry });
  return new Map(Object.values(registry).flatMap(pack => (pack as TrainerPack).items.map(item => [item.id, item])));
}
