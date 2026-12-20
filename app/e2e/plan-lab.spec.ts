import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * Plan forms through the subject view (#341), on the plan lab (dist/gallery-plan.html, development builds): the shipped
 * exam frame, policy tools, directions, navigator, review grid and response placeholders over the committed v2
 * fixtures fx-paper4 (weighted-rubric) and fx-branch (raw-tallies), then each profile's score breakdown. The lab keeps
 * its work per form in local storage, which each test starts empty, so every run is the same.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const section = (label: string) => t('sectionTitle', { label });

async function openLab(page: Page, appUrl: string, query: string) {
  await page.goto(new URL(`gallery-plan.html?${query}`, appUrl).href);
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

const frame = (page: Page) => ({
  title: page.locator('.ExamFrame__title'),
  directions: page.getByRole('button', { name: text.directions, exact: true }),
  calculator: page.getByRole('button', { name: text.toolCalculator, exact: true }),
  reference: page.getByRole('button', { name: text.toolReference, exact: true }),
  annotate: page.getByRole('button', { name: text.annotate, exact: true }),
  more: page.getByRole('button', { name: text.more, exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
});

/** From a part's last question through its review page to the next part's first question. */
async function nextPart(page: Page, label: string) {
  await frame(page).next.click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  await frame(page).next.click();
  await expect(frame(page).title).toHaveText(section(label));
}

const labRecord = (page: Page, form: string) => page.evaluate(id => localStorage.getItem(`apcy-plan-lab:${id}`), form);

test('a paper item draws its stem placeholders and takes a done mark, with no calculator where the policy is off', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  const ui = frame(page);
  await expect(ui.title).toHaveText(section('1'));
  await expect(ui.calculator).toHaveCount(0);
  await expect(ui.reference).toHaveCount(0);
  await expect(ui.position).toHaveText(t('questionPosition', { number: 1, total: 1 }));
  const pane = page.getByRole('region', { name: t('questionLabel', { number: 1 }) });
  await expect(pane).toHaveAttribute('data-kind', 'paper');
  await expect(pane.getByRole('math', { name: 'a squared plus b squared equals c squared' })).toBeVisible();
  await expect(pane.getByRole('math', { name: 'Quadratic formula' })).toBeVisible();
  await expect(pane.getByRole('table')).toContainText('ready');
  await expect(pane.locator('.PlanDiagram')).toContainText(t('diagramEdge', { from: 'Client', to: 'Server' }));
  const done = pane.getByRole('checkbox', { name: text.paperDone });
  await expect(done).not.toBeChecked();
  await shot('frame-paper', 'viewport');
  await done.check();
  await expect(done).toBeChecked();
  // The navigator shows it answered, by the same grid as a legacy section.
  await ui.position.click();
  const grid = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(grid).toBeVisible();
  await expect(grid.locator('.QuestionCell').first()).toHaveClass(/QuestionCell--answered/);
  await shot('navigator-paper', 'viewport');
  await page.keyboard.press('Escape');
  await expect(grid).toHaveCount(0);
  await expect(ui.position).toBeFocused();
});

test('a typed item names its pending box, and the graphing calculator policy opens its panel from the header', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  const ui = frame(page);
  await expect(page.getByRole('region', { name: t('questionLabel', { number: 1 }) })).toHaveAttribute('data-kind', 'typed');
  await expect(page.locator('.Response--typed')).toHaveText(text.typedPending);
  await expect(ui.calculator).toBeVisible();
  await expect(ui.calculator).toHaveAttribute('aria-haspopup', 'dialog');
  await ui.calculator.click();
  const panel = page.getByRole('dialog', { name: t('toolPanel', { tool: text.toolCalculator, section: section('2') }) });
  await expect(panel).toBeVisible();
  await expect(panel).toContainText(t('calculatorAllowed', { section: section('2'), mode: text.calculatorGraphing }));
  await shot('frame-typed-calculator', 'viewport');
  await panel.getByRole('button', { name: text.close }).click();
  await expect(panel).toHaveCount(0);

  // Header order: Directions, then the policy tool, then Annotate and More.
  await ui.directions.focus();
  const order: string[] = [];
  for (let step = 0; step < 3; step += 1) {
    await page.keyboard.press('Tab');
    order.push(await page.evaluate(() => document.activeElement?.textContent?.trim() ?? ''));
  }
  expect(order).toEqual([text.toolCalculator, text.annotate, text.more]);
});

test('a numeric item keeps its answer exactly as typed under its own label', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  await nextPart(page, '3');
  const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
  await expect(field).toHaveAccessibleDescription(text.numericHint);
  await field.fill(' 0.125 ');
  await expect(field).toHaveValue(' 0.125 ');
  await shot('frame-numeric', 'viewport');
  // Tab leaves the field for the footer, in order.
  await page.keyboard.press('Tab');
  await expect(frame(page).position).toBeFocused();
});

test('a part that includes earlier parts shows them read-only, and its directions list its policy', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  for (const label of ['2', '3', '4']) await nextPart(page, label);
  for (const label of ['1', '2'])
    await expect(page.getByRole('region', { name: t('includedFrom', { section: section(label) }) })).toBeVisible();
  await expect(frame(page).calculator).toHaveCount(0);
  await frame(page).directions.click();
  const directions = page.locator('.DirectionsPanel');
  await expect(directions).toContainText('Read each prompt carefully.');
  await expect(directions).toContainText(text.toolsNoCalculator);
  await expect(directions).toContainText(t('toolsIncludes', { parts: t('listPair', { first: section('1'), second: section('2') }) }));
  await shot('frame-includes-directions', 'viewport');
});

test('choice items draw the profile\'s four letters as one radio group, and marks reach the review grid', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-branch');
  const group = page.getByRole('radiogroup', { name: text.answerChoices });
  await expect(group.getByRole('radio')).toHaveCount(4);
  await expect(group.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D']);
  // One Tab stop: focus lands on A, the arrows move, Space chooses.
  await page.getByRole('button', { name: text.markForReview }).focus();
  await page.keyboard.press('Tab');
  await expect(group.getByRole('radio').first()).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await expect(group.getByRole('radio').nth(1)).toHaveAttribute('aria-checked', 'true');
  await page.getByRole('button', { name: text.markForReview }).click();
  await shot('frame-choice', 'viewport');
  for (let step = 0; step < 4; step += 1) await frame(page).next.click();
  const card = page.getByRole('region', { name: t('sectionQuestions', { section: section('1') }) });
  const cells = card.locator('.QuestionCell');
  await expect(cells).toHaveCount(4);
  await expect(cells.first()).toHaveClass(/QuestionCell--answered/);
  await expect(cells.first()).toHaveClass(/QuestionCell--marked/);
  await expect(cells.nth(1)).toHaveClass(/QuestionCell--blank/);
  await shot('review-choice', 'viewport');
});

test.describe('score breakdowns from the profile', () => {
  test('raw-tallies counts keyed items per part on the path and leaves pretest items out', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-branch');
    const group = page.getByRole('radiogroup', { name: text.answerChoices });
    await group.getByRole('radio').first().click();
    await frame(page).next.click();
    await group.getByRole('radio').nth(2).click();
    await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q02":"C"');
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'raw-tallies');
    await expect(page.locator('.Results__noScale')).toHaveText(text.resultsNoScale);
    await expect(page.locator('.Summary__note')).toHaveText(text.summaryPretest);
    await expect(page.locator('[data-figure="section-1-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 3 }));
    await expect(page.locator('[data-figure="section-1-incorrect"]')).toHaveText(text.summaryIncorrectOne);
    await expect(page.locator('[data-figure="section-1-blank"]')).toHaveText(t('summaryBlank', { count: 1 }));
    await expect(page.locator('[data-card]')).toHaveCount(4);
    // Scored items on the default path: three, two, three and one (route alternatives are not counted twice).
    await expect(page.locator('[data-figure="sections-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="subjects-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="composite"]')).toHaveCount(0);
    await expectNoHorizontalOverflow(page);
    await shot('results-raw-tallies');
  });

  test('weighted-rubric withholds points until every criterion is judged and names work with no rubric', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-paper4&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'weighted-rubric');
    await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 0, total: 1 }));
    const scored = page.locator('[data-figure="rubric-scored"]');
    await expect(scored).toHaveText(t('summaryScored', { scored: 0, total: 2 }));
    await expect(scored).toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-card="rubric"]')).toContainText(text.summaryFinishRubric);
    await expect(page.locator('[data-figure="rubric-missing"]')).toHaveText(text.summaryRubricMissingOne);
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveCount(0);
    await shot('results-weighted-rubric-incomplete');
    await openLab(page, appUrl, 'form=fx-paper4&view=results&judged=1');
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveText(t('summaryPoints', { points: 3, total: 3 }));
    await expect(page.locator('[data-figure="rubric-scored"]')).toHaveText(t('summaryScored', { scored: 2, total: 2 }));
    await shot('results-weighted-rubric-judged');
  });
});

test('leaving a form and reopening it keeps its work, and the other form\'s work is untouched', async ({ page, appUrl }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await page.getByRole('checkbox', { name: text.paperDone }).check();
  await nextPart(page, '2');
  await nextPart(page, '3');
  await page.getByRole('textbox', { name: t('numericName', { number: 1 }) }).fill('0.125');
  await expect.poll(() => labRecord(page, 'fx-paper4')).toContain('0.125');
  const paper = await labRecord(page, 'fx-paper4');

  await openLab(page, appUrl, 'form=fx-branch');
  await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
  await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
  const branch = await labRecord(page, 'fx-branch');
  expect(await labRecord(page, 'fx-paper4'), 'working on fx-branch leaves fx-paper4 alone').toBe(paper);

  await openLab(page, appUrl, 'form=fx-paper4');
  await expect(frame(page).title).toHaveText(section('3'));
  await expect(page.getByRole('textbox', { name: t('numericName', { number: 1 }) })).toHaveValue('0.125');
  expect(await labRecord(page, 'fx-paper4')).toBe(paper);
  expect(await labRecord(page, 'fx-branch'), 'reopening fx-paper4 leaves fx-branch alone').toBe(branch);
  await openLab(page, appUrl, 'form=fx-paper4&view=results');
  await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 1 }));
});

for (const [name, viewport, scale] of [
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['200-zoom', { width: 640, height: 384 }, 2],
  ['narrow', { width: 960, height: 540 }, 1],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });
    test('the policy tool, the response and the footer stay reachable by keyboard', async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, 'form=fx-paper4');
      await nextPart(page, '2');
      await nextPart(page, '3');
      const ui = frame(page);
      await ui.directions.focus();
      await page.keyboard.press('Tab');
      await expect(ui.calculator).toBeFocused();
      await expect(ui.calculator).toBeInViewport();
      await page.keyboard.press('Enter');
      const panel = page.getByRole('dialog', { name: t('toolPanel', { tool: text.toolCalculator, section: section('3') }) });
      await expect(panel).toBeVisible();
      await expect(panel.getByRole('button', { name: text.close })).toBeInViewport();
      await shot(`tool-panel-${name}`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(panel).toHaveCount(0);
      const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
      await field.focus();
      await expect(field).toBeInViewport();
      await field.fill('0.5');
      await page.keyboard.press('Tab');
      await expect(ui.position).toBeFocused();
      await expect(ui.position).toBeInViewport();
      await page.keyboard.press('Tab');
      await expect(ui.back).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(ui.next).toBeFocused();
      await expect(ui.next).toBeInViewport();
      await shot(`numeric-${name}`, 'viewport');
    });
  });
}
