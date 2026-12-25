import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, renameSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import { RELEASE_PROGRAMS } from '../../scripts/trainer-packs.mjs';
import type { TrainerItem, TrainerPack } from '../../src/trainer/types';
import { outDir, repoRoot, runId } from './paths.ts';

/** The question bank that a release holds, or its part for `programs`, compiled from `trainer/content` once for a run of the tests. */
export function releaseBank(programs: readonly string[] = RELEASE_PROGRAMS): string {
  const bank = join(outDir(), `trainer-bank-${programs.join('-')}-${runId()}`);
  if (existsSync(bank)) return bank;
  const mine = `${bank}-${process.pid}`;
  execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', 'apcy', 'trainer', 'compile', ...programs.flatMap(program => ['--program', program]), '-o', mine], { cwd: repoRoot, stdio: 'pipe' });
  // Another worker may have been first.
  try { renameSync(mine, bank); } catch { rmSync(mine, { recursive: true, force: true }); }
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
