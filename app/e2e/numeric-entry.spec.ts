import { readFile } from 'node:fs/promises';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import vm from 'node:vm';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { distDir } from './support/paths.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * Student-produced numeric responses (#372) on the plan lab (dist/gallery-plan.html, development builds). The lab draws
 * the numeric entry component the plan sitting will use (#435) over the committed SAT routing fixture, whose first Math
 * module opens on a numeric item ("Write one half."; key 0.5, .5 and 1/2). Every test starts with empty storage and
 * types its own entries, so each run is the same. The field checks format only; it never shows whether an answer is
 * right. Grading happens in results, through the same grader routing uses.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FORM = 'fx-sat-routing';
const ITEM = `${FORM}-m1-q01`;
const STORAGE = `apcy-plan-lab:${FORM}`;
const section = (label: string) => t('sectionTitle', { label });
const labRecord = (page: Page, form: string) => page.evaluate(id => localStorage.getItem(`apcy-plan-lab:${id}`), form);

/** Opens the lab. The SAT form starts at its first Math module (the lab's third part) unless work is already saved. */
async function openLab(page: Page, appUrl: string, query: string) {
  await page.addInitScript(([key, part]) => {
    try {
      if (localStorage.getItem(key) === null)
        localStorage.setItem(key, JSON.stringify({ part, index: 0, review: false, choices: {}, numeric: {}, paper: {}, marks: {} }));
    } catch { /* storage refused: the lab starts at its first part */ }
  }, [STORAGE, 'm1'] as const);
  await page.goto(new URL(`gallery-plan.html?${query}`, appUrl).href);
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

function entry(page: Page) {
  const response = page.locator('.Response--numeric');
  return {
    response,
    field: page.getByRole('textbox', { name: t('numericName', { number: 1 }) }),
    count: response.locator('.Response__count'),
    status: response.locator('.Response__status'),
    preview: response.locator('.Response__preview'),
    guide: page.getByRole('button', { name: text.numericGuide }),
    rules: response.locator('.Response__rules'),
  };
}

const state = (response: Locator) => response.getAttribute('data-state');
const saved = async (page: Page) => JSON.parse((await labRecord(page, FORM)) ?? 'null') as { numeric: Record<string, string>; marks: Record<string, boolean> };

/** Selects the field's text and types over it, key by key, as a student would. */
async function retype(page: Page, field: Locator, value: string) {
  await field.focus();
  await page.keyboard.press('ControlOrMeta+A');
  if (value) await page.keyboard.type(value);
  else await page.keyboard.press('Backspace');
}

test('the field shows empty, typing, invalid and readable states, and keeps every entry exactly as typed', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, `form=${FORM}`);
  const ui = entry(page);
  await expect(page.locator('.ExamFrame__title')).toHaveText(section('3'));
  await expect(page.locator('.QuestionPane')).toHaveAttribute('data-item', ITEM);

  // Empty: the limit and the rules' button are there before anything is typed.
  expect(await state(ui.response)).toBe('empty');
  await expect(ui.count).toHaveText(t('numericCount', { count: 0, limit: 5 }));
  await expect(ui.field).toHaveAccessibleDescription(`${text.numericHint} ${t('numericCount', { count: 0, limit: 5 })}`);
  await expect(ui.field).not.toHaveAttribute('aria-invalid');
  await expect(ui.guide).toHaveAttribute('aria-expanded', 'false');
  await expect(ui.rules).toBeHidden();
  await shot('empty', 'viewport');

  // Typing: a fraction's start is not a problem while the field has focus.
  await retype(page, ui.field, '3/');
  await expect(ui.response).toHaveAttribute('data-state', 'typing');
  await expect(ui.count).toHaveText(t('numericCount', { count: 2, limit: 5 }));
  await expect(ui.status).toHaveText('');
  await expect(ui.field).not.toHaveAttribute('aria-invalid');
  await shot('typing', 'viewport');
  // Left unfinished, it is.
  await page.keyboard.press('Tab');
  await expect(ui.response).toHaveAttribute('data-state', 'invalid');
  await expect(ui.status).toHaveText(text.numericProblemUnfinished);

  // Invalid at once: a mixed number, with words, a mark and the field named invalid.
  await retype(page, ui.field, '1 1/2');
  await expect(ui.response).toHaveAttribute('data-state', 'invalid');
  await expect(ui.field).toHaveAttribute('aria-invalid', 'true');
  await expect(ui.status).toHaveText(text.numericProblemMixed);
  await expect(ui.status).toHaveAttribute('aria-live', 'polite');
  await expect(ui.field).toHaveAccessibleDescription(
    `${text.numericHint} ${t('numericCount', { count: 5, limit: 5 })} ${text.numericProblemMixed}`);
  await expect.poll(async () => (await saved(page))?.numeric[ITEM]).toBe('1 1/2');
  await shot('invalid', 'viewport');

  // Every other problem the rules name, each as typed and kept.
  for (const [typed, problem] of [
    ['0.5 ', text.numericProblemSpace], ['1,5', text.numericProblemComma], ['50%', text.numericProblemPercent],
    ['$5', text.numericProblemSymbol], ['5-', text.numericProblemMinus], ['1.2.3', text.numericProblemShape],
    ['1/0', text.numericProblemZero], ['123456', t('numericProblemLong', { limit: 5 })],
  ] as const) {
    await retype(page, ui.field, typed);
    await expect(ui.status, typed).toHaveText(problem);
    await expect(ui.field).toHaveValue(typed);
    await expect.poll(async () => (await saved(page))?.numeric[ITEM]).toBe(typed);
  }
  await expect(ui.count).toHaveText(t('numericCount', { count: 6, limit: 5 }));
  await expect(ui.count).toHaveAttribute('data-over', '');

  // A start with no character left to finish it is a problem at once, even with focus (R3); a lone minus sign is still
  // being typed while the field has focus, and asks for a number once it does not.
  for (const typed of ['1234/', '1234.', '-1234/']) {
    await retype(page, ui.field, typed);
    await expect(ui.field).toBeFocused();
    await expect(ui.response, typed).toHaveAttribute('data-state', 'invalid');
    await expect(ui.status, typed).toHaveText(text.numericProblemRoom);
  }
  await retype(page, ui.field, '-');
  await expect(ui.response).toHaveAttribute('data-state', 'typing');
  await expect(ui.status).toHaveText('');
  await page.keyboard.press('Tab');
  await expect(ui.status).toHaveText(text.numericProblemSign);

  // A readable fraction: its preview stacks it and reads it out; nothing says whether it is right.
  await retype(page, ui.field, '2/4');
  await expect(ui.response).toHaveAttribute('data-state', 'valid');
  await expect(ui.status).toHaveText('');
  await expect(ui.field).not.toHaveAttribute('aria-invalid');
  await expect(ui.preview).toContainText(text.numericPreview);
  await expect(ui.preview.getByRole('math', { name: '2 over 4' })).toBeVisible();
  await expect(ui.preview.locator('mfrac')).toHaveCount(1);
  for (const part of [ui.status, ui.preview, ui.count]) await expect(part).not.toContainText(/correct|right|wrong/i);
  await shot('valid-fraction', 'viewport');

  // A negative decimal may use six characters, the minus sign included.
  await retype(page, ui.field, '-12.34');
  await expect(ui.response).toHaveAttribute('data-state', 'valid');
  await expect(ui.count).toHaveText(t('numericCount', { count: 6, limit: 6 }));
  await expect(ui.preview.getByRole('math', { name: 'minus 12.34' })).toBeVisible();
  await retype(page, ui.field, '.5');
  await expect(ui.preview.getByRole('math', { name: '.5' })).toBeVisible();
  await expect.poll(async () => (await saved(page))?.numeric[ITEM]).toBe('.5');
  await shot('valid-decimal', 'viewport');

  // The rules open under their button, by keyboard, and close again.
  await ui.guide.focus();
  await page.keyboard.press('Enter');
  await expect(ui.guide).toHaveAttribute('aria-expanded', 'true');
  await expect(ui.rules).toBeVisible();
  await expect(ui.rules.locator('li')).toHaveText([
    text.numericGuideOne, text.numericGuideLimit, text.numericGuideFraction, text.numericGuideDecimal,
    text.numericGuideMixed, text.numericGuideSymbols, text.numericGuideScoring,
  ]);
  await shot('format-guidance', 'viewport');
  await page.keyboard.press('Space');
  await expect(ui.rules).toBeHidden();
  await expect(ui.field).toHaveValue('.5');
});

test('the live region announces the length problem once as the entry passes the limit, and clears it once', async ({ page, appUrl }) => {
  await openLab(page, appUrl, `form=${FORM}`);
  const ui = entry(page);
  await retype(page, ui.field, '');
  await expect(ui.status).toHaveText('');
  // Every text the live region takes, in order, as the student types nine digits and deletes four.
  await ui.status.evaluate(status => {
    const log: string[] = [];
    (window as unknown as { liveLog: string[] }).liveLog = log;
    new MutationObserver(() => {
      const now = status.textContent ?? '';
      if (log[log.length - 1] !== now) log.push(now);
    }).observe(status, { childList: true, subtree: true, characterData: true });
  });
  await page.keyboard.type('123456789');
  await expect(ui.field).toHaveValue('123456789');
  // The count beside the field keeps up; it is not in the live region.
  await expect(ui.count).toHaveText(t('numericCount', { count: 9, limit: 5 }));
  await expect(ui.status).toHaveText(t('numericProblemLong', { limit: 5 }));
  for (let key = 0; key < 4; key++) await page.keyboard.press('Backspace');
  await expect(ui.field).toHaveValue('12345');
  await expect(ui.count).toHaveText(t('numericCount', { count: 5, limit: 5 }));
  await expect(ui.status).toHaveText('');
  expect(await page.evaluate(() => (window as unknown as { liveLog: string[] }).liveLog))
    .toEqual([t('numericProblemLong', { limit: 5 }), '']);
  expect(await ui.status.getAttribute('aria-live')).toBe('polite');
  await expect(ui.count).not.toHaveAttribute('aria-live');
});

test('marks, moves, the review page, leaving and reopening keep the entry as typed, and other forms are untouched', async ({ page, appUrl, shot }) => {
  // Another form's work first, to prove it is left alone.
  await page.goto(new URL('gallery-plan.html?form=fx-branch', appUrl).href);
  await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
  await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
  const branch = await labRecord(page, 'fx-branch');

  await openLab(page, appUrl, `form=${FORM}`);
  const ui = entry(page);
  // The unlisted equivalent 2/4: kept as typed, never rewritten to a listed form.
  await retype(page, ui.field, '2/4');
  const mark = page.getByRole('button', { name: text.markForReview });
  await mark.click();
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(async () => (await saved(page))?.marks[ITEM]).toBe(true);
  await shot('marked', 'viewport');

  // Next and Back return to the same text.
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await expect(page.locator('.QuestionPane')).toHaveAttribute('data-item', `${FORM}-m1-q02`);
  await page.getByRole('button', { name: text.back, exact: true }).click();
  await expect(ui.field).toHaveValue('2/4');

  // The review page lists it answered and marked, and opens it again.
  await page.locator('.ExamFrame__foot .Pill--question').click();
  await page.getByRole('button', { name: text.goToReview }).click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  const cell = page.getByRole('button', { name: `${t('cellQuestion', { number: 1 })}, ${text.cellAnswered}, ${text.cellMarked}` });
  await expect(cell).toBeVisible();
  await expect(cell).toHaveClass(/QuestionCell--answered/);
  await expect(cell).toHaveClass(/QuestionCell--marked/);
  await expect(page.getByRole('button', { name: `${t('cellQuestion', { number: 2 })}, ${text.cellUnanswered}` })).toBeVisible();
  await shot('review-card', 'viewport');
  await cell.click();
  await expect(ui.field).toHaveValue('2/4');
  await expect(ui.response).toHaveAttribute('data-state', 'valid');

  // Leave and reopen: the same record, byte for byte, and the same field.
  await expect.poll(async () => JSON.parse((await labRecord(page, FORM))!).review).toBe(false);
  const before = await labRecord(page, FORM);
  await page.reload();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await expect(ui.field).toHaveValue('2/4');
  await expect(page.getByRole('button', { name: text.markForReview })).toHaveAttribute('aria-pressed', 'true');
  expect(await labRecord(page, FORM)).toBe(before);
  expect(await labRecord(page, 'fx-branch'), 'working on the SAT form leaves fx-branch alone').toBe(branch);

  // Results grade the entry as typed, through the routing grader: 2/4 is correct though it is not a listed form.
  await page.goto(new URL(`gallery-plan.html?form=${FORM}&view=results`, appUrl).href);
  await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'raw-tallies');
  await expect(page.locator('[data-figure="section-3-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 20 }));
  expect(await labRecord(page, FORM)).toBe(before);
});

test('an entry the rules reject is kept as typed and graded wrong, not blank', async ({ page, appUrl }) => {
  await openLab(page, appUrl, `form=${FORM}`);
  await retype(page, entry(page).field, ' 1/2 ');
  await expect.poll(async () => (await saved(page))?.numeric[ITEM]).toBe(' 1/2 ');
  await page.goto(new URL(`gallery-plan.html?form=${FORM}&view=results`, appUrl).href);
  await expect(page.locator('[data-figure="section-3-correct"]')).toHaveText(t('summaryCorrect', { correct: 0, total: 20 }));
  await expect(page.locator('[data-figure="section-3-incorrect"]')).toHaveText(text.summaryIncorrectOne);
});

test('an included numeric prompt opens read only, with its answer, preview and no way to change it', async ({ page, appUrl, shot }) => {
  // Test data only: Section 4 of fx-paper4 also includes Section 3, whose prompt is numeric (key 0.125).
  const data = (() => {
    const sandbox: Record<string, unknown> = {};
    sandbox.self = sandbox;
    vm.createContext(sandbox);
    vm.runInContext(readFileSync(join(distDir(), 'gallery-plan-data.js'), 'utf8'), sandbox);
    return JSON.parse(JSON.stringify(sandbox.APCY_PLAN_LAB)) as Record<string, { plan: { modules: { includes: string[]; review: string }[] } }>;
  })();
  data['fx-paper4'].plan.modules[3].includes = ['m1', 'm2', 'm3'];
  data['fx-paper4'].plan.modules[3].review = 'all';
  await page.route('**/gallery-plan-data.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body: `self.APCY_PLAN_LAB = ${JSON.stringify(data)};\n` }));
  await page.goto(new URL('gallery-plan.html?form=fx-paper4', appUrl).href);
  const next = page.getByRole('button', { name: text.next, exact: true });
  const toPart = async (label: string) => {
    await next.click();
    await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
    await next.click();
    await expect(page.locator('.ExamFrame__title')).toHaveText(section(label));
  };
  await toPart('2');
  await toPart('3');
  await retype(page, entry(page).field, '-5/12');
  await toPart('4');
  for (let step = 0; step < 3; step++) await next.click();
  const pane = page.getByRole('region', { name: t('planIncludeFrom', { number: 1, section: section('3') }), exact: true });
  await expect(pane).toHaveAttribute('data-readonly', '');
  const ui = entry(page);
  await expect(ui.response).toHaveAttribute('data-readonly', '');
  await expect(ui.field).toHaveAttribute('readonly', '');
  await expect(ui.field).toHaveValue('-5/12');
  await expect(ui.field).toHaveAccessibleDescription(text.numericReadOnlyHint);
  await expect(ui.preview.getByRole('math', { name: 'minus 5 over 12' })).toBeVisible();
  await expect(ui.guide).toHaveCount(0);
  await expect(ui.count).toHaveCount(0);
  await shot('read-only', 'viewport');
  await ui.field.focus();
  await page.keyboard.type('9');
  await page.keyboard.press('Backspace');
  await expect(ui.field).toHaveValue('-5/12');
  expect(JSON.parse((await labRecord(page, 'fx-paper4'))!).numeric['fx-paper4-m3-q01']).toBe('-5/12');
});

for (const [name, viewport, scale] of [
  // The narrowest window the frame is laid out for (DEC-02: 960 px wide), and ADR 0002's 200% webview zoom of a
  // 1280 × 768 window, modelled by halving its CSS viewport; there the frame keeps its width and scrolls.
  ['narrow', { width: 960, height: 540 }, 1],
  ['200-zoom', { width: 640, height: 384 }, 2],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });
    test('the field, its rules, its problem and the footer stay in the window and in keyboard order', async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, `form=${FORM}`);
      const ui = entry(page);
      const mark = page.getByRole('button', { name: text.markForReview });
      // Focus order: the mark, the rules' button, the field, then the footer.
      await mark.focus();
      await page.keyboard.press('Tab');
      await expect(ui.guide).toBeFocused();
      await page.keyboard.press('Enter');
      await expect(ui.rules).toBeVisible();
      // Every rule can be scrolled to and read whole.
      for (const rule of await ui.rules.locator('li').all()) {
        await rule.scrollIntoViewIfNeeded();
        await expect(rule).toBeInViewport({ ratio: 1 });
      }
      await ui.guide.focus();
      await page.keyboard.press('Enter');
      await expect(ui.rules).toBeHidden();
      await page.keyboard.press('Tab');
      await expect(ui.field).toBeFocused();
      await expect(ui.field).toBeInViewport();
      await page.keyboard.type('12.345');
      await expect(ui.status).toHaveText(t('numericProblemLong', { limit: 5 }));
      for (const part of [ui.guide, ui.count, ui.status, ui.field]) {
        await part.scrollIntoViewIfNeeded();
        await expect(part).toBeInViewport({ ratio: 1 });
      }
      await expectNoHorizontalOverflow(page);
      const [box, column] = [await ui.response.boundingBox(), await page.locator('.QuestionColumn').boundingBox()];
      expect(box!.x + box!.width, 'the response fits its column').toBeLessThanOrEqual(column!.x + column!.width + 0.5);
      await shot(`${name}`, 'viewport');
      await page.keyboard.press('Tab');
      const pill = page.locator('.ExamFrame__foot .Pill--question');
      await expect(pill).toBeFocused();
      await expect(pill).toBeInViewport();
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: text.next, exact: true })).toBeFocused();
      await expect(page.getByRole('button', { name: text.next, exact: true })).toBeInViewport();
    });
  });
}

test('in a live SAT sitting, leaving and resuming keeps the typed entry, export carries it, and other attempts are untouched', async ({ page, appUrl }) => {
  const fixture = join(import.meta.dirname, 'fixtures', 'plans', FORM);
  const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string } }> = {};
  vm.runInNewContext(await readFile(join(fixture, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
  const id = `sat/1/${FORM}`;
  const title = 'Synthetic SAT Routing';
  const { exam_hash: hash, payload } = registry[`${id}/plan`];
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript',
    body: `self.APCY_DATA={planCatalogue:${JSON.stringify([{ id, directory: `exams/${FORM}`, hash, title, manifestHash: payload.manifest_hash }])}};`
  }));
  await page.route(/\/exams\/fx-sat-routing\/.+\.js$/, route =>
    route.fulfill({ contentType: 'application/javascript', path: join(fixture, new URL(route.request().url()).pathname.split(`/exams/${FORM}/`)[1]) }));
  await page.goto(appUrl);
  await page.getByLabel('Timing').selectOption('untimed');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  const attempts = () => page.evaluate(() => Object.entries(localStorage).filter(([key]) => key.startsWith('apcy:v2:attempt:'))
    .map(([, raw]) => JSON.parse(raw) as { snapshot: { id: string; state: { left: boolean; items: Record<string, { response?: unknown }> } } }));
  const finish = async () => {
    await button('Review').press('Enter');
    await button('End Part').press('Enter');
    await button('Confirm End Part').press('Enter');
  };

  // A first attempt, left in Reading and Writing, to prove it is never touched.
  await button(`Start ${title}`).press('Enter');
  await button('Start').press('Enter');
  await page.getByRole('radio', { name: 'B', exact: true }).check();
  await expect.poll(async () => (await attempts()).length).toBe(1);
  await button('Leave Attempt').press('Enter');
  await expect.poll(async () => (await attempts())[0]?.snapshot.state.left).toBe(true);
  const first = (await attempts())[0];

  // A second attempt reaches the first Math module and types an entry with spaces, which is kept as typed.
  await button(`Start ${title}`).press('Enter');
  await button('Start').press('Enter');
  await finish();
  await button('Start').press('Enter');
  await finish();
  await button('Skip Break').press('Enter');
  await button('Start').press('Enter');
  const field = page.getByRole('textbox');
  await field.fill(' 2/4');
  const secondId = async () => (await attempts()).find(row => row.snapshot.id !== first.snapshot.id)!;
  await expect.poll(async () => (await secondId())?.snapshot.state.items[ITEM]?.response).toBe(' 2/4');
  const before = (await secondId()).snapshot.state;

  await button('Leave Attempt').press('Enter');
  await expect.poll(async () => (await secondId()).snapshot.state.left).toBe(true);
  await page.reload();
  await button(`Resume ${title} (2)`).press('Enter');
  await expect(page.getByRole('textbox')).toHaveValue(' 2/4');
  const after = (await secondId()).snapshot.state;
  expect(after.items).toEqual(before.items);
  expect((await attempts()).find(row => row.snapshot.id === first.snapshot.id)).toEqual(first);

  const download = page.waitForEvent('download');
  await button('Export').press('Enter');
  const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8'));
  expect(exported.snapshot.state.items[ITEM].response).toBe(' 2/4');
});
