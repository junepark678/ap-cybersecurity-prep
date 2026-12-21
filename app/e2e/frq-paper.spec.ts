import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import {
  beginPlan, endSection, leavePlan, openReview, planCard, planEntry, promptPane, questionButton, resumeButton, routePlans,
  savedPlans, startSection, type PlanEntry,
} from './support/plan-flow';

/**
 * Handwritten free response in written parts (#360, ADR 0006) in the built app, in Chromium and WebKit. The form is
 * the compiled fixture fx-bc-frq: two sections of three handwritten questions, each in three or four lettered parts,
 * with a table and a flow diagram described for assistive technology. Each part says where it is written in the
 * response booklet and takes its own completion mark; the review page lists the parts; nothing is typed and no key or
 * rubric loads during the sitting. Marks survive leaving and resuming and stay with their own attempt. Each screen is
 * captured; with APCY_SHOTS_360 set, the captures are also copied there, one folder per engine.
 */
test.use({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const TITLE = 'Synthetic Handwritten Free Response';
const PARTS: Record<number, readonly string[]> = {
  1: ['a', 'b', 'c', 'd'], 2: ['a', 'b', 'c'], 3: ['a', 'b', 'c'], 4: ['a', 'b', 'c'], 5: ['a', 'b', 'c', 'd'], 6: ['a', 'b', 'c'],
};
const MODULE_OF = (number: number) => number <= 2 ? 'frq-a' : 'frq-b';
const itemId = (number: number) => `fx-bc-frq-${MODULE_OF(number)}-q${String(number <= 2 ? number : number - 2).padStart(2, '0')}`;
/** Text the keys and rubrics of the fixture hold, which must never reach the sitting. */
const KEY_TEXT = ['Worked answer', 'Rubric point', 'both endpoint rates contribute', 'right endpoints for a rectangle sum'];

let entry: PlanEntry;
test.beforeAll(async () => { entry = await planEntry('fx-bc-frq'); });

async function open(page: Page, appUrl: string) {
  const requests = await routePlans(page, [entry]);
  await page.goto(appUrl);
  await expect(planCard(page, TITLE)).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return requests;
}

/** Copy a capture into the evidence folder named by APCY_SHOTS_360, under the engine's name. */
function keep(path: string, engine: string) {
  const root = process.env.APCY_SHOTS_360;
  if (!root) return;
  const folder = join(root, engine);
  mkdirSync(folder, { recursive: true });
  copyFileSync(path, join(folder, path.split('/').pop()!));
}

const partsList = (page: Page, number: number) => page.getByRole('list', { name: `Parts of question ${number}`, exact: true });
const partCheck = (page: Page, part: string) => page.getByRole('checkbox', { name: `I have finished part (${part}) on paper`, exact: true });

/** Each part's completion as the open prompt shows it, in order. */
const shownMarks = (page: Page) => page.locator('.PaperPart').evaluateAll(parts =>
  parts.map(part => `${(part as HTMLElement).dataset.part}:${(part as HTMLElement).dataset.done === undefined ? 'open' : 'done'}`));

/** The saved response of an item in the attempt numbered `attempt` (1 is the first made). */
async function savedResponse(page: Page, id: string, attempt = 0) {
  const plans = (await savedPlans(page)).sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
  return plans[attempt]?.snapshot.state.items[id]?.response ?? null;
}

/** The open prompt shows question `number` in parts, each with its heading, its booklet page and its mark. */
async function expectParts(page: Page, number: number, { readOnly = false } = {}) {
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(number));
  const list = partsList(page, number);
  await expect(list).toBeVisible();
  const letters = PARTS[number];
  await expect(list.getByRole('listitem')).toHaveCount(letters.length);
  for (const [index, part] of letters.entries()) {
    const item = list.getByRole('listitem').nth(index);
    await expect(item).toHaveAttribute('data-part', part);
    await expect(item.getByRole('region', { name: `Part (${part})`, exact: true })).toBeVisible();
    await expect(item.getByRole('heading', { name: `Part (${part})`, exact: true })).toBeVisible();
    await expect(item.locator('.PaperPart__stem')).not.toBeEmpty();
    await expect(item.locator('.PaperPart__where')).toHaveText(readOnly
      ? `Written on booklet page “Question ${number} (${part})”`
      : `Write on booklet page “Question ${number} (${part})”`);
    const check = partCheck(page, part);
    await expect(check).toBeVisible();
    if (readOnly) await expect(check).toBeDisabled();
    else await expect(check).toBeEnabled();
  }
  // Nothing is typed for a handwritten question.
  await expect(promptPane(page).getByRole('textbox')).toHaveCount(0);
  for (const words of KEY_TEXT) await expect(page.locator('body')).not.toContainText(words);
}

async function next(page: Page, number: number) {
  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(number));
}

test('six handwritten prompts in two sections show lettered parts, described figures, paper instructions and no key', async ({ page, appUrl, shot, browserName }) => {
  const requests = await open(page, appUrl);
  await beginPlan(page, TITLE);
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
  await startSection(page);

  // Section 1: a graphing calculator, stated for every part.
  await expectParts(page, 1);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(page.locator('.PaperParts__lead')).toHaveText('Answer question 1 by hand, in your response booklet.');
  await expect(page.locator('.PaperParts__calculator')).toHaveText('A graphing calculator is permitted for every part of this question.');
  // The table's description is its accessible name.
  const table = promptPane(page).getByRole('region', { name: 'Rate of flow r at t equal to 0, 4, 8 and 12 minutes: 6, 9, 7 and 10 litres per minute', exact: true });
  await expect(table).toBeVisible();
  await expect(table.getByRole('columnheader')).toHaveCount(5);
  await expect(page.locator('.PaperParts__progress')).toHaveText('0 of 4 parts marked complete');
  keep(await shot('position-1-parts-table'), browserName);
  keep(await shot('figure-table', promptPane(page).locator('.Table')), browserName);

  await next(page, 2);
  await expectParts(page, 2);
  await expect(promptPane(page).locator('math').first()).toBeVisible();
  keep(await shot('position-2'), browserName);

  await endSection(page);
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await startSection(page);

  // Section 2: no calculator, stated for every part; the flow diagram is described.
  await expectParts(page, 3);
  await expect(page.locator('.PaperParts__calculator')).toHaveText('No calculator is permitted for any part of this question.');
  const diagram = promptPane(page).getByRole('group', {
    name: 'Diagram: Four steps: start with x, square it, add 1, then take the natural logarithm of the result to get g of x', exact: true,
  });
  await expect(diagram).toBeVisible();
  await expect(diagram.getByRole('listitem')).toHaveCount(4);
  keep(await shot('position-3-parts-diagram'), browserName);
  keep(await shot('figure-diagram', diagram), browserName);
  for (const number of [4, 5, 6]) {
    await next(page, number);
    await expectParts(page, number);
    keep(await shot(`position-${number}`), browserName);
  }

  // The included section 1 prompts follow, to read only, without a calculator line.
  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 1');
  await expectParts(page, 1, { readOnly: true });
  await expect(page.locator('.PaperParts__calculator')).toHaveCount(0);
  await expect(page.locator('.PaperParts__lead')).toHaveText('This question was answered on paper in Section 1.');
  keep(await shot('included-read-only'), browserName);

  // Only the plan and question assets load: no answers and no route keys.
  expect(requests).toEqual(['fx-bc-frq/plan.js', 'fx-bc-frq/questions/frq-a.js', 'fx-bc-frq/questions/frq-b.js']);
});

test('each part is marked complete without typing, and the review page lists the parts', async ({ page, appUrl, shot, browserName }) => {
  const requests = await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);

  await partCheck(page, 'a').check();
  await partCheck(page, 'c').check();
  await expect.poll(() => shownMarks(page)).toEqual(['a:done', 'b:open', 'c:done', 'd:open']);
  const partA = partsList(page, 1).getByRole('listitem').nth(0);
  await expect(partA.locator('.PaperPart__state')).toHaveText('complete');
  await expect(page.locator('.PaperParts__progress')).toHaveText('2 of 4 parts marked complete');
  // Saved in the order of the parts, whatever the order of marking.
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['a', 'c']);
  keep(await shot('marking-two-of-four'), browserName);

  // Unmarking keeps the rest.
  await partCheck(page, 'a').uncheck();
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['c']);
  await partCheck(page, 'a').check();

  // A question counts as answered only when every part is marked.
  await openReview(page);
  const review = page.getByRole('region', { name: 'Written parts', exact: true });
  await expect(review).toBeVisible();
  const rows = review.locator('.PartsReview__row');
  await expect(rows).toHaveCount(2);
  await expect(rows.nth(0).locator('.PartsReview__count')).toHaveText('2 of 4 parts marked complete');
  await expect(rows.nth(0).locator('.PartsReview__part')).toHaveText(['Part (a) complete', 'Part (b) not marked', 'Part (c) complete', 'Part (d) not marked']);
  await expect(rows.nth(1).locator('.PartsReview__count')).toHaveText('0 of 3 parts marked complete');
  await expect(page.getByRole('button', { name: /^Question 1, no answer/ })).toBeVisible();
  keep(await shot('review-partial'), browserName);

  // The question's name in the list opens it.
  await review.getByRole('button', { name: 'Question 1', exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  for (const part of ['b', 'd']) await partCheck(page, part).check();
  await expect(page.locator('.PaperParts__progress')).toHaveText('All 4 parts marked complete');
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['a', 'b', 'c', 'd']);
  keep(await shot('marking-all-four'), browserName);

  await openReview(page);
  await expect(rows.nth(0)).toHaveAttribute('data-done', '');
  await expect(rows.nth(0).locator('.PartsReview__count')).toHaveText('All 4 parts marked complete');
  await expect(page.getByRole('button', { name: /^Question 1, answered/ })).toBeVisible();
  await expect(page.getByRole('button', { name: /^Question 2, no answer/ })).toBeVisible();
  keep(await shot('review-complete'), browserName);

  for (const words of KEY_TEXT) await expect(page.locator('body')).not.toContainText(words);
  expect(requests.filter(path => !path.includes('/questions/') && !path.endsWith('/plan.js'))).toEqual([]);
});

test('the keyboard reaches each part’s mark in reading order, and Space marks it', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await expectParts(page, 1);

  // From the table, Tab walks the parts' marks in order, then leaves the prompt for the frame's controls.
  await promptPane(page).locator('.Table__scroll').focus();
  const order: string[] = [];
  for (let step = 0; step < 4; step++) {
    await page.keyboard.press('Tab');
    order.push(await page.evaluate(() => {
      const active = document.activeElement as HTMLInputElement | null;
      return active?.labels?.[0]?.textContent?.trim() ?? active?.getAttribute('aria-label') ?? '';
    }));
  }
  expect(order).toEqual(['a', 'b', 'c', 'd'].map(part => `I have finished part (${part}) on paper`));
  await page.keyboard.press('Tab');
  await expect(promptPane(page).locator(':focus')).toHaveCount(0);

  await partCheck(page, 'b').focus();
  await page.keyboard.press('Space');
  await expect(partCheck(page, 'b')).toBeChecked();
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['b']);
  await page.keyboard.press('Space');
  await expect(partCheck(page, 'b')).not.toBeChecked();
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual([]);
});

test('marks are the same after leaving and resuming, and a second attempt starts clear and changes nothing of the first', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await partCheck(page, 'b').check();
  await partCheck(page, 'd').check();
  await next(page, 2);
  await partCheck(page, 'a').check();
  await expect.poll(() => savedResponse(page, itemId(2))).toEqual(['a']);
  const before = {
    q1: await savedResponse(page, itemId(1)), q2: await savedResponse(page, itemId(2)), shown: await shownMarks(page),
  };
  expect(before).toEqual({ q1: ['b', 'd'], q2: ['a'], shown: ['a:done', 'b:open', 'c:open'] });

  await leavePlan(page);
  await page.reload();
  await resumeButton(page, TITLE, 1).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(2));
  await expect.poll(() => shownMarks(page)).toEqual(before.shown);
  await page.getByRole('button', { name: 'Back', exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(1));
  await expect.poll(() => shownMarks(page)).toEqual(['a:open', 'b:done', 'c:open', 'd:done']);
  expect({ q1: await savedResponse(page, itemId(1)), q2: await savedResponse(page, itemId(2)) }).toEqual({ q1: before.q1, q2: before.q2 });
  await leavePlan(page);

  // A second attempt of the same form begins with nothing marked.
  await beginPlan(page, TITLE);
  await startSection(page);
  await expect.poll(() => shownMarks(page)).toEqual(['a:open', 'b:open', 'c:open', 'd:open']);
  await partCheck(page, 'c').check();
  await expect.poll(() => savedResponse(page, itemId(1), 1)).toEqual(['c']);
  await leavePlan(page);
  expect(await savedResponse(page, itemId(1), 0)).toEqual(before.q1);
  expect(await savedResponse(page, itemId(2), 0)).toEqual(before.q2);

  // Back in the first attempt, its own marks hold.
  await resumeButton(page, TITLE, 1).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(1));
  await expect.poll(() => shownMarks(page)).toEqual(['a:open', 'b:done', 'c:open', 'd:done']);
});

for (const { label, viewport, scale } of [
  { label: 'a 320 px window', viewport: { width: 320, height: 640 }, scale: 1 },
  { label: '200% effective zoom', viewport: { width: 640, height: 400 }, scale: 2 },
]) {
  test.describe(`handwritten parts at ${label}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('every part’s mark stays reachable and operable, and the review list reads', async ({ page, appUrl, shot, browserName }) => {
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      await startSection(page);
      await expectParts(page, 1);
      const tag = scale === 2 ? 'zoom-200' : 'narrow-320';
      keep(await shot(`${tag}-prompt`, 'viewport'), browserName);
      for (const part of PARTS[1]) {
        const check: Locator = partCheck(page, part);
        await check.scrollIntoViewIfNeeded();
        await expect(check).toBeInViewport();
        await check.press('Space');
        await expect(check).toBeChecked();
      }
      await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['a', 'b', 'c', 'd']);
      await partCheck(page, 'd').scrollIntoViewIfNeeded();
      keep(await shot(`${tag}-marked`, 'viewport'), browserName);
      const metrics = await page.evaluate(() => ({ viewport: innerWidth, width: document.documentElement.scrollWidth, scale: devicePixelRatio }));
      expect(metrics).toEqual({ viewport: viewport.width, width: viewport.width, scale });

      await openReview(page);
      const review = page.getByRole('region', { name: 'Written parts', exact: true });
      const link = review.getByRole('button', { name: 'Question 2', exact: true });
      await link.scrollIntoViewIfNeeded();
      await expect(link).toBeInViewport();
      keep(await shot(`${tag}-review`, 'viewport'), browserName);
      await link.press('Enter');
      await expect(promptPane(page)).toHaveAttribute('data-item', itemId(2));
      await expect(questionButton(page)).toBeFocused();
    });
  });
}

test('results load written-part feedback, rubric examples and the worked answer after the sitting', async ({ page, appUrl, shot, browserName }) => {
  const requests = await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await partCheck(page, 'a').check();
  await partCheck(page, 'd').check();
  await expect.poll(() => savedResponse(page, itemId(1))).toEqual(['a', 'd']);
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
  await page.getByRole('tab', { name: 'Mark written questions', exact: true }).click();
  const mark = page.locator('.PlanMark').filter({ has: page.locator('.PlanMark__parts') }).first();
  await mark.scrollIntoViewIfNeeded();
  await expect(mark.locator('.PlanMark__part h5')).toHaveText(['Part (a)', 'Part (b)', 'Part (c)', 'Part (d)']);
  await expect(mark.locator('.PlanMark__parts li')).toHaveText([
    'Part (a): you marked it complete on paper.', 'Part (b): you did not mark it complete on paper.',
    'Part (c): you did not mark it complete on paper.', 'Part (d): you marked it complete on paper.',
  ]);
  keep(await shot('results-parts', mark), browserName);
  // The worked answers load with the results, never before.
  expect(requests.slice(0, 3)).toEqual(['fx-bc-frq/plan.js', 'fx-bc-frq/questions/frq-a.js', 'fx-bc-frq/questions/frq-b.js']);
  expect(requests.slice(3).sort()).toEqual(['fx-bc-frq/answers/frq-a.js', 'fx-bc-frq/answers/frq-b.js']);

  const first = mark.locator('[data-criterion="a1"]');
  await expect(first.locator('.PlanMark__tags span')).toHaveText(['Part (a)', 'Unit 6', 'Skill group 1.E-1.F']);
  const earning = first.locator('[data-example="earning"]');
  const nonEarning = first.locator('[data-example="not-earning"]');
  await expect(earning).toContainText('Earning example');
  await expect(earning).toContainText('both endpoint rates contribute');
  await expect(earning.locator('math')).toHaveCount(2); // response and verdict
  await expect(earning.locator('math mfrac')).toHaveCount(3);
  await expect(nonEarning).toContainText('Non-earning example');
  await expect(nonEarning).toContainText('right endpoints for a rectangle sum');
  await expect(nonEarning.locator('math')).toBeVisible();
  await expect(first.getByRole('group', { name: 'Point 1 of Section 1, question 1, part (a)' })).toBeVisible();
  await shot('rubric-examples', first);

  const worked = 'Worked answer for synthetic prompt 1: each part is set up, carried out and stated with units.';
  await expect(mark.getByText(worked)).toBeHidden();
  await mark.getByRole('button', { name: 'Show worked answer' }).click();
  await expect(mark.getByRole('region', { name: 'Worked answer' })).toHaveText(worked);
  await mark.getByRole('button', { name: 'Hide worked answer' }).click();

  // Keep a synthetic long formula in the example: real pilot examples expose this intrinsic-width case.
  await earning.locator('math').first().evaluate((math) => {
    math.replaceChildren(Object.assign(document.createElementNS('http://www.w3.org/1998/Math/MathML', 'mtext'), {
      textContent: 'x₁ + x₂ + x₃ + x₄ + x₅ + x₆ + x₇ + x₈ + x₉ + x₁₀ + x₁₁ + x₁₂ + x₁₃ + x₁₄ + x₁₅ + x₁₆ + x₁₇ + x₁₈ + x₁₉ + x₂₀',
    }));
  });
  await page.setViewportSize({ width: 320, height: 640 });
  await expect(earning.locator('math').first()).toBeVisible();
  await first.getByRole('radio', { name: 'Earned', exact: true }).press('Space');
  await expect(first).toHaveAttribute('data-judgment', 'earned');
  const second = mark.locator('[data-criterion="b1"]');
  await second.getByRole('radio', { name: 'Not earned', exact: true }).press('Space');
  await expect(second).toHaveAttribute('data-judgment', 'not');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await shot('rubric-examples-narrow', first);

  await page.getByRole('tab', { name: 'Summary', exact: true }).click();
  const unit = page.getByRole('region', { name: 'Written points by unit' });
  const skill = page.getByRole('region', { name: 'Written points by skill group' });
  await expect(unit.locator('[data-figure="frq-unit-6"]')).toHaveText('1/2');
  await expect(unit.locator('[data-figure="frq-unit-8"]')).toHaveText('0/1 judged');
  await expect(skill.locator('[data-figure="frq-skill-1.E-1.F"]')).toHaveText('1/2 judged');
  await expect(skill.locator('[data-figure="frq-skill-3.E-3.G"]')).toHaveText('1/2 judged');
  await expect(unit.locator('[data-figure="frq-unit-unclassified"]')).toHaveText('0/16 judged');
  await expect(skill.locator('[data-figure="frq-skills-total"]')).toHaveText('2/20 judged');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.setViewportSize({ width: 1280, height: 800 });
  await shot('rubric-summary', page.locator('.Summary__tables'));
});
