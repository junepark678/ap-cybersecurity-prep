import { readFileSync } from 'node:fs';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { readDistCatalogue } from './support/dist.ts';
import { attemptRow, finishedRecord, questionPackage, seedRecords, sittingRecord } from './support/sitting.ts';
import type { Snapshot } from '../src/engine/index.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The catalogue by program, edition and form (#341) in the built app over HTTP in both browsers. The page is served a
 * catalogue of two programs that each have a Practice Exam 1: fx-full as the legacy program (cyber/1) and fx-mini under
 * a second program. The second program is test data only; both forms are the committed development fixtures, and
 * every attempt is written by the real engine (support/sitting.ts), so each run is the same.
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
 * plan rows, it also registers them as the separate versioned plan list (#339) the shell reads beside the catalogue.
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
const DONE = 'second-done';
function seed(page: Page) {
  return seedRecords(page, {
    [SITTING]: sittingRecord({ id: SITTING, pack: FULL, index: 3, exit: true }),
    [DONE]: finishedRecord({ id: DONE, pack: MINI }),
  });
}

async function openHome(page: Page, appUrl: string) {
  await page.goto(appUrl);
  await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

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

  // Each attempt names its own program's form; neither program's attempt borrows the other's. The unfinished one is
  // listed above the catalogue whatever the choice; the finished one under its own form's card.
  await expect(recordButton(page, SITTING, text.resume, CYBER_1)).toBeVisible();
  await expect(recordButton(page, DONE, text.results, SECOND_1)).toBeVisible();
  await expect(recordButton(page, DONE, text.resume, SECOND_1)).toHaveCount(0);
  await programRadio(page, CYBER).check();
  await expect(attemptRow(page, DONE)).toHaveCount(0);
  await expect(recordButton(page, SITTING, text.resume, CYBER_1)).toBeVisible();
  await expectNoHorizontalOverflow(page);
});

test('each program\'s exam 1 keeps its own Resume, Results and Export, and neither touches the other', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await programRadio(page, SECOND).check();

  for (const [id, form, examId] of [[SITTING, CYBER_1, FULL.exam], [DONE, SECOND_1, MINI.exam]] as const) {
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

/** A well-formed row of the plan list. It is never opened here, so its digests are placeholders. */
const PLAN_ROW = {
  id: 'cyber/1/fx-branch', title: 'Synthetic Branching Plan', directory: 'exams/fx-branch', hash: 'a'.repeat(64), manifestHash: 'b'.repeat(64),
};

test('the versioned plan list opens beside the program choice and returns to it unchanged', async ({ page, appUrl, shot }) => {
  await serveTwoPrograms(page, [PLAN_ROW]);
  await seed(page);
  await openHome(page, appUrl);
  const before = await storedText(page);
  await programRadio(page, SECOND).check();
  const plans = page.getByRole('button', { name: text.planHeading, exact: true });
  await expect(plans).toBeVisible();
  await expect(chooseButton(page, SECOND_1)).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await shot('catalogue-two-programs-with-plan-list');

  await plans.click();
  await expect(page.getByRole('heading', { level: 1, name: text.planHeading })).toBeVisible();
  await expect(page.getByRole('button', { name: t('planStart', { title: PLAN_ROW.title }), exact: true })).toBeVisible();
  await expect(programRadio(page, SECOND)).toHaveCount(0);
  await page.getByRole('button', { name: text.home, exact: true }).click();

  await expect(programRadio(page, SECOND)).toBeChecked();
  await expect(chooseButton(page, SECOND_1)).toBeVisible();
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
