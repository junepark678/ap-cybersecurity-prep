import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import { createEngine, type Command, type QuestionPackage, type Snapshot } from '../../src/engine/index.ts';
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

export type SittingOptions = { id?: string; name?: string; index?: number; review?: boolean; pack?: QuestionPackage; at?: number };

/** A Section I sitting opened at `index` (zero-based) or on the review page, as the engine would save it. */
export function sittingRecord({ id = 'e2e-frame', name = 'Robin', index = 0, review = false, pack = questionPackage(), at = EPOCH }: SittingOptions = {}): Snapshot {
  const engine = createEngine({ clock: { now: () => at }, newId: () => id, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  const send = (command: Command) => {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(`${command.type} was refused: ${result.reason}`);
  };
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: name, options: { timing: 'standard', allowEarlyEnd: true, breakMinutes: pack.break_minutes, clockOnExit: 'runs' } });
  send({ type: 'beginSection' });
  if (index) send({ type: 'goToQuestion', index });
  if (review) send({ type: 'openReview' });
  return engine.snapshot();
}

/**
 * A sitting with Section I ended early and Section II begun at `at` (part A open), as the engine would save it. Its
 * Section II deadline is `at` plus the package's Section II minutes.
 */
export function sectionTwoRecord({ id = 'e2e-finish', name = 'Robin', pack = questionPackage(), at = EPOCH }: Omit<SittingOptions, 'index' | 'review'> = {}): Snapshot {
  const engine = createEngine({ clock: { now: () => at }, newId: () => id, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  for (const command of [
    { type: 'openSetup', examId: pack.exam },
    { type: 'startAttempt', studentName: name, options: { timing: 'standard', allowEarlyEnd: true, breakMinutes: pack.break_minutes, clockOnExit: 'runs' } },
    { type: 'beginSection' }, { type: 'openReview' }, { type: 'endSection', confirmed: true }, { type: 'skipBreak' },
  ] as Command[]) {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(`${command.type} was refused: ${result.reason}`);
  }
  return engine.snapshot();
}

export const recordKey = (id: string) => `apcy:v1:attempt:${id}`;

/** Stores the record before the first load only; a later reload finds whatever the app itself saved since. */
export async function storeRecord(page: Page, record: Snapshot): Promise<void> {
  await page.addInitScript(([key, value]) => {
    if (sessionStorage.getItem('apcy-e2e-seeded')) return;
    localStorage.setItem(key, value);
    sessionStorage.setItem('apcy-e2e-seeded', '1');
  }, [recordKey(record.attempt!.id), JSON.stringify(record)] as const);
}

/** Freezes the page clock at `at` and stores the record before the first load (see storeRecord). */
export async function seedSitting(page: Page, record: Snapshot, at = EPOCH): Promise<void> {
  await page.clock.setFixedTime(at);
  await storeRecord(page, record);
}

/** The record the app has saved for `id`, as JSON. */
export async function storedRecord(page: Page, id = 'e2e-frame'): Promise<Snapshot | null> {
  return JSON.parse(await page.evaluate(key => localStorage.getItem(key), recordKey(id)) ?? 'null');
}
