import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

/** `app/`, derived from this module's own location (the package is ESM, so there is no `__dirname`). */
export const appRoot = resolve(import.meta.dirname, '..', '..');
export const repoRoot = resolve(appRoot, '..');

/**
 * One id per `playwright test` invocation. The config is evaluated again in every worker, so the id is parked in
 * the environment: the first evaluation (the runner) creates it and the workers inherit it.
 */
export function runId(): string {
  process.env.APCY_E2E_RUN_ID ??= randomUUID();
  return process.env.APCY_E2E_RUN_ID;
}

/** All run output (traces, screenshots, coverage, the file:// copy of dist) lives here, outside the repository tree. */
export function outDir(): string {
  return resolve(process.env.APCY_E2E_OUT ?? join(tmpdir(), `apcy-e2e-${runId()}`));
}

export const distDir = (): string => resolve(process.env.APCY_E2E_DIST ?? join(appRoot, 'dist'));

/** The built app copied to a directory whose name has a space and a non-ASCII character (ADR 0002 section 7, check 1). */
export const fileRootDir = (): string => join(outDir(), 'file root', 'fixture build ü');
export const fileEntryUrl = (): string => pathToFileURL(join(fileRootDir(), 'index.html')).href;

/**
 * Where `expectBox` and `expectStyle` find `requirements-*.yaml`. Nothing is wired by default: the UI specs are not
 * certified yet, so the harness reads requirements only from a directory named explicitly (the self-tests name their
 * synthetic fixture directory in code).
 */
export const requirementsDir = (): string | undefined =>
  process.env.APCY_REQUIREMENTS_DIR ? resolve(process.env.APCY_REQUIREMENTS_DIR) : undefined;
