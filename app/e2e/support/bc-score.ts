import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import type { Page } from '@playwright/test';
import { appRoot, repoRoot } from './paths';

// The synthetic six-rubric Calculus BC form of #361. Refresh it with
// `uv run apcy compile-plan exams/fixtures/fx-bc-score -o app/e2e/fixtures/plans/fx-bc-score`.
export const FORM = 'fx-bc-score';
export const TITLE = 'Synthetic Six Rubric Scoring Plan';
const plans = join(appRoot, 'e2e', 'fixtures', 'plans');
const directory = join(plans, FORM);
const source = join(repoRoot, 'exams', 'fixtures', FORM);

type Json = Record<string, any>;
const authored = JSON.parse(readFileSync(join(source, 'plan.json'), 'utf8')) as Json;
export const keysOf = (module: string) => JSON.parse(readFileSync(join(source, 'keys', `${module}.json`), 'utf8')) as Json;

const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string; plan: { title: string } } }> = {};
runInNewContext(readFileSync(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
const id = `calculus-bc/may-2027/${FORM}`;
const { exam_hash, payload } = registry[`${id}/plan`];
export const entry = { id, directory: `exams/${FORM}`, hash: exam_hash, manifestHash: payload.manifest_hash, title: payload.plan.title };

/** The written questions, in the order of the sitting, with the points of each criterion. */
export const WRITTEN = (authored.modules as Json[]).filter(module => module.id.startsWith('frq')).flatMap(module =>
  (module.items as Json[]).map(item => ({
    id: item.id as string, module: module.id as string, number: item.number as number,
    criteria: (keysOf(module.id)[item.id].scoring.criteria as Json[]).map(criterion => [criterion.id, criterion.points] as [string, number])
  })));

/** Serve the plan catalogue and this form's assets from the checked-in compiled copy. */
export async function routePlan(page: Page) {
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript', body: `self.APCY_DATA={planCatalogue:${JSON.stringify([entry])}};`
  }));
  await page.route(new RegExp(`/exams/${FORM}/.+\\.js$`), route => {
    const pathname = decodeURIComponent(new URL(route.request().url()).pathname);
    return route.fulfill({ contentType: 'application/javascript', path: join(plans, pathname.slice(pathname.lastIndexOf('/exams/') + '/exams/'.length)) });
  });
}

export const OPTIONS = { timing: 'untimed', allowEarlyEnd: true, clockOnExit: 'runs' } as const;

/**
 * A finished sitting as an attempt file, for import: every keyed question answered by `answer` (a letter, or null for
 * blank), every written question marked as done on paper, and `decisions` as the judgments already made.
 */
export function finishedAttempt(attemptId: string, answer: (item: string, key: string) => string | null,
    decisions: Record<string, Record<string, 0 | 1>> = {}) {
  const modules = authored.modules as Json[];
  const items = Object.fromEntries(modules.flatMap(module => (module.items as Json[]).map(item => [item.id, {
    response: item.kind === 'choice' ? answer(item.id, keysOf(module.id)[item.id].key) : true, marked: false, eliminated: []
  }])));
  const done = modules.map(module => module.id as string);
  const snapshot = {
    version: 2, id: attemptId, examId: entry.id, examHash: entry.hash, options: OPTIONS,
    state: {
      phase: { kind: 'finished' }, slot: (authored.slots as Json[]).length, active: null, deadline: null, now: 1_800_000_000_000,
      left: false, error: false, frozen: null, tools: {}, visited: done, locked: done, items, routes: {}, decisions
    }
  };
  return JSON.stringify({ format: 'apcy-attempt', version: 2, examId: entry.id, examHash: entry.hash, snapshot });
}

/** Every criterion of every written question, with one value for all of them. */
export const judgedAll = (value: 0 | 1) => Object.fromEntries(WRITTEN.map(question =>
  [question.id, Object.fromEntries(question.criteria.map(([criterion]) => [criterion, value]))]));

/** The attempts saved on this page, as the app stored them. */
export const savedAttempts = (page: Page) => page.evaluate(() => Object.entries(localStorage)
  .filter(([key]) => key.startsWith('apcy:v2:attempt:')).map(([, raw]) => JSON.parse(raw)));
