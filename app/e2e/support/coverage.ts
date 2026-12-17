import { appendFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { outDir, runId } from './paths.ts';

export type AssertionScope = 'app' | 'self-test';
export type CoverageEntry = { runId: string; scope: AssertionScope; id: string; project: string; test: string };

/**
 * Each worker process appends to its own shard, so concurrent workers never interleave a line. The shard directory
 * belongs to one run (global setup empties it) and every entry carries the run id, so a report never counts an
 * assertion from an earlier run.
 */
export function recordAssertion(scope: AssertionScope, id: string, project: string, test: string): void {
  const directory = join(outDir(), 'coverage');
  mkdirSync(directory, { recursive: true });
  const entry: CoverageEntry = { runId: runId(), scope, id, project, test };
  appendFileSync(join(directory, `shard-${process.pid}.jsonl`), `${JSON.stringify(entry)}\n`);
}
