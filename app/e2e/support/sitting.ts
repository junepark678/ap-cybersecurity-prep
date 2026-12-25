import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import { createEngine, type Command, type PracticeOptions, type QuestionPackage, type Snapshot } from '../../src/engine/index.ts';
import { repoRoot } from './paths.ts';

/**
 * Stored sittings for the browser tests, written by the real engine in Node and placed in the page's storage before
 * the app loads (ADR 0001 section 1: tests seed state by writing storage records; nothing in the bundle is a hook).
 */
export const EPOCH = Date.UTC(2026, 11, 17, 9, 0, 0);

export function questionPackage(name = 'fx-full'): QuestionPackage {
  const { answers: _answers, ...questions } = JSON.parse(readFileSync(join(repoRoot, 'exams/fixtures', name, 'package.json'), 'utf8'));
  return questions as QuestionPackage;
}

export type SittingOptions = {
  id?: string; name?: string; index?: number; review?: boolean; pack?: QuestionPackage; at?: number; section?: 'I' | 'II';
  /** Practice options at Begin; by default standard timing with Practice mode on (early end allowed). */
  options?: PracticeOptions;
  /** Commands sent after Section I opens and before moving to `index`: answers and marks for a scripted state. */
  commands?: Command[];
  /** Leave through the confirmed exit (T13) after the other steps, as Exit the Exam would. */
  exit?: boolean;
  /** Stop at the Section I intro (T03) instead of starting the section. */
  intro?: boolean;
};

export function scripted(pack: QuestionPackage, id: string, clock: { now(): number }) {
  const engine = createEngine({ clock, newId: () => id, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  const send = (command: Command) => {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(`${command.type} was refused: ${result.reason}`);
  };
  return { engine, send };
}

/**
 * A sitting opened at `index` (zero-based) or on the review page, as the engine would save it. Section II is reached
 * the way a student reaches it at `at`: Section I ended early from its review page, then Skip Break (R17), so the
 * Section II clock starts at `at` with its full time.
 */
export function sittingRecord({ id = 'e2e-frame', name = 'Robin', index = 0, review = false, pack = questionPackage(), at = EPOCH, section = 'I', options, commands = [], exit = false, intro = false }: SittingOptions = {}): Snapshot {
  const { engine, send } = scripted(pack, id, { now: () => at });
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: name, options: options ?? { timing: 'standard', allowEarlyEnd: true, breakMinutes: pack.break_minutes, clockOnExit: 'runs' } });
  if (!intro) send({ type: 'beginSection' });
  for (const command of commands) send(command);
  if (!intro && section === 'II') {
    send({ type: 'openReview' });
    send({ type: 'endSection', confirmed: true });
    send({ type: 'skipBreak' });
  }
  if (index) send({ type: 'goToQuestion', index });
  if (review) send({ type: 'openReview' });
  if (exit) send({ type: 'exitToHome', confirmed: true });
  return engine.snapshot();
}

export function answersPackage(name = 'fx-full') {
  return JSON.parse(readFileSync(join(repoRoot, 'exams/fixtures', name, 'package.json'), 'utf8')).answers;
}

/**
 * A sitting scripted through to the end (start, both sections ended early, Skip Break) and saved as finished, as
 * Results saves it; `decisions` are explicit 0/1 judgments of the first criteria in package order. `section1` and
 * `section2` are commands sent while each section is open (answers, marks, strikes, annotations, responses), and
 * `minutes` how long each section's clock ran before its early end.
 */
export function finishedRecord({ id = 'e2e-done', name = 'Robin', pack = questionPackage(), at = EPOCH, decisions = [] as (0 | 1)[],
  section1 = [] as Command[], section2 = [] as Command[], minutes = [1, 1] as [number, number], options = undefined as PracticeOptions | undefined } = {}): Snapshot {
  let now = at;
  const { engine, send } = scripted(pack, id, { now: () => now });
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: name, options: options ?? { timing: 'standard', allowEarlyEnd: true, breakMinutes: pack.break_minutes, clockOnExit: 'runs' } });
  send({ type: 'beginSection' });
  for (const command of section1) send(command);
  now += minutes[0] * 60_000;
  send({ type: 'openReview' });
  send({ type: 'endSection', confirmed: true });
  send({ type: 'skipBreak' });
  for (const command of section2) send(command);
  now += minutes[1] * 60_000;
  send({ type: 'openReview' });
  send({ type: 'endSection', confirmed: true });
  if (decisions.length) {
    send({ type: 'openResults', answers: answersPackage(pack.exam) });
    const criteria = Object.keys(engine.getState().attempt!.results!.criteria);
    decisions.forEach((value, index) => send({ type: 'scoreCriterion', criterion: criteria[index], value }));
  }
  send({ type: 'exitToHome' });
  return engine.snapshot();
}

export const recordKey = (id: string) => `apcy:v1:attempt:${id}`;

/** Seeds several stored records before the first load only, with the page clock fixed at `at`. */
export async function seedRecords(page: Page, records: Record<string, string | Snapshot>, at = EPOCH): Promise<void> {
  await page.clock.setFixedTime(at);
  const entries = Object.entries(records).map(([id, value]) => [recordKey(id), typeof value === 'string' ? value : JSON.stringify(value)]);
  await page.addInitScript(pairs => {
    if (sessionStorage.getItem('apcy-e2e-seeded')) return;
    for (const [key, value] of pairs) localStorage.setItem(key, value);
    sessionStorage.setItem('apcy-e2e-seeded', '1');
  }, entries);
}

/** The home row of an attempt (#90). */
export const attemptRow = (page: Page, id: string) => page.locator(`[data-attempt="${id}"]`);

/**
 * Home lists the stored attempt; Resume reopens it (DEC-29). Nothing reopens on load. Each row's Resume is named
 * "Resume, <form>, <name>, attempt ID <id>", so the name alone finds the one for this attempt.
 */
export async function resumeFromHome(page: Page, id = 'e2e-frame'): Promise<void> {
  await attemptRow(page, id).getByRole('button', { name: new RegExp(`^Resume, .*, attempt ID ${id}$`) }).click();
}

/**
 * Freezes the page clock at the record's time and stores the record before the first load only; a later reload
 * finds whatever the app itself saved since. With `clock: 'installed'` the page gets Playwright's controllable clock
 * from `at` instead, for tests that move time (`pauseAt`, `setSystemTime`, `fastForward`).
 */
export async function seedSitting(page: Page, record: Snapshot, at = EPOCH, clock: 'fixed' | 'installed' = 'fixed'): Promise<void> {
  if (clock === 'installed') await page.clock.install({ time: at });
  else await page.clock.setFixedTime(at);
  await page.addInitScript(([key, value]) => {
    if (sessionStorage.getItem('apcy-e2e-seeded')) return;
    localStorage.setItem(key, value);
    sessionStorage.setItem('apcy-e2e-seeded', '1');
  }, [recordKey(record.attempt!.id), JSON.stringify(record)] as const);
}

/** The record the app has saved for `id`, as JSON. */
export async function storedRecord(page: Page, id = 'e2e-frame'): Promise<Snapshot | null> {
  const record = JSON.parse(await page.evaluate(key => localStorage.getItem(key), recordKey(id)) ?? 'null');
  return record?.snapshot ?? record;
}
