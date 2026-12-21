import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { readDistCatalogue } from './support/dist.ts';
import { choosePlan, planCard, planEntry, planFixtures, type PlanEntry } from './support/plan-flow.ts';
import { attemptRow, finishedRecord, questionPackage, seedRecords, sittingRecord } from './support/sitting.ts';
import type { Snapshot } from '../src/engine/index.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The catalogue by program, edition and form (#341) in the built app over HTTP in both browsers. The page is served a
 * catalogue of two programs that each have a Practice Exam 1: fx-full as the legacy program (cyber/1) and fx-mini under
 * a second program; or one program in two editions, fx-full in edition 1 and fx-mini in edition 2. The second program
 * and edition are test data only; both forms are the committed development fixtures, and every attempt is written by
 * the real engine (support/sitting.ts), so each run is the same. Each program and edition holds an unfinished and a
 * finished attempt, and every choice is made in both directions.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FULL = questionPackage('fx-full');
const MINI = questionPackage('fx-mini');
const SECOND = 'Second Program';
const CYBER = text.programLegacy;
const exam1 = t('practiceExamTitle', { number: 1 });
const CYBER_1 = t('qualifiedForm', { program: CYBER, form: exam1 });
const SECOND_1 = t('qualifiedForm', { program: SECOND, form: exam1 });

/**
 * Serves the two-program catalogue in place of the built one: the built rows with a program and a display number. Given
 * plan rows, it also registers them as the build's plan catalogue (#435), whose forms Home lists beside the legacy ones.
 */
async function serveTwoPrograms(page: Page, plans?: readonly object[]) {
  const built = readDistCatalogue();
  const full = built.find(entry => entry.id === 'fx-full')!;
  const mini = built.find(entry => entry.id === 'fx-mini')!;
  const exams = [{ ...full, order: 1, number: 1 }, { ...mini, order: 2, program: 'second', program_title: SECOND, number: 1 }];
  const planList = plans ? `r["planCatalogue"]=JSON.parse(${JSON.stringify(JSON.stringify(plans))});` : '';
  const body = `(function(r){r["catalog"]=JSON.parse(${JSON.stringify(JSON.stringify({ schema_version: 1, exams }))});${planList}})(self.APCY_DATA=self.APCY_DATA||{});`;
  await page.route('**/exams/catalog.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body }));
}

const SITTING = 'cyber-sitting';
const CYBER_DONE = 'cyber-done';
const SECOND_SITTING = 'second-sitting';
const DONE = 'second-done';
/** Both states for each program: an unfinished sitting and a finished attempt. */
function seed(page: Page) {
  return seedRecords(page, {
    [SITTING]: sittingRecord({ id: SITTING, pack: FULL, index: 3, exit: true }),
    [CYBER_DONE]: finishedRecord({ id: CYBER_DONE, pack: FULL }),
    [SECOND_SITTING]: sittingRecord({ id: SECOND_SITTING, pack: MINI, index: 2, exit: true }),
    [DONE]: finishedRecord({ id: DONE, pack: MINI }),
  });
}

async function openHome(page: Page, appUrl: string) {
  await page.goto(appUrl);
  await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

/** The attempt a stored record holds, whether as written by the seed or under the binding's revision wrapper. */
const snapshotOf = (stored: string | null | undefined) => {
  const record = JSON.parse(stored ?? 'null') as { snapshot?: unknown } | null;
  return record?.snapshot ?? record;
};

/** Every attempt record in storage, as stored text, so a change of any byte shows. */
const storedText = (page: Page) => page.evaluate(() => Object.fromEntries(Object.keys(localStorage)
  .filter(key => key.startsWith('apcy:v1:attempt:')).sort().map(key => [key, localStorage.getItem(key)])));

const programRadio = (page: Page, name: string) => page.getByRole('group', { name: text.homeProgram }).getByRole('radio', { name, exact: true });
const formList = (page: Page, program: string) => page.getByRole('list', { name: t('homeFormsIn', { program }) });
const chooseButton = (page: Page, form: string) => page.getByRole('button', { name: t('examAction', { action: text.choose, exam: form }), exact: true });
const recordButton = (page: Page, id: string, action: string, form: string) =>
  attemptRow(page, id).getByRole('button', { name: t('attemptAction', { action, form, name: 'Robin', id }), exact: true });

test('two programs each list a Practice Exam 1, chosen by program and then form', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);

  await expect(programRadio(page, CYBER)).toBeChecked();
  await expect(programRadio(page, SECOND)).not.toBeChecked();
  // One program has one edition, so no edition choice is offered.
  await expect(page.getByRole('group', { name: text.homeEdition })).toHaveCount(0);
  await expect(formList(page, CYBER).locator('.ExamCard__title')).toHaveText([exam1]);
  await expect(formList(page, CYBER).locator('[data-exam]')).toHaveAttribute('data-exam', 'fx-full');
  await expect(chooseButton(page, CYBER_1)).toBeVisible();
  await shot('catalogue-two-programs-cyber');

  await programRadio(page, SECOND).check();
  await expect(formList(page, SECOND).locator('.ExamCard__title')).toHaveText([exam1]);
  await expect(formList(page, SECOND).locator('[data-exam]')).toHaveAttribute('data-exam', 'fx-mini');
  await expect(chooseButton(page, SECOND_1)).toBeVisible();
  await expect(chooseButton(page, CYBER_1)).toHaveCount(0);
  await shot('catalogue-two-programs-second');

  // Each attempt names its own program's form; neither program's attempt borrows the other's. Unfinished ones are
  // listed above the catalogue whatever the choice; finished ones under their own form's card, so only the chosen
  // program's show. Second program chosen:
  for (const [id, form] of [[SITTING, CYBER_1], [SECOND_SITTING, SECOND_1]] as const)
    await expect(recordButton(page, id, text.resume, form)).toBeVisible();
  await expect(recordButton(page, DONE, text.results, SECOND_1)).toBeVisible();
  await expect(recordButton(page, DONE, text.resume, SECOND_1)).toHaveCount(0);
  await expect(attemptRow(page, CYBER_DONE)).toHaveCount(0);
  // And back to the legacy program: its finished attempt returns, the second program's goes.
  await programRadio(page, CYBER).check();
  await expect(attemptRow(page, DONE)).toHaveCount(0);
  await expect(recordButton(page, CYBER_DONE, text.results, CYBER_1)).toBeVisible();
  for (const [id, form] of [[SITTING, CYBER_1], [SECOND_SITTING, SECOND_1]] as const)
    await expect(recordButton(page, id, text.resume, form)).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('each program\'s exam 1 keeps its own Resume, Results and Export, and neither touches the other', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await programRadio(page, SECOND).check();

  // Each record's own Export, its program chosen first where it is a finished one; the second program stays chosen.
  for (const [id, form, examId, program] of [[CYBER_DONE, CYBER_1, FULL.exam, CYBER], [SITTING, CYBER_1, FULL.exam, SECOND],
    [SECOND_SITTING, SECOND_1, MINI.exam, SECOND], [DONE, SECOND_1, MINI.exam, SECOND]] as const) {
    await programRadio(page, program).check();
    await recordButton(page, id, text.exportAttempt, form).click();
    const dialog = page.getByRole('dialog', { name: text.exportTitle });
    await expect(dialog).toContainText(form);
    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
    const file = JSON.parse(readFileSync(await (await download).path()).toString()) as { examId: string; snapshot: Snapshot };
    expect(file).toMatchObject({ format: 'apcy-attempt', examId, snapshot: { attempt: { id, examId } } });
    await expect(recordButton(page, id, text.exportAttempt, form)).toBeFocused();
  }
  expect(await storedText(page), 'exports change no record').toEqual(before);

  // Results of the second program's exam 1: its own form name, the legacy summary, the rubric still unjudged.
  await recordButton(page, DONE, text.results, SECOND_1).click();
  await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeVisible();
  await expect(page.locator('.Results__form')).toHaveText(SECOND_1);
  await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'cyber-70-30');
  await expect(page.locator('[data-figure="frq-scored"]')).toHaveClass(/ScoreCard__figure--pending/);
  await expect(page.locator('[data-card="composite"]')).toHaveCount(0);
  await shot('results-second-program-incomplete-rubric');
  await page.getByRole('button', { name: text.resultsHome }).click();

  // Back on Home the second program is still the one chosen, and focus is on the row it left from.
  await expect(programRadio(page, SECOND)).toBeChecked();
  await expect(recordButton(page, DONE, text.results, SECOND_1)).toBeFocused();
  expect((await storedText(page))[`apcy:v1:attempt:${SITTING}`], 'opening one program\'s results leaves the other\'s sitting alone')
    .toBe(before[`apcy:v1:attempt:${SITTING}`]);

  // The legacy program's results the other way: chosen again on return, its row focused.
  await programRadio(page, CYBER).check();
  await recordButton(page, CYBER_DONE, text.results, CYBER_1).click();
  await expect(page.locator('.Results__form')).toHaveText(CYBER_1);
  await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'cyber-70-30');
  await page.getByRole('button', { name: text.resultsHome }).click();
  await expect(programRadio(page, CYBER)).toBeChecked();
  await expect(recordButton(page, CYBER_DONE, text.results, CYBER_1)).toBeFocused();
  await expect(attemptRow(page, DONE)).toHaveCount(0);

  // Resume the legacy program's exam 1: its own sitting, at the question it was left on.
  const done = (await storedText(page))[`apcy:v1:attempt:${DONE}`];
  await recordButton(page, SITTING, text.resume, CYBER_1).click();
  await expect(page.locator('.ExamFrame')).toHaveAttribute('data-section', 'I');
  await expect(page.locator('.ExamFrame__title')).toHaveText(t('sectionTitle', { label: 'I' }));
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(t('questionPosition', { number: 4, total: FULL.section1.questions.length }));
  await shot('resume-cyber-exam-1', 'viewport');
  expect((await storedText(page))[`apcy:v1:attempt:${DONE}`], 'resuming one program\'s exam leaves the other\'s finished attempt alone')
    .toBe(done);
});

test('the second program\'s exam 1 resumes its own sitting, and leaves the legacy program\'s records alone', async ({ page, appUrl }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await recordButton(page, SECOND_SITTING, text.resume, SECOND_1).click();
  await expect(page.locator('.ExamFrame')).toHaveAttribute('data-section', 'I');
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(t('questionPosition', { number: 3, total: MINI.section1.questions.length }));
  const after = await storedText(page);
  for (const id of [SITTING, CYBER_DONE, DONE]) expect(after[`apcy:v1:attempt:${id}`], `${id} is untouched`).toBe(before[`apcy:v1:attempt:${id}`]);
});

/**
 * Exports a finished attempt, deletes it, and imports the file again while another program or edition is listed:
 * Home lists the attempt's own program and edition and focuses its Results (R3). Returns the record as stored before.
 */
async function reimportElsewhere(page: Page, id: string, form: string, listOther: () => Promise<void>) {
  const download = page.waitForEvent('download');
  await recordButton(page, id, text.exportAttempt, form).click();
  await page.getByRole('dialog', { name: text.exportTitle }).getByRole('button', { name: text.exportAttempt, exact: true }).click();
  const buffer = readFileSync(await (await download).path());
  const stored = (await storedText(page))[`apcy:v1:attempt:${id}`];
  await recordButton(page, id, text.deleteAttempt, form).click();
  const remove = page.getByRole('dialog', { name: text.deleteTitle });
  await remove.getByRole('checkbox', { name: text.deleteAcknowledge }).check();
  await remove.getByRole('button', { name: text.deleteConfirm }).click();
  await expect(attemptRow(page, id)).toHaveCount(0);
  await listOther();
  await page.locator('.Home__file').setInputFiles({ name: `${id}.json`, mimeType: 'application/json', buffer });
  await expect(page.locator('.Notice--action')).toHaveText(text.importDone);
  return stored;
}

test('importing a finished attempt of the other program lists that program and focuses its Results, and focus stays put after (R3)', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  await programRadio(page, SECOND).check();
  const stored = await reimportElsewhere(page, DONE, SECOND_1, () => programRadio(page, CYBER).check());
  await expect(programRadio(page, SECOND)).toBeChecked();
  await expect(recordButton(page, DONE, text.results, SECOND_1)).toBeFocused();
  expect(snapshotOf((await storedText(page))[`apcy:v1:attempt:${DONE}`]), 'the import restores the same attempt').toEqual(snapshotOf(stored));
  await shot('import-other-program-focused');
  // Changing the program afterwards keeps focus on the choice; nothing pulls it to the imported row.
  await programRadio(page, CYBER).check();
  await expect(programRadio(page, CYBER)).toBeFocused();
  await programRadio(page, SECOND).check();
  await expect(programRadio(page, SECOND)).toBeFocused();
  await expect(recordButton(page, DONE, text.results, SECOND_1)).not.toBeFocused();

  // The same the other way: the legacy program's finished attempt, imported while the second program is listed.
  await programRadio(page, CYBER).check();
  await reimportElsewhere(page, CYBER_DONE, CYBER_1, () => programRadio(page, SECOND).check());
  await expect(programRadio(page, CYBER)).toBeChecked();
  await expect(recordButton(page, CYBER_DONE, text.results, CYBER_1)).toBeFocused();
});

/** One program in two editions: fx-full is Practice Exam 1 of edition 1, fx-mini Practice Exam 1 of edition 2. */
async function serveTwoEditions(page: Page) {
  const built = readDistCatalogue();
  const full = built.find(entry => entry.id === 'fx-full')!;
  const mini = built.find(entry => entry.id === 'fx-mini')!;
  const exams = [{ ...full, order: 1, edition: '1', number: 1 }, { ...mini, order: 2, edition: '2', number: 1 }];
  const body = `(function(r){r["catalog"]=JSON.parse(${JSON.stringify(JSON.stringify({ schema_version: 1, exams }))});})(self.APCY_DATA=self.APCY_DATA||{});`;
  await page.route('**/exams/catalog.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body }));
}
const EDITION_1 = t('editionTitle', { edition: '1' });
const EDITION_2 = t('editionTitle', { edition: '2' });
const ED1_FORM = t('qualifiedFormEdition', { program: CYBER, edition: EDITION_1, form: exam1 });
const ED2_FORM = t('qualifiedFormEdition', { program: CYBER, edition: EDITION_2, form: exam1 });
const editionRadio = (page: Page, name: string) => page.getByRole('group', { name: text.homeEdition }).getByRole('radio', { name, exact: true });
const ED1_DONE = 'edition1-done';
const ED2_SITTING = 'edition2-sitting';
const ED2_DONE = 'edition2-done';

test('two editions of one program are chosen between in both directions, each with its own attempts (R11)', async ({ page, appUrl, shot }) => {
  await serveTwoEditions(page);
  await seedRecords(page, {
    [ED1_DONE]: finishedRecord({ id: ED1_DONE, pack: FULL }),
    [ED2_SITTING]: sittingRecord({ id: ED2_SITTING, pack: MINI, index: 1, exit: true }),
    [ED2_DONE]: finishedRecord({ id: ED2_DONE, pack: MINI }),
  });
  await openHome(page, appUrl);
  const before = await storedText(page);
  // One program: no program choice, but an edition choice, with the first edition listed.
  await expect(page.getByRole('group', { name: text.homeProgram })).toHaveCount(0);
  await expect(editionRadio(page, EDITION_1)).toBeChecked();
  const list = (edition: string) => page.getByRole('list', { name: t('homeFormsInEdition', { program: CYBER, edition }) });
  await expect(list(EDITION_1).locator('[data-exam]')).toHaveAttribute('data-exam', 'fx-full');
  await expect(chooseButton(page, ED1_FORM)).toBeVisible();
  await expect(recordButton(page, ED1_DONE, text.results, ED1_FORM)).toBeVisible();
  await expect(attemptRow(page, ED2_DONE)).toHaveCount(0);
  await expect(recordButton(page, ED2_SITTING, text.resume, ED2_FORM)).toBeVisible();
  await shot('catalogue-editions-first');

  await editionRadio(page, EDITION_2).check();
  await expect(list(EDITION_2).locator('[data-exam]')).toHaveAttribute('data-exam', 'fx-mini');
  await expect(chooseButton(page, ED2_FORM)).toBeVisible();
  await expect(chooseButton(page, ED1_FORM)).toHaveCount(0);
  await expect(recordButton(page, ED2_DONE, text.results, ED2_FORM)).toBeVisible();
  await expect(attemptRow(page, ED1_DONE)).toHaveCount(0);
  await shot('catalogue-editions-second');

  // Results of the second edition's form name it, and Home lists that edition again on return.
  await recordButton(page, ED2_DONE, text.results, ED2_FORM).click();
  await expect(page.locator('.Results__form')).toHaveText(ED2_FORM);
  await page.getByRole('button', { name: text.resultsHome }).click();
  await expect(editionRadio(page, EDITION_2)).toBeChecked();
  await expect(recordButton(page, ED2_DONE, text.results, ED2_FORM)).toBeFocused();

  // And back to the first edition.
  await editionRadio(page, EDITION_1).check();
  await expect(recordButton(page, ED1_DONE, text.results, ED1_FORM)).toBeVisible();
  await expect(attemptRow(page, ED2_DONE)).toHaveCount(0);
  await chooseButton(page, ED1_FORM).click();
  await expect(page.locator('.Setup')).toContainText(ED1_FORM);
  await page.getByRole('button', { name: text.setupBack }).click();
  await expect(editionRadio(page, EDITION_1)).toBeChecked();
  // Opening edition 2's results saves that record; neither choice touches any other.
  const after = await storedText(page);
  for (const id of [ED1_DONE, ED2_SITTING]) expect(after[`apcy:v1:attempt:${id}`], `${id} is untouched`).toBe(before[`apcy:v1:attempt:${id}`]);
  expect(snapshotOf(after[`apcy:v1:attempt:${ED2_DONE}`])).toEqual(snapshotOf(before[`apcy:v1:attempt:${ED2_DONE}`]));
});

test('importing a finished attempt of the other edition lists that edition and focuses its Results (R3)', async ({ page, appUrl }) => {
  await serveTwoEditions(page);
  await seedRecords(page, {
    [ED1_DONE]: finishedRecord({ id: ED1_DONE, pack: FULL }),
    [ED2_DONE]: finishedRecord({ id: ED2_DONE, pack: MINI }),
  });
  await openHome(page, appUrl);
  await editionRadio(page, EDITION_2).check();
  await reimportElsewhere(page, ED2_DONE, ED2_FORM, () => editionRadio(page, EDITION_1).check());
  await expect(editionRadio(page, EDITION_2)).toBeChecked();
  await expect(recordButton(page, ED2_DONE, text.results, ED2_FORM)).toBeFocused();
  await editionRadio(page, EDITION_1).check();
  await expect(editionRadio(page, EDITION_1)).toBeFocused();
});

/** The compiled branching fixture as a row of the build's plan catalogue, with its assets served from e2e/fixtures. */
let planRow: PlanEntry;
test.beforeAll(async () => { planRow = await planEntry('fx-branch'); });

async function servePlanAssets(page: Page) {
  await page.route(/\/exams\/fx-branch\/.+\.js$/, route => {
    const pathname = decodeURIComponent(new URL(route.request().url()).pathname);
    return route.fulfill({ contentType: 'application/javascript', path: join(planFixtures, pathname.slice(pathname.lastIndexOf('/exams/') + '/exams/'.length)) });
  });
}

test('a versioned form is listed after its program\'s forms, and its setup returns to Home unchanged', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page, [planRow]);
  await servePlanAssets(page);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await programRadio(page, CYBER).check();
  const qualified = t('qualifiedForm', { program: CYBER, form: planRow.title });
  // The plan's card follows the legacy form of its program, named with the program as the legacy cards are (#341).
  await expect(formList(page, CYBER).locator(':scope > li')).toHaveCount(2);
  await expect(formList(page, CYBER).locator(':scope > li').nth(1)).toHaveAttribute('data-exam', planRow.id);
  await expect(chooseButton(page, CYBER_1)).toBeVisible();
  await expect(chooseButton(page, qualified)).toBeVisible();
  await expect(planCard(page, planRow.title)).toContainText(t('planCardMeta', { count: planRow.sections }));
  await expectNoHorizontalOverflow(page);
  await shot('catalogue-two-programs-with-plan-form');
  await programRadio(page, SECOND).check();
  await expect(chooseButton(page, qualified)).toHaveCount(0);
  await expect(chooseButton(page, SECOND_1)).toBeVisible();

  await programRadio(page, CYBER).check();
  await choosePlan(page, planRow.title);
  await expect(programRadio(page, SECOND)).toHaveCount(0);
  await page.getByRole('button', { name: text.setupBack, exact: true }).click();

  await expect(programRadio(page, CYBER)).toBeChecked();
  await expect(chooseButton(page, qualified)).toBeFocused();
  expect(await storedText(page)).toEqual(before);
});

test('the program choice is one Tab stop between the lead and the forms, and arrow keys change it', async ({ page, appUrl }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  await programRadio(page, CYBER).focus();
  await page.keyboard.press('ArrowRight');
  await expect(programRadio(page, SECOND)).toBeChecked();
  await expect(programRadio(page, SECOND)).toBeFocused();
  await expect(formList(page, SECOND)).toBeVisible();
  await page.keyboard.press('Tab');
  await expect(chooseButton(page, SECOND_1)).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(programRadio(page, SECOND)).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  // Before the choice comes the heading's lead or an earlier control, never the other program's radio (one Tab stop).
  await expect(programRadio(page, CYBER)).not.toBeFocused();
});

test('leaving for setup and coming back keeps the chosen program and changes no attempt', async ({ page, appUrl }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await programRadio(page, SECOND).check();
  await chooseButton(page, SECOND_1).click();
  await expect(page.getByRole('button', { name: text.setupBegin })).toBeVisible();
  await expect(page.locator('.Setup')).toContainText(SECOND_1);
  await page.getByRole('button', { name: text.setupBack }).click();
  await expect(programRadio(page, SECOND)).toBeChecked();
  await expect(chooseButton(page, SECOND_1)).toBeFocused();
  expect(await storedText(page)).toEqual(before);
});

for (const [name, viewport, scale] of [
  ['narrow', { width: 520, height: 800 }, 1],
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['200-zoom', { width: 640, height: 384 }, 2],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });
    test('the program choice and the forms stay reachable by keyboard, with no sideways scroll', async ({ page, appUrl, shot }) => {
      await serveTwoPrograms(page);
      await seed(page);
      await openHome(page, appUrl);
      await expectNoHorizontalOverflow(page);
      await programRadio(page, CYBER).focus();
      await expect(programRadio(page, CYBER)).toBeInViewport();
      await page.keyboard.press('ArrowRight');
      await expect(programRadio(page, SECOND)).toBeChecked();
      await page.keyboard.press('Tab');
      await expect(chooseButton(page, SECOND_1)).toBeFocused();
      await expect(chooseButton(page, SECOND_1)).toBeInViewport();
      await expect(recordButton(page, DONE, text.results, SECOND_1)).toBeVisible();
      await expectNoHorizontalOverflow(page);
      await shot(`catalogue-${name}`);
    });
  });
}
